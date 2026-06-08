from rest_framework.permissions import IsAuthenticated
from rest_framework import viewsets
from address.models import Address
from address.serializers import AddressSerializer

class AddressView(viewsets.ModelViewSet):
        http_method_names = ['post', 'get', 'put', 'patch','delete']
        permission_classes = (IsAuthenticated, )
        serializer_class = AddressSerializer

        def get_queryset(self):
            return Address.objects.filter(user=self.request.user)          

        def perform_create(self, serializer):
            serializer.save(user=self.request.user)  

        def perform_update(self, serializer):
            serializer.save(user=self.request.user)    