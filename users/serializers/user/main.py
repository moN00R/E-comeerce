from django.contrib.auth.hashers import make_password
from common.audit.variables import audit_fields
from rest_framework import serializers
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
            'language_code',

            'user_permissions',
            'groups',
        )
    
    def validate(self, attrs):
        validated_data = super().validate(attrs)
        user = self.context['request'].user

        password = validated_data.pop('password', None)
        email = validated_data.pop('email', None)
        id_image = validated_data.get('id_image')
        paperwork_image = validated_data.get('paperwork_image')

        if validated_data.get('is_provider'):
            if not (id_image and paperwork_image and password ):
                raise serializers.ValidationError("A password and id_image and paperwork_image are required for provider users.")
        if password:
            validated_data['password'] = make_password(password)
        if email:
            validated_data['email'] = User.objects.normalize_email(email)

        if validated_data.get('status_as_provider') != user.status_as_provider:
            validated_data['stats_as_provider_checked_by'] = User.STATUS_AS_PROVIDER_CHECKED_BY_ADMIN
            user.save()
            
        return validated_data
    
    def to_representation(self, instance):
        return GetFullUserSerializer(instance, context=self.context).data
