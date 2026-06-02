from django.contrib import admin
from common.audit.admin import AuditModelAdmin
from common.audit.variables import audit_fields
from translation.methods import full_translate
from category.models import Category


@admin.register(Category)
class CategoryAdmin(AuditModelAdmin):
    list_display = (
        'id',
        *full_translate('name'),
        *full_translate('description'),
        'parent',
        'related_to_shop',
        'related_to_product',
        *audit_fields,
    )
    list_filter = (
        'parent',
        'related_to_shop',
        'related_to_product',
        *audit_fields,
    )
    search_fields = (
        *full_translate('name'),
        *full_translate('description'),
    )
    ordering = (
        '-updated_at',
    )
