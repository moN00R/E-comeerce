from django.utils.translation import gettext_lazy as _
from django.contrib.auth.hashers import make_password
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.hashers import check_password, make_password
from rest_framework import serializers
from rest_framework.exceptions import ValidationError, AuthenticationFailed
from rest_framework_simplejwt.tokens import RefreshToken
from common.rest_framework.headers import get_app_type, APP_TYPE_STAFF, APP_TYPE_CUSTOMER
from users.models import User
from users.validators import validate_user, validate_user_code
from users.methods import get_tokens, staff_status, login
from users.serializers.auth.base import AuthUserSerializer
from users.verification.phone_number import send_verification_code_phone_number_message_to_user
from users.verification.documents import virifiy_documents_by_ai # need to implement 


class SignUpSerializer(serializers.ModelSerializer):
    class Meta:
        model = User

        fields = (
            'email',
            'phone_number',
            'password',
        )

        extra_kwargs = {
            'password': {
                'required': False,
                'write_only': True,
            },

            'phone_number': {
                'validators': [],
            },

            'email': {
                'validators': [],
            }
        }

    def validate(self, attrs):

        validated_data = super().validate(attrs)

        request = self.context['request']
        
        app_type = get_app_type(request)

        phone_number = validated_data.get('phone_number')
        email = validated_data.get('email')
        password = validated_data.get('password')

        user = User.objects.filter(phone_number=phone_number).first()
        # NEW USER
        if not user:

            # STAFF SIGNUP
            if app_type == APP_TYPE_STAFF:
                if not password:
                    raise ValidationError(_('Password is required for staff.'))

                validate_password(password)

                user = User.objects.create_user(
                    email=email,
                    phone_number=phone_number,
                    password=password,
                    is_staff=True,
                    status_as_staff=User.STATUS_AS_STAFF_NEW,
                    staff_type=User.STAFF_OWNER,
                )

            # CUSTOMER SIGNUP
            elif app_type == APP_TYPE_CUSTOMER:

                if password:
                    raise ValidationError(_('Password is not allowed for customer.'))

                user = User.objects.create_user(email=email,phone_number=phone_number,)

            send_verification_code_phone_number_message_to_user(user)

            return AuthUserSerializer(user,context=self.context).data

        # EXISTING USER

        # send verification again if needed
        if not user.phone_number_verified:
            send_verification_code_phone_number_message_to_user(user)

        # CUSTOMER -> STAFF
        if (app_type == APP_TYPE_STAFF and not user.is_staff):
            if not password:
                raise ValidationError(_('Password is required for staff.'))

            validate_password(password)

            user.set_password(password)
            user.is_staff = True
            user.status_as_staff = (User.STATUS_AS_STAFF_NEW)
            user.staff_type = User.STAFF_OWNER
            user.save()

            ret = AuthUserSerializer(user,context=self.context).data

            ret.update(staff_status(user))

            return ret

        # STAFF ENTERING CUSTOMER APP

        if (app_type == APP_TYPE_CUSTOMER and user.is_staff):

            ret = AuthUserSerializer(user,context=self.context).data

            if user.phone_number_verified:
                ret.update(login(user))

            if user.is_staff:
                ret.update(staff_status(user))

            return ret

        # STAFF ALREADY EXISTS

        if (app_type == APP_TYPE_STAFF and user.is_staff):
            raise ValidationError(_('Staff account already exists.'))

        raise ValidationError(_('User already exists.'))


class StaffUploadDocumentsSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = (
            'id_image',
            'paperwork_image',
        )

    def validate(self, attrs):

        user = self.instance
        id_image = attrs.get('id_image')
        paperwork_image = attrs.get('paperwork_image')

        if not user.is_staff:
            raise ValidationError(_('This account is not a staff account.'))

        if not id_image or not paperwork_image:
            raise ValidationError(_('Id image and paperwork image are required.'))

        return attrs

    def update(self, instance, validated_data):

        instance.id_image = validated_data.get('id_image')
        instance.paperwork_image = validated_data.get('paperwork_image')
        instance.status_as_staff = User.STATUS_AS_STAFF_NEW

        instance.save()

        virifiy_documents_by_ai() # should be implemented

        instance.refresh_from_db()

        return instance

    def to_representation(self, user):
        ret = AuthUserSerializer(user,context=self.context).data
        ret.update(staff_status(user))
        return ret


class RefreshSerializer(serializers.Serializer):
    refresh = serializers.CharField()

    def validate(self, attrs):
        validated_data = super().validate(attrs)
        refresh = validated_data.pop('refresh')
        refresh_obj = RefreshToken(refresh)
        refresh_obj.check_exp()

        try:
            user = User.objects.get(id=refresh_obj.payload.get('user_id'))
        except:
            raise AuthenticationFailed('Token  user_id is not found.')
        
        validate_user(user)
        
        ret = AuthUserSerializer(user, context=self.context).data
        ret.update(get_tokens(user))
        return ret


class LogoutSerializer(serializers.ModelSerializer):
    '''
    A JWT can't be revoked server-side here (no token blacklist app
    configured), so this doesn't kill an access token that's already in the
    client's hands — it just forces the *next* login to go through the OTP
    flow again, by marking the phone number unverified. Whoever calls
    /verify-phone-number/ next gets a fresh login.
    '''
    class Meta:
        model = User
        fields = ()

    def update(self, user, validated_data):
        user.phone_number_verified = False
        user.save(update_fields=['phone_number_verified'])
        return user

    def to_representation(self, user):
        return {'detail': 'Logged out.'}


class ChangePasswordSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'old_password',
            'password',
        )
    
    old_password = serializers.CharField(write_only=True)
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        validated_data =  super().validate(attrs)
        user:User = self.context['request'].user
        if not check_password(validated_data.pop('old_password'), user.password):
            raise ValidationError(_('Invalid password.'))
        validate_password(validated_data['password'])
        validated_data['password'] = make_password(validated_data['password'])
        return validated_data
    
    def to_representation(self, user):
        return AuthUserSerializer(user, context=self.context).data


class ReSetPasswordSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'reset_password_code',
            'password',
        )

    reset_password_code = serializers.CharField()
    password = serializers.CharField()

    def validate(self, attrs):
        validated_data =  super().validate(attrs)
        user:User = self.context['request'].user
        validate_user_code(user, 'reset_password_code', validated_data.pop('reset_password_code')) 
        validate_password(validated_data['password'])
        validated_data['password'] = make_password(validated_data['password'])
        validated_data['reset_password_code_is_valid'] = False
        return validated_data
    
    def to_representation(self, user):
        return AuthUserSerializer(user, context=self.context).data
