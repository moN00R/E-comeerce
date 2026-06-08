from rest_framework.routers import DefaultRouter
from address.views import AddressView

router = DefaultRouter()
router.register('', AddressView, basename='address')

urlpatterns = router.urls