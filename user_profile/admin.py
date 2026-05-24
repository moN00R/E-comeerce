from django.contrib import admin
from common.audit.admin import AuditModelAdmin
from user_profile.models import UserProfile


@admin.register(UserProfile)
class UserProfileAdmin(AuditModelAdmin):
    list_display = (
        'user',
        'first_name',
        'last_name',
        'gender',
        'birth_date',
    )
    search_fields = (
        'first_name',
        'last_name',
        'user__email',
        'user__phone_number',
    )
    list_filter = (
        'gender',
    )
