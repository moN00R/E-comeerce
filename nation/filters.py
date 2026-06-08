from django_filters import rest_framework as filters
from common.rest_framework.filters import FilterLookupExpr
from nation.models import Country, City


class CountryFilter(filters.FilterSet):
    class Meta:
        model = Country
        fields = {
            'name': FilterLookupExpr.STRING,
            'short_code': FilterLookupExpr.STRING,
        }


class CityFilter(filters.FilterSet):
    class Meta:
        model = City
        fields = {
            'name': FilterLookupExpr.STRING,
            'country': FilterLookupExpr.OTHER,
        }
