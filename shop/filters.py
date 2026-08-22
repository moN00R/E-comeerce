from django_filters import rest_framework as filters
from common.rest_framework.filters import FilterLookupExpr
from shop.models import Shop, ShopEmployee


class ShopFilter(filters.FilterSet):
    class Meta:
        model = Shop
        fields = {
            'name': FilterLookupExpr.STRING,
            'parent': FilterLookupExpr.OTHER,
            'categories': FilterLookupExpr.OTHER,
            'is_active': FilterLookupExpr.BOOLEAN,
            'is_base': FilterLookupExpr.BOOLEAN,
        }


class ShopEmployeeFilter(filters.FilterSet):
    class Meta:
        model = ShopEmployee
        fields = {
            'shop': FilterLookupExpr.OTHER,
        }
