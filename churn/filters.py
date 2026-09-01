from django_filters import rest_framework as filters
from common.rest_framework.filters import FilterLookupExpr
from churn.models import ChurnPrediction


class ChurnPredictionFilter(filters.FilterSet):
    class Meta:
        model = ChurnPrediction
        fields = {
            'user': FilterLookupExpr.OTHER,
            'risk_band': FilterLookupExpr.NUMBER,
            'risk_score': FilterLookupExpr.NUMBER,
            'suggested_action': FilterLookupExpr.NUMBER,
            'admin_action_status': FilterLookupExpr.NUMBER,
            'scored_with': FilterLookupExpr.OTHER,
            'computed_at': FilterLookupExpr.DATETIME,
            'last_alerted_at': FilterLookupExpr.DATETIME,
        }
