from django.contrib import admin
from common.audit.admin import AuditModelAdmin
from common.audit.variables import audit_fields
from churn.models import ChurnPrediction


@admin.register(ChurnPrediction)
class ChurnPredictionAdmin(AuditModelAdmin):
    list_display = (
        'id',
        'user',
        'risk_score',
        'risk_band',
        'suggested_action',
        'admin_action_status',
        'scored_with',
        'computed_at',
        *audit_fields,
    )
    list_filter = (
        'risk_band',
        'suggested_action',
        'admin_action_status',
        'scored_with',
        *audit_fields,
    )
    search_fields = (
        'user__email',
        'user__phone_number',
    )
    ordering = (
        '-risk_score',
    )
