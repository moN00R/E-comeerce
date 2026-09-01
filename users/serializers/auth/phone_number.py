from django.utils.translation import gettext_lazy as _
from django.contrib.auth.hashers import check_password
from django.shortcuts import get_object_or_404
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from common.rest_framework.headers import get_app_type, APP_TYPE_CUSTOMER, APP_TYPE_STAFF, APP_TYPE_DRIVER
from users.models import User
from users.validators import validate_phone_number_login, validate_user_code
from users.methods import login, verify_phone_number, staff_status
from users.serializers.auth.base import AuthUserSerializer
from users.common_error_messages import INCORRECT_LOGIN_DATA, NOT_REGISTERED_USER
from users.verification.phone_number import (
    send_verification_code_phone_number_message_to_user,
)


class ChangePhoneNumberSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('phone_number', )

    def update(self, user, validated_data):
        validated_data['phone_number_verified'] = False
        ret = super().update(user, validated_data)
        send_verification_code_phone_number_message_to_user(user)
        return ret
    
    def to_representation(self, user):
        return AuthUserSerializer(user, context=self.context).data


class SendPhoneNumberVerificationCodeSerializer(serializers.Serializer):
    phone_number = serializers.CharField()

    def validate(self, attrs):
        validated_data = super().validate(attrs)
        user = get_object_or_404(User, phone_number=validated_data['phone_number'])
        validate_phone_number_login(user)
        send_verification_code_phone_number_message_to_user(user)
        return {}


class VerifyPhoneNumberSerializer(serializers.Serializer):
    phone_number = serializers.CharField()
    code = serializers.CharField()

    def validate(self, attrs):
        validated_data = super().validate(attrs)
        user = get_object_or_404(User, phone_number=validated_data['phone_number'])
        validate_phone_number_login(user)
        validate_user_code(user, 'phone_number_code', validated_data['code'])        
        extra_data = verify_phone_number(user, self.context['request'])
        ret = AuthUserSerializer(user, context=self.context).data
        ret.update({
            **extra_data, 
            **staff_status(user)})
        return ret


class PhoneNumberLogInSerializer(serializers.Serializer):
    phone_number = serializers.CharField()
    password = serializers.CharField(required=False, allow_blank=True)

    def validate(self, attrs):
        validated_data = super().validate(attrs)

        phone_number = validated_data.get('phone_number')
        password = validated_data.get('password')

        try:
            user = User.objects.get(phone_number=phone_number)
        except User.DoesNotExist:
            raise ValidationError(NOT_REGISTERED_USER)

        validate_phone_number_login(user)
        extra_data = {}

        app_type = get_app_type(self.context['request'])

        if app_type == APP_TYPE_STAFF:

            if not user.is_staff:
                raise ValidationError(_('This account is not a staff account.'))

            if not password:
                raise ValidationError(_('Password is required for staff login.'))

            if user.staff_type == User.STAFF_OWNER:
                if not user.phone_number_verified:
                    send_verification_code_phone_number_message_to_user(user)
                    raise ValidationError(
                        _('Phone number is not verified.')
                    )

                if not user.id_image or not user.paperwork_image:
                    raise ValidationError(
                        _('Staff documents are incomplete.')
                    )

                if user.status_as_staff == User.STATUS_AS_STAFF_REJECTED:
                    raise ValidationError(
                        _('Staff documents rejected: %(reason)s') % {
                            'reason': user.rejection_message or ''
                        }
                    )

                if user.status_as_staff != User.STATUS_AS_STAFF_ACCEPTED:
                    raise ValidationError(
                        _('Staff account is not accepted yet.')
                    )

            if not check_password(password, user.password):
                raise ValidationError(INCORRECT_LOGIN_DATA)

        elif app_type == APP_TYPE_CUSTOMER:

            if not user.is_customer:
                raise ValidationError(
                    _('This account is not a customer account.')
                )
            if password:
                raise ValidationError(_('Password should not be provided for customer login.'))

        elif app_type == APP_TYPE_DRIVER:

            if not user.is_driver:
                raise ValidationError(_('This account is not a driver account.'))

            if not password:
                raise ValidationError(_('Password is required for driver login.'))

            if not check_password(password, user.password):
                raise ValidationError(INCORRECT_LOGIN_DATA)

        if not user.phone_number_verified:
            send_verification_code_phone_number_message_to_user(user)
        
        else:
            extra_data = login(user)

        ret = AuthUserSerializer(
            user,
            context=self.context
        ).data

        ret.update(extra_data)
        if user.is_staff:
            ret.update(staff_status(user))

        return ret
