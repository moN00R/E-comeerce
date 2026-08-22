from django_filters import rest_framework as filters
from common.rest_framework.filters import FilterLookupExpr
from transaction.models import Transaction


class TransactionFilter(filters.FilterSet):
    class Meta:
        model = Transaction
        fields = {
            'order': FilterLookupExpr.OTHER,
            'type': FilterLookupExpr.NUMBER,
            'payment_type': FilterLookupExpr.NUMBER,
            'status': FilterLookupExpr.NUMBER,
            'amount': FilterLookupExpr.NUMBER,
            'reference': FilterLookupExpr.STRING,
            'created_at': FilterLookupExpr.DATETIME,
        }
