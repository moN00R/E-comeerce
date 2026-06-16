from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from common.rest_framework.permissions import IsProvider, IsCustomer
from product.models import Product, ProductImage
from product.serializers import (
    GetProductSerializer, 
    ProductImageSerializer,
    ProviderProductSerializer,
)


class ProviderProductViewSet(ModelViewSet):
    permission_classes = (IsProvider, )
    queryset = Product.objects.filter(status=Product.STATUS_ACCEPTED)

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return GetProductSerializer
        return ProviderProductSerializer 

    

class ProviderProductImageViewSet(ModelViewSet):
    http_method_names = ('get', 'post', 'delete')
    permission_classes = (IsProvider, )
    serializer_class = ProductImageSerializer

    def get_queryset(self):
        return ProductImage.objects.filter(product__shop__user=self.request.user)

# -----------------------------------------------------------------------------------------------------

class CustomerProductViewSet(ModelViewSet):
    http_method_names = ('get', )
    permission_classes = (IsCustomer, )
    serializer_class = GetProductSerializer
    queryset = Product.objects.filter(
        status__in=[
            Product.STATUS_ACCEPTED,
            Product.STATUS_OUT_OF_STOCK,
        ]
    )
