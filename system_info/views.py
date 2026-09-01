from rest_framework.generics import CreateAPIView, RetrieveAPIView, RetrieveUpdateDestroyAPIView
from common.rest_framework.permissions import IsAdmin
from system_info.models import SystemInfo, ShamCashAccount
from system_info.serializers import (
    AdminSystemInfoSerializer,
    SystemInfoSerializer,
    AdminShamCashAccountSerializer,
    ShamCashAccountSerializer,
)


class AdminSystemInfoView(RetrieveAPIView, CreateAPIView):
    permission_classes = (IsAdmin, )
    serializer_class = AdminSystemInfoSerializer

    def get_object(self):
        return SystemInfo.objects.filter().first()


class SystemInfoView(RetrieveAPIView):
    serializer_class = SystemInfoSerializer

    def get_object(self):
        return SystemInfo.objects.filter().first()


class AdminShamCashAccountView(RetrieveUpdateDestroyAPIView, CreateAPIView):
    permission_classes = (IsAdmin, )
    serializer_class = AdminShamCashAccountSerializer

    def get_object(self):
        return ShamCashAccount.objects.filter().first()


class ShamCashAccountView(RetrieveAPIView):
    serializer_class = ShamCashAccountSerializer

    def get_object(self):
        return ShamCashAccount.objects.filter().first()
