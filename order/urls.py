from rest_framework import routers
from order.views import CustomerOrderView, DriverOrderView, ShopOrderView, AdminOrderView

router = routers.DefaultRouter()
router.register('my-orders', CustomerOrderView, basename='my-orders')
router.register('driver-orders', DriverOrderView,   basename='driver-orders')
router.register('shop-orders', ShopOrderView,       basename='shop-orders')
router.register('admin-orders',  AdminOrderView,    basename='admin-orders')

urlpatterns = router.urls