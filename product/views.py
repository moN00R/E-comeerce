from django.db.models import Avg, Count, Exists, OuterRef
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from rest_framework.response import Response
from common.rest_framework.permissions import IsStaff, IsCustomer, IsAdmin
from shop.methods import get_staff_shops
from product.models import Product, ProductImage, FavoriteProduct
from product.filters import ProductFilter, ProductImageFilter
from product.serializers import (
    GetProductSerializer,
    ProductImageSerializer,
    StaffProductSerializer,
    AdminProductSerializer,
)


def with_product_related(queryset):
    '''Related-object prefetching + rating aggregate shared by every GetProductSerializer-backed queryset.'''
    return queryset.select_related(
        'category',
        'currency',
        'shop',
        'shop__user_profile',
        'shop__parent',
    ).prefetch_related(
        'images',
        'shop__categories',
        'values__attribute__choices',
    ).annotate(
        average_rating=Avg('reviews__rating'),
        review_count=Count('reviews', distinct=True),
    )


class ProductViewSet(ModelViewSet):
    permission_classes = (IsStaff, )
    filterset_class = ProductFilter
    search_fields = ('name', 'description')
    ordering_fields = ('price', 'quantity', 'created_at')

    def get_queryset(self):
        return with_product_related(
            Product.objects.filter(shop__in=get_staff_shops(self.request.user))
        )

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return GetProductSerializer
        return StaffProductSerializer


class ProductImageViewSet(ModelViewSet):
    http_method_names = ('get', 'post', 'delete')
    permission_classes = (IsStaff, )
    serializer_class = ProductImageSerializer
    filterset_class = ProductImageFilter

    def get_queryset(self):
        return ProductImage.objects.filter(
            product__shop__in=get_staff_shops(self.request.user)
        )

# -----------------------------------------------------------------------------------------------------

class AdminProductViewSet(ModelViewSet):
    http_method_names = ('get', 'patch')
    permission_classes = (IsAdmin, )
    filterset_class = ProductFilter
    search_fields = ('name', 'description')
    ordering_fields = ('price', 'quantity', 'created_at')
    queryset = with_product_related(Product.objects.all())

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return GetProductSerializer
        return AdminProductSerializer

# -----------------------------------------------------------------------------------------------------

class CustomerProductViewSet(ModelViewSet):
    http_method_names = ('get', 'put')
    permission_classes = (IsCustomer, )
    serializer_class = GetProductSerializer
    filterset_class = ProductFilter
    search_fields = ('name', 'description')
    ordering_fields = ('price', 'created_at', 'average_rating')

    def get_queryset(self):
        qs = with_product_related(Product.objects.filter(
            status__in=[
                Product.STATUS_ACCEPTED,
                Product.STATUS_OUT_OF_STOCK,
            ]
        ))
        user = self.request.user
        if user.is_authenticated:
            favorite_subquery = FavoriteProduct.objects.filter(
                user=user,
                product_id=OuterRef('pk'),
                deleted__isnull=True,
            )
            qs = qs.annotate(is_favorite=Exists(favorite_subquery))
        return qs

    @action(detail=True, methods=['put'], url_path='switch-favorite')
    def switch_favorite(self, request, *args, **kwargs):
        product = self.get_object()
        user = request.user
        favorite_product = FavoriteProduct.all_objects.filter(user=self.request.user, product_id=product.id).first()
        if not favorite_product:
            user.favorite_products.add(product)

        elif not favorite_product.deleted:
            favorite_product.delete()
            
        else:
            favorite_product.deleted = None
            favorite_product.save()

        return self.retrieve(request, *args, **kwargs)

    @action(detail=False, methods=['get'], url_path='favorites')
    def favorites(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset()).filter(is_favorite=True)

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
