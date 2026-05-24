from rest_framework import serializers
from users.models import User


class TinyUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'id',
            'email',
            'phone_number',
            'id_image',
            'paperwork_image',
            'rejection_message',
        )
        kwarg = {
            'rejection_message': {
                'read_only': True,
                'required':False
            }
        }


class SmallUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'id',
            
            'email',
            'email_verified',
            
            'phone_number',
            'phone_number_verified',
            
            'is_admin',
            'is_provider',
            'is_customer',
            
            'status_as_provider',
            'rejection_message',
            'stats_as_provider_checked_by',
            
            'id_image',
            'paperwork_image',
        )
