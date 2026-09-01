
from django.db.models import Avg, Count, Max, Min, Q, Sum
from django.utils import timezone
from order.models import Order, OrderItem
from transaction.models import Transaction
from feedback.models import Feedback


FEATURE_COLS = [
    'frequency',
    'monetary_total',
    'monetary_avg',
    'avg_items_per_order',
    'recency_days',
    'customer_lifetime_days',
    'is_repeat_customer',
    'cancellation_rate',
    'delivered_rate',
    'avg_review_score',
    'review_rate',
    'distinct_products',
    'distinct_shops',
    'failed_transaction_rate',
]

_NO_ORDER_DEFAULTS = {
    'frequency': 0,
    'monetary_total': 0.0,
    'monetary_avg': 0.0,
    'avg_items_per_order': 0.0,
    'recency_days': 9999.0,
    'customer_lifetime_days': 0.0,
    'is_repeat_customer': 0,
    'cancellation_rate': 0.0,
    'delivered_rate': 0.0,
    'avg_review_score': 3.0,
    'review_rate': 0.0,
    'distinct_products': 0,
    'distinct_shops': 0,
    'failed_transaction_rate': 0.0,
}


def compute_order_features(user, as_of=None) -> dict:
    '''
    Order/transaction/feedback-derived RFM-style features for `user`, using
    only records timestamped on/before `as_of` (defaults to now).

    Deliberately excludes anything that is a single mutable snapshot rather
    than a timestamped historical fact (User.last_login, User.last_refresh,
    Cart.last_activity_at): those can't be reconstructed "as of" a past
    cutoff, so using them here at training time would leak future
    information. They're folded in separately -- at serving time only, as a
    rule-based boost -- see churn.scoring.score_customer.
    '''
    as_of = as_of or timezone.now()

    orders = Order.objects.filter(user=user, created_at__lte=as_of)
    order_count = orders.count()

    if order_count == 0:
        feats = dict(_NO_ORDER_DEFAULTS)
        joined_at = getattr(user, 'date_joined', None)
        if joined_at:
            feats['customer_lifetime_days'] = float(max((as_of - joined_at).days, 0))
        return feats

    agg = orders.aggregate(
        monetary_total=Sum('total'),
        monetary_avg=Avg('total'),
        first_order=Min('created_at'),
        last_order=Max('created_at'),
        cancelled=Count('id', filter=Q(status=Order.STATUS_CANCELLED)),
        delivered=Count('id', filter=Q(status=Order.STATUS_DELIVERED)),
    )

    item_count = OrderItem.objects.filter(order__in=orders).count()
    distinct_products = OrderItem.objects.filter(order__in=orders).values('product_id').distinct().count()
    distinct_shops = OrderItem.objects.filter(order__in=orders).values('shop_id').distinct().count()

    transactions = Transaction.objects.filter(order__in=orders, created_at__lte=as_of)
    transaction_count = transactions.count()
    failed_transactions = transactions.filter(status=Transaction.STATUS_FAILED).count()

    feedback_qs = Feedback.objects.filter(user=user, created_at__lte=as_of)
    feedback_agg = feedback_qs.aggregate(avg_rating=Avg('rating'))
    products_reviewed = feedback_qs.values('product_id').distinct().count()

    recency_days = (as_of - agg['last_order']).days
    customer_lifetime_days = (agg['last_order'] - agg['first_order']).days

    return {
        'frequency': order_count,
        'monetary_total': float(agg['monetary_total'] or 0),
        'monetary_avg': float(agg['monetary_avg'] or 0),
        'avg_items_per_order': item_count / order_count if order_count else 0.0,
        'recency_days': float(recency_days),
        'customer_lifetime_days': float(customer_lifetime_days),
        'is_repeat_customer': int(order_count > 1),
        'cancellation_rate': agg['cancelled'] / order_count,
        'delivered_rate': agg['delivered'] / order_count,
        'avg_review_score': float(feedback_agg['avg_rating']) if feedback_agg['avg_rating'] is not None else 3.0,
        'review_rate': min(products_reviewed / distinct_products, 1.0) if distinct_products else 0.0,
        'distinct_products': distinct_products,
        'distinct_shops': distinct_shops,
        'failed_transaction_rate': failed_transactions / transaction_count if transaction_count else 0.0,
    }


def compute_engagement_signals(user, as_of=None) -> dict:
    as_of = as_of or timezone.now()

    days_since_last_login = None
    if user.last_login:
        days_since_last_login = max((as_of - user.last_login).days, 0)

    days_since_last_refresh = None
    if user.last_refresh:
        days_since_last_refresh = max((as_of - user.last_refresh).days, 0)

    cart = getattr(user, 'cart', None)
    cart_days_since_activity = None
    cart_reminder_count = 0
    if cart is not None:
        cart_reminder_count = cart.reminder_count
        if cart.last_activity_at:
            cart_days_since_activity = max((as_of - cart.last_activity_at).days, 0)

    return {
        'is_active': user.is_active,
        'days_since_last_login': days_since_last_login,
        'days_since_last_refresh': days_since_last_refresh,
        'cart_days_since_activity': cart_days_since_activity,
        'cart_reminder_count': cart_reminder_count,
        'email_verified': user.email_verified,
        'phone_number_verified': user.phone_number_verified,
    }
