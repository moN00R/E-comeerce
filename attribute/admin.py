from django.contrib import admin
from common.audit.admin import AuditModelAdmin
from common.audit.variables import audit_fields
from translation.methods import full_translate
from attribute.models import Attribute, Choice


@admin.register(Attribute)
class AttributeAdmin(AuditModelAdmin):
    list_display = (
        'id',
        'category',
        *full_translate('name'),
        'type',
        'is_multiple',
        'is_required',
        'is_filterable',
        'is_base',
        'is_active',
        *audit_fields,
    )
    list_filter = (
        'category',
        'type',
        'is_multiple',
        'is_required',
        'is_filterable',
        'is_base',
        'is_active',
        *audit_fields,
    )
    search_fields = (
        'category__name',
        *full_translate('name'),
    )
    ordering = (
        '-updated_at',
    )


@admin.register(Choice)
class ChoiceAdmin(AuditModelAdmin):
    list_display = (
        'attribute',
        'value',
        'is_filterable',
        *audit_fields,
    )
    list_filter = (
        'attribute',
        'value',
        'is_filterable',
        *audit_fields,
    )
    search_fields = (
        'attribute__name',
        'value',
    )
    ordering = (
        '-updated_at',
    )

