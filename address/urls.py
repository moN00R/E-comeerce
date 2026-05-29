from django.urls import path, include
from rest_framework import routers
from address.views import AddressViewSet

router = routers.DefaultRouter()
router.register('addresses', AddressViewSet, basename='address')

urlpatterns = router.urls+[
    path('addresses/', include(router.urls)),]