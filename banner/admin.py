from django.contrib import admin
from banner.models import Banner
# Register your models here.
@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    list_display = ['title', 'is_active', 'order']
    list_filter = ['is_active']
    search_fields = ['title']

    readonly_fields=['id']

    fieldsets = (( 'General', {
        'fields': ('title', 'image', 'url', 'is_active', 'order')
    }),
    
    )
    ordering = ['order']
