from django_filters import rest_framework as filters
from common.rest_framework.filters import FilterLookupExpr
from category.methods import get_parents_ids_by_category_id
from attribute.models import Attribute


class AttributeFilter(filters.FilterSet):
    class Meta:
        model = Attribute
        fields = {
            'category': FilterLookupExpr.OTHER,
            'type': FilterLookupExpr.OTHER,
            'name': FilterLookupExpr.STRING,
            'is_multiple': FilterLookupExpr.BOOLEAN,
            'is_required': FilterLookupExpr.BOOLEAN,
            'is_filterable': FilterLookupExpr.BOOLEAN,
            'is_base': FilterLookupExpr.BOOLEAN,
            'is_active': FilterLookupExpr.BOOLEAN,
        }

    category_with_parents = filters.CharFilter(method='filter_category_with_parents')

    def filter_category_with_parents(self, queryset, name, value):
        categories_ids = get_parents_ids_by_category_id(value)
        return queryset.filter(category_id__in=categories_ids)
