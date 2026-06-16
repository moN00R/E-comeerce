from django.shortcuts import render
from rest_framework.viewsets import ModelViewSet
from product.models import Product
from product.serializers import ProductSerializer,AdminProductSerializer


# Create your views here.
class ProductListView(ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer

class AdminProductViewSet(ModelViewSet):
    queryset = Product.objects.all()
    serializer_class = AdminProductSerializer

class UserProductViewSet(ModelViewSet):
    http_method_names = ('get',)
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    read_only_fields = ('id', 'category', 'attribute', 'name', 'description', 'image', 'price', 'stock')

class TreeProductViewSet(ModelViewSet):
    http_method_names = ('get',)
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    read_only_fields = ('id', 'category', 'attribute', 'name', 'description', 'image', 'price', 'stock')