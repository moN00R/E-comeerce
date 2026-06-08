from rest_framework import serializers
from banner.models import Banner

class BannerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Banner
        fields = ['id', 'title', 'image', 'url', 'is_active', 'order']
        