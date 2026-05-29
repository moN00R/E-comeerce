from rest_framework import routers
from address.views import AddressView


router = routers.DefaultRouter()

router.register('addresses', AddressView, basename='address')

urlpatterns = router.urls
