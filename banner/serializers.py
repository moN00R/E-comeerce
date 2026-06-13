from rest_framework import serializers
from django.utils import timezone
from common.audit.variables import audit_fields
from banner.models import Banner


class AdminBannerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Banner
        fields = [
            'id', 
            'title', 
            'image', 
            'is_active',
            'expired_at',
            # 'product_id',
            'category_id',
            *audit_fields,
        ]
    

class BannerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Banner
        fields = [
            'id', 
            'title', 
            'image', 
            'is_active',
            'expired_at',
            # 'product_id',
            'category_id',
        ]
