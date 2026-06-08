from django.contrib import admin
from .models import Address
from simple_history.admin import SimpleHistoryAdmin

@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'name',
        'user_profile',
        'country',
        'city',
        'street',
        'is_primary'
    ]
    
    list_filter = [
        'city',
        'country',
        'is_primary'
    ]
    
    search_fields = [
        'user__profile__username',
        'name',
        'street'
    ]

    autocomplete_fields = [
        'user_profile',
        'country',
        'city'
        ]

    fieldsets = (
        ('Owner Info', {
            'fields': ('user_profile',)
        }),
        ('Address Details', {
            'fields': ('name', 'country', 'city', 'street')
        }),
        ('Additional Info', {
            'fields': ('is_primary',)
        }),
    )
