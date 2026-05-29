from rest_framework import serializers
from user_profile.models import UserProfile
from users.models import User
from users.serializers.user.nested import SmallUserSerializer, TinyUserSerializer
from users.verification.phone_number import (
    send_verification_code_phone_number_message_to_user,
)
from users.verification.email import (
    send_verification_code_email_message_to_user
)


class UserCreateGetProfileSerializer(serializers.ModelSerializer):
    user = SmallUserSerializer(read_only=True)
    addresses = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = UserProfile
        fields = [
            'id',
            'first_name',
            'last_name',
            'gender', 
            'birth_date',
            'user',
            'addresses',
        ]
    
    def get_addresses(self, obj):
        from address.serializers import SmallAddressGetSerializer
        addresses = obj.addresses.all()
        return SmallAddressGetSerializer(addresses, many=True).data
    
    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user         
        return super().create(validated_data)


class UserUpdateProfileSerializer(serializers.ModelSerializer):
    user = TinyUserSerializer()
    
    class Meta:
        model = UserProfile
        fields = [
            "first_name",
            "last_name",
            "gender",
            "birth_date",
            "user"

        ]

    def update(self, instance, validated_data):
        user_data = validated_data.pop('user', {})

        if user_data:
            user = instance.user

            phone_number = user_data.get('phone_number') 
            if phone_number:
                user.phone_number_verified = False
                user.phone_number = user_data.phone_number
                send_verification_code_phone_number_message_to_user(user)

            email = user_data.get('email')
            if email:
                user.email_verified = False
                user.email = user_data.email
                send_verification_code_email_message_to_user(user)
            
            id_image = user_data.get('id_image')
            if id_image and not user.is_provider:
                raise serializers.ValidationError("Only providers can upload ID images.")
            elif id_image and user.is_provider:
                user.id_image = user_data.id_image
                user.status_as_provider = User.STATUS_AS_PROVIDER_NEW
            
            paperwork_image = user_data.get('paperwork')
            if paperwork_image and not user.is_provider:
                raise serializers.ValidationError("Only providers can upload paperwork images.")
            elif paperwork_image and user.is_provider:
                user.paperwork_image = user_data.paperwork_image
                user.status_as_provider = User.STATUS_AS_PROVIDER_NEW    
            
            user.save()
        return super().update(instance, validated_data)
    
    def to_representation(self, instance):
        return UserCreateGetProfileSerializer(instance, context=self.context).data


class AdminProfileSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = UserProfile
        fields = [
            'id',
            'first_name',
            'last_name',
            'gender', 
            'birth_date',
            'user',
        ]
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get('request')
        
        if request:
            if request.method == 'GET':
                self.fields['user'] = SmallUserSerializer(read_only=True)    
            elif 'me' in request.path:
                self.fields.pop('user', None)
    
    def validate(self, attrs):
        user_data = attrs.get('user')
        
        if user_data:
            if user_data.status_as_provider == User.STATUS_AS_PROVIDER_REJECTED and not user_data.rejection_message:
                raise serializers.ValidationError("Rejection message is required when rejecting a provider.")
            
            if user_data.status_as_provider == User.STATUS_AS_PROVIDER_ACCEPTED:
                user_data.rejection_message = None  

            if user_data.rejection_message and (user_data.rejection_message.strip() == "" or len(user_data.rejection_message.strip()) < 10):
                raise serializers.ValidationError("Rejection message must be at least 10 characters long and cannot be empty.")

        return attrs
    
    def to_representation(self, instance):
        request = self.context.get('request')
        if request and request.method == 'POST':
            self.fields['user'] = SmallUserSerializer(read_only=True)
        return super().to_representation(instance)


class SmallUserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = [
            'id',
            'first_name',
            'last_name',
            'gender', 
            'birth_date',
            'user',
        ]
