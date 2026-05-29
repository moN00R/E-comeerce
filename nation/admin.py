from django.contrib import admin
from common.audit.admin import AuditModelAdmin
from common.audit.variables import audit_fields
from translation.methods import full_translate
from nation.models import Country, City


@admin.register(Country)
class CountryAdmin(AuditModelAdmin):
    list_display = (
        'id',
        *full_translate('name'),
        'short_code',
        *audit_fields,
    )
    list_filter = (
        *audit_fields,
    )
    search_fields = (
        *full_translate('name'),
        'short_code',
    )
    ordering = (
        '-updated_at',
    )

@admin.register(City)
class CityAdmin(AuditModelAdmin):
    list_display = (
        'id',
        *full_translate('name'),
        'country',
        *audit_fields,
    )
    list_filter = (
        'country',
        *audit_fields,
    )
    search_fields = (
        *full_translate('name'),
        'country__name',
    )
    ordering = (
        '-updated_at',
    )
