from django.contrib import admin
from common.audit.admin import AuditModelAdmin
from common.audit.variables import audit_fields
from product.models import Product, ProductImage, ProductValue, FavoriteProduct


@admin.register(Product)
class ProductAdmin(AuditModelAdmin):
    list_display = (
        'id',

        'shop',
        'category',

        'name',
        'description',
        'cover_image',
        
        'price',
        'currency',

        'status',
        'rejection_message',

        *audit_fields,
    )
    list_filter = (
        'shop',
        'category',
        'price',
        'currency',
        'status',
        *audit_fields,
    )
    search_fields = (
        'title',
        'description',

        'address',
        'longitude',
        'latitude',
        
        'rejection_message',
    )
    ordering = (
        '-updated_at',
    )


@admin.register(ProductImage)
class ProductImageAdmin(AuditModelAdmin):
    list_display = (
        'id',
        'product',
        'image',
        *audit_fields,
    )
    list_filter = (
        'product',
        *audit_fields,
    )
    search_fields = (
        'product__title',
        'product__description',
    )
    ordering = (
        '-updated_at',
    )


@admin.register(ProductValue)
class ProductValueAdmin(AuditModelAdmin):
    list_display = (
        'id',
        'product',
        'attribute',
        'value',
        'min',
        'max',
        *audit_fields,
    )
    list_filter = (
        'product',
        'attribute',
        *audit_fields,
    )
    search_fields = (
        'value',
        'min',
        'max',
    )
    ordering = (
        '-updated_at',
    )


@admin.register(FavoriteProduct)
class FavoriteProductAdmin(AuditModelAdmin):
    list_display = (
        'id',
        'user',
        'product',
        *audit_fields,
    )
    list_filter = (
        'user',
        'product',
        *audit_fields,
    )
    search_fields = (
        'product__title',
        'product__description',
        'user__email',
        'user__phone_number',
    )
    ordering = (
        '-updated_at',
    )
