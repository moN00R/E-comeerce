from django.contrib import admin
from .models import Address


@admin.register(Address)
class AddressAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'user',
        'city',
        'is_primary',
        'created_at',
    ]
    
    list_filter = [
        'is_primary',
        'created_at',
    ]
    
    search_fields = [
        'user__username',
        'city',
        'phone',
    ]
    
    readonly_fields = [
        'id',
        'created_at',
        'updated_at',
    ]
    
    fieldsets = (
        ('User & Type', {
            'fields': ('user','is_primary')
        }),
        ('Recipient Details', {
            'fields': ('phone',)
        }),
        ('Address Information', {
            'fields': (
                'street_address',
                'apartment_address',
                'city',
                'state',
            )
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    ordering = ['-is_primary', '-created_at']
    
    def get_readonly_fields(self, request, obj=None):
        readonly = list(self.readonly_fields)
        if obj:
            readonly.append('user')
        return readonly