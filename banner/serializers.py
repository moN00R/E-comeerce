from rest_framework import serializers
from banner.models import Banner

class BannerSerializer(serializers.ModelSerializer):

    class Meta:
        model = Banner
        fields = [
            'id', 
            'title', 
            'image', 
            'is_active',
            'product_id',
            'category_id',
            ]
        
        def create(self, validated_data):
            return Banner.objects.create(**validated_data)
