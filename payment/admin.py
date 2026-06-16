from django.contrib import admin
from common.audit.admin import AuditModelAdmin
from common.audit.variables import audit_fields
from translation.methods import full_translate
from payment.models import PaymentMethod


@admin.register(PaymentMethod)
class PaymentMethodAdmin(AuditModelAdmin):
    list_display = (
        'id',
        *full_translate('name'),
        *full_translate('description'),
        *full_translate('bank_details'),
        'type',
        'icon',
        'active',
        *audit_fields,
    )
    list_filter = (
        'type',
        'active',
        *audit_fields,
    )
    search_fields = (
        *full_translate('name'),
        *full_translate('description'),
        *full_translate('bank_details'),
    )
    ordering = (
        '-updated_at',
    )
