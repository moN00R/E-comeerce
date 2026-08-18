from rest_framework.viewsets import ModelViewSet
from common.rest_framework.permissions import IsAdmin, ModelPermissions
from attribute.models import Attribute
from attribute.filters import AttributeFilter
from attribute.serializers import (
    AttributeSerializer,
    GetAdminAttributeSerializer,
    CreateAdminAttributeSerializer,
    UpdateAdminAttributeSerializer,
)


class AdminAttributeViewSet(ModelViewSet):
    permission_classes = (IsAdmin, ModelPermissions)
    permission_models = Attribute
    queryset = Attribute.objects.all().select_related('category').prefetch_related('choices')
    filterset_class = AttributeFilter
    serializer_class_method_map = {
        'GET': GetAdminAttributeSerializer,
        'POST': CreateAdminAttributeSerializer,
        'PUT': UpdateAdminAttributeSerializer,
        'PATCH': UpdateAdminAttributeSerializer,
    }
    
    def get_serializer_class(self):
        return self.serializer_class_method_map[self.request.method]


class AttributeViewSet(ModelViewSet):
    http_method_names = ['get']
    queryset = Attribute.objects.filter(is_active=True).prefetch_related('choices')
    filterset_class = AttributeFilter
    serializer_class = AttributeSerializer
