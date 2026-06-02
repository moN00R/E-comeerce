from django_filters import rest_framework as filters
from common.rest_framework.filters import FilterLookupExpr
from category.models import Category


class CategoryFilter(filters.FilterSet):
    class Meta:
        model = Category
        fields = {
            'parent': FilterLookupExpr.OTHER,
            'name': FilterLookupExpr.STRING,
            'description': FilterLookupExpr.STRING,
            'related_to_shop': FilterLookupExpr.BOOLEAN,
            'related_to_product': FilterLookupExpr.BOOLEAN,
        }
