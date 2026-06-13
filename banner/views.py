from rest_framework.viewsets import ModelViewSet
from common.rest_framework.permissions import IsUser, IsAdmin
from banner.models import Banner
from banner.serializers import BannerSerializer, AdminBannerSerializer


class BannerViewSet(ModelViewSet):
    http_method_names = ('get', )
    permission_classes = (IsUser, )
    serializer_class = BannerSerializer
    queryset = Banner.objects.filter(is_active=True)


class AdminBannerViewSet(ModelViewSet):
    permission_classes = (IsAdmin, )
    serializer_class = AdminBannerSerializer
    queryset = Banner.objects.all()
