from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet
from banner.models import Banner
from banner.serializers import BannerSerializer
from common.rest_framework.permissions import IsAdmin


class BannerViewSet(ModelViewSet):
    http_method_names = ('get', )
    serializer_class = BannerSerializer
    permission_classes = (IsAuthenticated, )
    queryset = Banner.objects.filter(is_active=True)


class BannerAdminViewSet(ModelViewSet):
    queryset = Banner.objects.all()
    serializer_class = BannerSerializer
    permission_classes = [IsAuthenticated, IsAdmin]
