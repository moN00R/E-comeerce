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
            'is_staff',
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

            'status_as_staff',
            'stats_as_staff_checked_by',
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
            'is_staff',

            'email',
            'email_verified',

            'phone_number',
            'phone_number_verified',

            'id_image',
            'paperwork_image',
            'staff_type',

            'status_as_staff',
            'rejection_message',
            'language_code',

            'user_permissions',
            'groups',
        )
    
    def validate_email(self, value):
        return User.objects.normalize_email(value)

    def validate(self, attrs):
        validated_data = super().validate(attrs)
        user = self.context['request'].user

        password = validated_data.get('password')
        id_image = validated_data.get('id_image')
        paperwork_image = validated_data.get('paperwork_image')

        if password:
            validated_data['password'] = make_password(password)

        if user.is_admin:
            if validated_data.get('is_staff') == True:
                if validated_data.get('staff_type') == User.STAFF_OWNER:
                    if not (id_image and paperwork_image and password):
                            raise ValidationError("A password and id_image and paperwork_image are required for staff users.")
            else:
                if (id_image or paperwork_image or password):
                    raise ValidationError("A password and id_image and paperwork_image are not required for customer users.")

            if validated_data.get('status_as_staff') == User.STATUS_AS_STAFF_REJECTED and not validated_data.get('rejection_message'):
                raise ValidationError('You should set a rejection message')
        
        if user.is_staff and user.staff_type == User.STAFF_OWNER:
            validated_data['is_staff'] = True
            validated_data['staff_type'] = User.STAFF_EMPLOYEE
            validated_data['status_as_staff'] = User.STATUS_AS_STAFF_ACCEPTED
        return validated_data

    def update(self, instance, validated_data):
        from users.methods import notify_staff_status_changed

        old_status_as_staff = instance.status_as_staff
        instance = super().update(instance, validated_data)

        if instance.status_as_staff != old_status_as_staff and instance.status_as_staff in (
            User.STATUS_AS_STAFF_ACCEPTED,
            User.STATUS_AS_STAFF_REJECTED,
        ):
            notify_staff_status_changed(instance)

        return instance

    def to_representation(self, instance):
        return GetFullUserSerializer(instance, context=self.context).data
