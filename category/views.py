from rest_framework.viewsets import ModelViewSet
from common.rest_framework.permissions import ModelPermissions, IsAdmin
from category.models import Category
from category.filters import CategoryFilter
from category.serializers import (
    AdminCategorySerializer,
    AdminUpdateCategorySerializer,
    CategorySerializer,
    TreeCategorySerializer,
)


class AdminCategoryViewSet(ModelViewSet):
    http_method_names = ('post', 'put', 'patch', 'get')
    permission_models = Category
    permission_classes = (ModelPermissions, IsAdmin)
    queryset = Category.objects.all()
    filterset_class = CategoryFilter
    serializer_class = AdminCategorySerializer

    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return AdminUpdateCategorySerializer
        return AdminCategorySerializer


class UserCategoryViewSet(ModelViewSet):
    http_method_names = ('get',)
    queryset = Category.objects.all()
    filterset_class = CategoryFilter
    serializer_class = CategorySerializer


class TreeCategoryViewSet(ModelViewSet):
    http_method_names = ('get',)
    queryset = Category.objects.all()
    filterset_class = CategoryFilter
    serializer_class = TreeCategorySerializer
