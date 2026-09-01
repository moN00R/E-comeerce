import json
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from django.conf import settings
from churn.features import compute_order_features, compute_engagement_signals
from churn.models import ChurnPrediction


ARTIFACTS_DIR = Path(settings.BASE_DIR).parent / 'model' / 'artifacts'
MODEL_PATH = ARTIFACTS_DIR / 'churn_model.txt'
FEATURE_COLUMNS_PATH = ARTIFACTS_DIR / 'feature_columns.json'

RISK_LOW_MAX = 0.33
RISK_MEDIUM_MAX = 0.66

# How many days of silence saturate each dormancy signal's contribution.
LOGIN_DORMANT_SCALE_DAYS = 30
CART_DORMANT_SCALE_DAYS = 7
RECENCY_SCALE_DAYS = 90


@dataclass
class ChurnScore:
    risk_score: float
    risk_band: int
    suggested_action: int
    scored_with: str
    features_snapshot: dict = field(default_factory=dict)


@lru_cache(maxsize=1)
def _load_model():
    '''
    Cached for the lifetime of the process. If you retrain and drop new
    artifacts in place while the server/scheduler is already running,
    restart it (or call churn.scoring._load_model.cache_clear()) to pick
    them up.
    '''
    if not MODEL_PATH.exists() or not FEATURE_COLUMNS_PATH.exists():
        return None

    import lightgbm as lgb

    booster = lgb.Booster(model_file=str(MODEL_PATH))
    feature_columns = json.loads(FEATURE_COLUMNS_PATH.read_text())
    return booster, feature_columns


def _rule_based_score(features: dict) -> float:
    '''
    Transparent RFM-style heuristic, bounded to [0, 1]. Weights are hand-set,
    not fit -- this exists so the product works before there's enough real
    churn history to train on, and it stays as an explainable fallback even
    after that (see _load_model).
    '''
    recency_component = min(features['recency_days'] / RECENCY_SCALE_DAYS, 1.0)
    frequency_component = 1.0 / (1.0 + features['frequency'])
    cancellation_component = features['cancellation_rate']
    failed_payment_component = features['failed_transaction_rate']

    score = (
        0.5 * recency_component +
        0.2 * frequency_component +
        0.2 * cancellation_component +
        0.1 * failed_payment_component
    )
    return max(0.0, min(score, 1.0))


def _model_score(features: dict, booster, feature_columns) -> float:
    row = [[features[col] for col in feature_columns]]
    prob = booster.predict(row)[0]
    return max(0.0, min(float(prob), 1.0))


def _apply_engagement_boost(base_score: float, engagement: dict) -> float:
    if engagement['is_active'] is False:
        return 1.0

    boost = 0.0
    if engagement['days_since_last_login'] is not None:
        boost = max(boost, 0.3 * min(engagement['days_since_last_login'] / LOGIN_DORMANT_SCALE_DAYS, 1.0))
    if engagement['cart_days_since_activity'] is not None:
        boost = max(boost, 0.15 * min(engagement['cart_days_since_activity'] / CART_DORMANT_SCALE_DAYS, 1.0))

    # Noisy-OR: dormancy can only push the risk score up, never down, and it
    # stays capped at 1.0.
    return base_score + (1.0 - base_score) * boost


def _risk_band(score: float) -> int:
    if score <= RISK_LOW_MAX:
        return ChurnPrediction.RISK_LOW
    if score <= RISK_MEDIUM_MAX:
        return ChurnPrediction.RISK_MEDIUM
    return ChurnPrediction.RISK_HIGH


def _suggested_action(risk_band: int, features: dict) -> int:
    if risk_band == ChurnPrediction.RISK_LOW:
        return ChurnPrediction.ACTION_NONE

    is_valuable_and_loyal = bool(features['is_repeat_customer']) and features['cancellation_rate'] < 0.5
    return ChurnPrediction.ACTION_GIFT if is_valuable_and_loyal else ChurnPrediction.ACTION_REMIND


def score_customer(user, as_of=None) -> ChurnScore:
    order_features = compute_order_features(user, as_of=as_of)
    engagement = compute_engagement_signals(user, as_of=as_of)

    loaded = _load_model()
    if loaded is not None:
        booster, feature_columns = loaded
        base_score = _model_score(order_features, booster, feature_columns)
        scored_with = ChurnPrediction.SCORED_WITH_MODEL
    else:
        base_score = _rule_based_score(order_features)
        scored_with = ChurnPrediction.SCORED_WITH_RULE_BASED

    final_score = _apply_engagement_boost(base_score, engagement)
    risk_band = _risk_band(final_score)
    suggested_action = _suggested_action(risk_band, order_features)

    return ChurnScore(
        risk_score=round(final_score, 4),
        risk_band=risk_band,
        suggested_action=suggested_action,
        scored_with=scored_with,
        features_snapshot={
            **order_features,
            **engagement,
            'base_score': round(base_score, 4),
        },
    )
