from rest_framework import serializers
from users.models import User


class AuthUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'id',
            
            'is_active',
            'is_superuser',
            'is_admin',
            'is_provider',
            'is_customer',

            'date_joined',
            'first_login',
            'last_login',
            'last_refresh',

            'email',
            'email_verified',

            'phone_number',
            'phone_number_verified',

            'id_image',
            'paperwork_images',

            'language_code',
 
            'user_permissions',
            'groups',
        )  
