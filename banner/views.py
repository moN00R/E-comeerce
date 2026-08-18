from django.db.models import Q
from django.utils import timezone
from rest_framework.viewsets import ModelViewSet
from common.rest_framework.permissions import IsAdmin
from banner.models import Banner
from banner.serializers import BannerSerializer, AdminBannerSerializer


class BannerViewSet(ModelViewSet):
    http_method_names = ('get', )
    serializer_class = BannerSerializer

    def get_queryset(self):
        return Banner.objects.filter(
            Q(expired_at__isnull=True) | Q(expired_at__gt=timezone.now()),
            is_active=True,
        ).select_related('product_id', 'category_id')


class AdminBannerViewSet(ModelViewSet):
    permission_classes = (IsAdmin, )
    serializer_class = AdminBannerSerializer
    queryset = Banner.objects.all()
