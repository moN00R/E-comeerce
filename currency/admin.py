from django.contrib import admin
from common.audit.variables import audit_fields
from common.audit.admin import AuditModelAdmin
from translation.methods import full_translate
from currency.models import Currency


@admin.register(Currency)
class CurrencyAdmin(AuditModelAdmin):
    list_display = (
        'id',
        *full_translate('name'),
        *full_translate('symbol'),
        'exchange_rate',
        'is_primary',
        *audit_fields,
    )
    list_filter = (
        'is_primary',
        *audit_fields,
    )
    search_fields = (
        *full_translate('name'),
        *full_translate('symbol'),
        'exchange_rate',
    )
    ordering = (
        '-updated_at',
    )
