from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin
from .models import Address


@admin.register(Address)
class AddressAdmin(SimpleHistoryAdmin):

    
    list_display = ('id', 'name', 'user_profile', 'country', 'city', 'street', 'is_primary')
    
    list_filter = ('is_primary', 'country', 'city')
    
    search_fields = ('user_profile__user__username', 'street', 'name')
    
    autocomplete_fields = ('user_profile', 'country', 'city')
    
    fieldsets = (
        ('Owner Info', {
            'fields': ('user_profile',)
        }),
        ('Location Details', {
            'fields': ('country', 'city', 'street', 'apartment', 'name')
        }),
        ('Status', {
            'fields': ('is_primary',)
        }),
    )
