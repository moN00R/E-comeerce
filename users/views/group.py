from django.contrib.auth.models import Group
from rest_framework.viewsets import ModelViewSet
from common.rest_framework.permissions import ModelPermissions, IsAdmin, IsSuperuser
from users.filters import GroupFilter
from users.serializers.group.main import (
    GetFullGroupSerializer,
    UpdateFullGroupSerializer,
)


class GroupViewSet(ModelViewSet):
    permission_models = Group
    permission_classes = ( (IsSuperuser | (IsAdmin & ModelPermissions)), )
    filterset_class = GroupFilter
    search_fields = ('name',)
    queryset = Group.objects.all() \
        .prefetch_related('permissions__content_type') \
        .prefetch_related('user_set')
    
    def get_serializer_class(self):
        if self.request.method == 'GET':
            return GetFullGroupSerializer
        return UpdateFullGroupSerializer
