from django.contrib import admin
from common.audit.admin import AuditModelAdmin
from common.audit.variables import audit_fields
from common.singleton_model.admin import SingletonModelAdmin
from translation.methods import full_translate
from system_info.models import SystemInfo, ShamCashAccount


@admin.register(SystemInfo)
class SystemInfoAdmin(SingletonModelAdmin, AuditModelAdmin):
    list_display = (
        'id',
        *full_translate('privacy_policy'),
        *full_translate('term_of_us'),
        *full_translate('about_us'),
        *audit_fields,
    )
    list_editable = (
        *full_translate('privacy_policy'),
        *full_translate('term_of_us'),
        *full_translate('about_us'),
    )


@admin.register(ShamCashAccount)
class ShamCashAccountAdmin(AuditModelAdmin):
    list_display = (
        'id',
        'holder_name',
        'phone_number',
        'notes',
        *audit_fields,
    )
    list_editable = (
        'holder_name',
        'phone_number',
        'notes',
    )

    def has_add_permission(self, request):
        # Only one ShamCashAccount may exist at a time — the record has to
        # be deleted first before a new one can be added.
        return not ShamCashAccount.objects.exists()
