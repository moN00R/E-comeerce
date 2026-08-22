from django_filters import rest_framework as filters
from common.rest_framework.filters import FilterLookupExpr
from order.models import Order


class OrderFilter(filters.FilterSet):
    class Meta:
        model = Order
        fields = {
            'status': FilterLookupExpr.NUMBER,
            'payment_method': FilterLookupExpr.OTHER,
            'driver': FilterLookupExpr.OTHER,
            'user': FilterLookupExpr.OTHER,
            'order_number': FilterLookupExpr.STRING,
            'created_at': FilterLookupExpr.DATETIME,
            'total': FilterLookupExpr.NUMBER,
        }
