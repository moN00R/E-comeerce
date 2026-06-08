from django.urls import path
from banner.views import BannerViewSet, BannerAdminViewSet
from rest_framework import routers

router = routers.DefaultRouter()
router.register(r'banners', BannerAdminViewSet, basename='banner-admin')

urlpatterns = [
    path('banners/', BannerViewSet.as_view(), name='banner-list')
] + router.urls
