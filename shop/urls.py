from rest_framework import routers
from shop.views import (
    AdminShopView, 
    ProviderShopView,
    CustomerShopView,
)

router = routers.DefaultRouter()

router.register('admin-shop', AdminShopView, basename='admin-shop')
router.register('provider-shop', ProviderShopView, basename='provider-shop')
router.register('shops', CustomerShopView, basename='shops')

urlpatterns = router.urls
