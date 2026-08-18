from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from common.rest_framework.permissions import IsCustomer
from address.models import Address
from address.serializers import AddressGetSerializer, AddressCreateSerializer


class AddressView(ModelViewSet):
    http_method_names = ['post', 'get', 'put', 'patch', 'delete']
    permission_classes = (IsAuthenticated, IsCustomer, )
    serializer_class = AddressGetSerializer

    def get_queryset(self):
        user_profile = getattr(self.request.user, 'user_profile', None)
        if not user_profile:
            return Address.objects.none()
        return Address.objects.filter(user_profile=user_profile)\
            .select_related('user_profile')\
            .select_related('country')\
            .select_related('city')
            

    def get_serializer_class(self):
        if self.request.method in ['GET']:
            return AddressGetSerializer
        return AddressCreateSerializer
