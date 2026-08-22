from django.db import models
from rest_framework.viewsets import ModelViewSet
from common.rest_framework.permissions import IsAdmin
from payment.models import PaymentMethod
from payment.filters import PaymentMethodFilter
from payment.serializers import (
    PaymentMethodSerializer,
    GetAdminPaymentMethodSerializer,
    AdminPaymentMethodSerializer,
)


class PaymentMethodViewSet(ModelViewSet):
    http_method_names = ('get', )
    queryset = PaymentMethod.objects.filter(active=True)
    serializer_class = PaymentMethodSerializer
    filterset_class = PaymentMethodFilter
    search_fields = ('name', 'description')


class AdminPaymentMethodViewSet(ModelViewSet):
    permission_classes = (IsAdmin,)
    queryset = PaymentMethod.objects.all()
    filterset_class = PaymentMethodFilter
    search_fields = ('name', 'description')

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return GetAdminPaymentMethodSerializer
        return AdminPaymentMethodSerializer
