from django.urls import path
from banner.views import BannerViewSet, AdminBannerViewSet
from rest_framework import routers

router = routers.DefaultRouter()

router.register(f'admin-banners', AdminBannerViewSet, 'admin-banners')
router.register(f'banners', BannerViewSet, 'banners')

urlpatterns = router.urls
