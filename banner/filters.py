from django_filters import rest_framework as filters
from common.rest_framework.filters import FilterLookupExpr
from banner.models import Banner


class BannerFilter(filters.FilterSet):
    class Meta:
        model = Banner
        fields = {
            'product_id': FilterLookupExpr.OTHER,
            'category_id': FilterLookupExpr.OTHER,
            'is_active': FilterLookupExpr.BOOLEAN,
            'expired_at': FilterLookupExpr.DATETIME,
        }
