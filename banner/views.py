from rest_framework.permissions import IsAuthenticated
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework import viewsets
from banner.models import Banner
from banner.serializers import BannerSerializer
from common.rest_framework.permissions import IsAdmin

class BannerViewSet(ListAPIView):
   serializer_class = BannerSerializer
   
   def get_queryset(self):
        return Banner.objects.filter(is_active=True)

class BannerAdminViewSet(viewsets.ModelViewSet):
    queryset = Banner.objects.all()
    serializer_class = BannerSerializer
    permission_classes = [IsAuthenticated, IsAdmin]
    