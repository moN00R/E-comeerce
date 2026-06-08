from rest_framework import viewsets
from common.rest_framework.permissions import IsAdmin, IsProvider, IsCustomer
from shop.models import Shop
from shop.serializers import (
    AdminShopSerializer, 
    ProviderShopSerializer,
    CustomerShopSerializer,
)

class AdminShopView(viewsets.ModelViewSet):
    permission_classes = (IsAdmin, )
    serializer_class = AdminShopSerializer
    queryset = Shop.objects.all()\
        .select_related('user_profile')\
        .select_related('parent')\
        .prefetch_related('categories')
    

class ProviderShopView(viewsets.ModelViewSet):
    http_method_names = ('get', 'post', 'put', 'patch')
    permission_classes = (IsProvider, )
    serializer_class = ProviderShopSerializer
    
    def get_queryset(self):
        owner = self.request.user.user_profile
        return Shop.objects.filter(user_profile=owner)
    

class CustomerShopView(viewsets.ModelViewSet):
    http_method_names = ('get',)
    permission_classes = (IsCustomer, )
    serializer_class = CustomerShopSerializer
    queryset = Shop.objects.filter(is_active=True)
