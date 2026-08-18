from django.contrib import admin
from common.audit.admin import AuditModelAdmin
from common.audit.variables import audit_fields
from feedback.models import Feedback


@admin.register(Feedback)
class FeedbackAdmin(AuditModelAdmin):
    list_display = (
        'id',
        'user',
        'product',
        'rating',
        'body',
        *audit_fields,
    )
    list_filter = (
        'rating',
        *audit_fields,
    )
    search_fields = (
        'body',
    )
    ordering = (
        '-updated_at',
    )