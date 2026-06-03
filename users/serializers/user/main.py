from django.contrib.auth.hashers import make_password
from common.audit.variables import audit_fields
from rest_framework import serializers
from rest_framework.serializers import ValidationError
from users.models import User
from users.serializers.group.nested import SmallGroupSerializer
from users.serializers.permission import PermissionSerializer


class GetFullUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'id',
            
            'is_active',
            'is_admin',
            'is_provider',
            'is_customer',

            'date_joined',
            'first_login',
            'last_login',
            'last_refresh',

            'email',
            'email_code_time',
            'email_code_is_valid',
            'email_verified',

            'phone_number',
            'phone_number_verified',

            'id_image',
            'paperwork_image',

            'status_as_provider',
            'stats_as_provider_checked_by',
            'rejection_message',

            'language_code',

            'user_permissions',
            'groups',
            
            *audit_fields,
        )

    user_permissions = PermissionSerializer(many=True)
    groups = SmallGroupSerializer(many=True)


class UpdateFullUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'id',

            'password',
            
            'is_active',
            'is_provider',
            'is_customer',

            'email',
            'email_verified',

            'phone_number',
            'phone_number_verified',

            'id_image',
            'paperwork_image',

            'status_as_provider',
            'rejection_message',
            'language_code',

            'user_permissions',
            'groups',
        )
    
    def validate(self, attrs):
        validated_data = super().validate(attrs)
        password = validated_data.get('password')
        email = validated_data.get('email',)
        id_image = validated_data.get('id_image')
        paperwork_image = validated_data.get('paperwork_image')

        if password:
            validated_data['password'] = make_password(password)
        
        if email:
            validated_data['email'] = User.objects.normalize_email(email)
        
        if validated_data.get('is_provider') == True:
            if not (id_image and paperwork_image and password):
                raise ValidationError("A password and id_image and paperwork_image are required for provider users.")
        else:
            if (id_image or paperwork_image or password):
                raise ValidationError("A password and id_image and paperwork_image are not required for customer users.")

        if validated_data.get('status_as_provider') == User.STATUS_AS_PROVIDER_REJECTED and not validated_data.get('rejection_message'):
            raise ValidationError('You should set a rejection message')
    
        return validated_data
    
    def to_representation(self, instance):
        return GetFullUserSerializer(instance, context=self.context).data
