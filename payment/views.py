from django.db import models
from rest_framework.viewsets import ModelViewSet
from common.rest_framework.permissions import IsAdmin, ModelPermissions
from payment.models import PaymentMethod
from payment.serializers import (
    PaymentMethodSerializer, 
    GetAdminPaymentMethodSerializer, 
    AdminPaymentMethodSerializer,
)


class PaymentMethodViewSet(ModelViewSet):
    http_method_names = ('get', )
    queryset = PaymentMethod.objects.filter(active=True)
    serializer_class = PaymentMethodSerializer


class AdminPaymentMethodViewSet(ModelViewSet):
    permission_classes = (ModelPermissions, IsAdmin)
    permission_models = (PaymentMethod, )
    queryset = PaymentMethod.objects.all().prefetch_related('subscriptions')
    
    def get_serializer_class(self):
        if self.request.method == 'GET':
            return GetAdminPaymentMethodSerializer
        return AdminPaymentMethodSerializer
