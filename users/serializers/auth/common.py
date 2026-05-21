from django.utils.translation import gettext_lazy as _
from django.contrib.auth.hashers import make_password
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.hashers import check_password, make_password
from rest_framework import serializers
from rest_framework.exceptions import ValidationError, AuthenticationFailed
from rest_framework_simplejwt.tokens import RefreshToken
from users.models import User
from users.validators import validate_user, validate_user_code
from users.methods import get_tokens, provider_status
from users.serializers.auth.base import AuthUserSerializer
from users.verification.email import send_verification_code_email_message_to_user
from users.verification.phone_number import send_verification_code_phone_number_message_to_user
from users.verification.documents import virifiy_documents_by_ai

class SignUpSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'email', 
            'phone_number',            
            'password', # check implement the way if the provider want to login with password
            
            'is_customer',
            'is_provider',
            
            'language_code',
        )

    def validate(self, attrs):
        validated_data = super().validate(attrs)

        if validated_data['is_provider'] == True and not validated_data['password']:
            raise ValidationError(_('Password is required for provider.'))
        
        if validated_data['password']:
            validate_password(validated_data['password'])
            validated_data['password'] = make_password(validated_data['password'])

        user:User = User.objects.create_user(**validated_data)
        if user.is_provider:
            user.status_as_provider = User.STATUS_AS_PROVIDER_NEW
            user.save()
        if user.phone_number:
            send_verification_code_phone_number_message_to_user(user)
        return AuthUserSerializer(user, context=self.context).data


class ProviderUploadDocumentsSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = (
            'id_image',
            'paperwork_image',            
            
            'language_code',
        )

    def validate(self, attrs):

        if not attrs.get('id_image') or not attrs.get('paperwork_image'):
            raise ValidationError(_(' Id image and paperwork image is required.'))

        user = self.context['request'].user
        user.id_image = attrs.get('id_image')
        user.paperwork_image = attrs.get('paperwork_image')
        user.save()

        virifiy_documents_by_ai() 
        return super().validate(attrs)

    def to_representation(self, instance):
        ret = AuthUserSerializer(instance, context=self.context).data
        extra_data = provider_status(instance)
        ret.update(extra_data)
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
