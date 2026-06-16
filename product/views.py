from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from common.rest_framework.permissions import IsProvider
from product.models import Product, ProductImage
from product.serializers import (
    GetMyProductSerializer, 
    ProductImageSerializer,
    ProviderProductSerializer,
)


class ProviderProductViewSet(ModelViewSet):
    permission_classes = (IsProvider, )
    queryset = Product.objects.filter(status=Product.STATUS_ACCEPTED)

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return GetMyProductSerializer
        return ProviderProductSerializer 

    

class ProductImageViewSet(ModelViewSet):
    http_method_names = ['get', 'post', 'delete']
    permission_classes = (IsProvider, )
    serializer_class = ProductImageSerializer

    def get_queryset(self):
        return ProductImage.objects.filter(product__shop__user=self.request.user)
