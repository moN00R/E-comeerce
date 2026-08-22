from django_filters import rest_framework as filters
from common.rest_framework.filters import FilterLookupExpr
from product.models import Product, ProductImage


class ProductFilter(filters.FilterSet):
    class Meta:
        model = Product
        fields = {
            'category': FilterLookupExpr.OTHER,
            'shop': FilterLookupExpr.OTHER,
            'currency': FilterLookupExpr.OTHER,
            'status': FilterLookupExpr.NUMBER,
            'price': FilterLookupExpr.NUMBER,
            'quantity': FilterLookupExpr.NUMBER,
            'name': FilterLookupExpr.STRING,
        }


class ProductImageFilter(filters.FilterSet):
    class Meta:
        model = ProductImage
        fields = {
            'product': FilterLookupExpr.OTHER,
        }
