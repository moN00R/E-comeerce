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
    # Category.clean() caps a parent chain at 5 deep, so 5 levels of
    # 'children' prefetch covers every possible tree — get_children() then
    # reads instance.children.all() straight off this prefetch cache instead
    # of issuing a fresh query per node.
    queryset = Category.objects.all().prefetch_related(
        'children',
        'children__children',
        'children__children__children',
        'children__children__children__children',
        'children__children__children__children__children',
    )
    filterset_class = CategoryFilter
    serializer_class = TreeCategorySerializer
