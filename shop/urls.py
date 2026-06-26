from rest_framework import routers
from shop.views import (
    AdminShopView, 
    StaffShopView,
    CustomerShopView,
)

router = routers.DefaultRouter()

router.register('admin-shop', AdminShopView, basename='admin-shop')
router.register('staff-shop', StaffShopView, basename='staff-shop')
router.register('shops', CustomerShopView, basename='shops')

urlpatterns = router.urls
