from rest_framework.viewsets import ModelViewSet
from common.rest_framework.permissions import IsStaff, IsCustomer
from product.models import Product, ProductImage
from product.serializers import (
    GetProductSerializer, 
    ProductImageSerializer,
    StaffProductSerializer,
)


class ProductViewSet(ModelViewSet):
    permission_classes = (IsStaff, )
    queryset = Product.objects.filter(status=Product.STATUS_ACCEPTED)

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return GetProductSerializer
        return StaffProductSerializer 

    

class ProductImageViewSet(ModelViewSet):
    http_method_names = ('get', 'post', 'delete')
    permission_classes = (IsStaff, )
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
