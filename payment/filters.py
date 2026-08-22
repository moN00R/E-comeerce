from django_filters import rest_framework as filters
from common.rest_framework.filters import FilterLookupExpr
from payment.models import PaymentMethod


class PaymentMethodFilter(filters.FilterSet):
    class Meta:
        model = PaymentMethod
        fields = {
            'type': FilterLookupExpr.NUMBER,
            'active': FilterLookupExpr.BOOLEAN,
        }
