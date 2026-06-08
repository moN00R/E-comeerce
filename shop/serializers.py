from rest_framework import serializers
from shop.models import Shop
from common.audit.variables import audit_fields


class AdminShopSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Shop
        fields = (
            'id',
            
            'user_profile',
            'parent',
            'categories',

            'name',
            'description',
            'image',

            'address_description',
            'latitude',
            'longitude',

            'is_active',
            'is_base',
            *audit_fields,
        )
    
    def validate(self, attrs):
        validated_data =  super().validate(attrs)
        
        for category in validated_data['categories']:
            if not category.related_to_shop:
                raise serializers.ValidationError(f"The category '{category.name}' is not marked as a valid shop category.")

        return validated_data
    

class ProviderShopSerializer(serializers.ModelSerializer):
    categories = serializers.StringRelatedField(many=True, read_only=True)
    parent = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Shop
        fields = (
            'id',

            'parent',
            'categories',

            'name',
            'description',
            'image',

            'address_description',
            'latitude',
            'longitude',

            'is_active',
            'is_base'
        )        
    
    def validate(self, attrs):
        validated_data =  super().validate(attrs)
        
        for category in validated_data['categories']:
            if not category.related_to_shop:
                raise serializers.ValidationError(f"The category '{category.name}' is not marked as a valid shop category.")
            
        return validated_data
    
    def create(self, validated_data):
        validated_data['user_profile'] = self.context['request'].user.user_profile
        return super().create(validated_data)


class CustomerShopSerializer(serializers.ModelSerializer):
     user_profile = serializers.StringRelatedField(read_only=True)
     parent = serializers.StringRelatedField(read_only=True)
     categories = serializers.StringRelatedField(read_only=True, many=True)
     class Meta:
        model = Shop
        fields = (
            'id',
            
            'user_profile',
            'parent',
            'categories',

            'name',
            'description',
            'image',

            'address_description',
            'latitude',
            'longitude',

            'is_active',
            'is_base'
        )
