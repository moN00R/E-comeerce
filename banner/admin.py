from django.contrib import admin
from banner.models import Banner
# Register your models here.
@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    list_display = [
        'title', 
        'expired_at', 
        'is_active',
        # 'product_id', 
        'category_id'
    ]

    list_filter = ['is_active']
    search_fields = ['title']

    readonly_fields=['id']

    fieldsets = (( 'General', {
        'fields': (
            'title', 
            'image', 
            'expired_at', 
            'is_active', 
            # 'product_id', 
            'category_id'
            )
    }),
    
    )
    
    ordering = ['created_at']
