from rest_framework import serializers
from common.audit.variables import audit_fields
from category.models import Category
from users.models import User
from user_profile.serializers import UserCreateGetProfileSerializer
from shop.models import Shop, ShopEmployee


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
    

class StaffShopSerializer(serializers.ModelSerializer):
    categories = serializers.PrimaryKeyRelatedField(many=True, queryset=Category.objects.all())
    parent = serializers.PrimaryKeyRelatedField(queryset=Shop.objects.all(), required=False, allow_null=True)
    allows_branches = serializers.BooleanField(required=False, default=True)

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
            'is_base',
            'allows_branches',
        )
    
    def validate(self, attrs):
        validated_data =  super().validate(attrs)
        user = self.context['request'].user
        if user.staff_type == User.STAFF_EMPLOYEE:
            raise serializers.ValidationError('Employee staff cannot do any action on shops.')
        if user.staff_type == User.STAFF_OWNER and user.status_as_staff != User.STATUS_AS_STAFF_ACCEPTED:
            raise serializers.ValidationError('Your staff account is not approved yet. Please wait for admin approval before setting up your shop.')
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


class ShopEmployeeSerializer(serializers.ModelSerializer):
    profile = UserCreateGetProfileSerializer(source='user_profile', read_only=True)
    shop_name = serializers.CharField(source='shop.name', read_only=True)

    class Meta:
        model = ShopEmployee
        fields = (
            'id',
            'shop',
            'shop_name',
            'profile',
        )