from httpcore import request
from rest_framework import serializers
from rest_framework.serializers import ValidationError
from user_profile.models import UserProfile
from users.models import User
from users.serializers.user.main import UpdateFullUserSerializer
from users.serializers.user.nested import SmallUserSerializer, TinyUserSerializer
from common.serializer_fields.flexible_user_field import FlexibleUserField
from common.audit.variables import audit_fields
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
            'id',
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
                user.phone_number = phone_number
                send_verification_code_phone_number_message_to_user(user)

            email = user_data.get('email')
            if email:
                user.email_verified = False
                user.email = email
                send_verification_code_email_message_to_user(user)

            id_image = user_data.get('id_image')
            if id_image and not user.is_staff:
                raise ValidationError("Only staffs can upload ID images.")
            elif id_image and user.is_staff and user.staff_type == User.STAFF_OWNER:
                user.id_image = id_image
                user.status_as_staff = User.STATUS_AS_STAFF_NEW

            paperwork_image = user_data.get('paperwork_image')
            if paperwork_image and not user.is_staff:
                raise ValidationError("Only staffs can upload paperwork images.")
            elif paperwork_image and user.is_staff and user.staff_type == User.STAFF_OWNER:
                user.paperwork_image = paperwork_image
                user.status_as_staff = User.STATUS_AS_STAFF_NEW
            
            user.save()
        return super().update(instance, validated_data)
    
    def to_representation(self, instance):
        return UserCreateGetProfileSerializer(instance, context=self.context).data


class AdminProfileSerializer(serializers.ModelSerializer):
    user = FlexibleUserField()
    
    class Meta:
        model = UserProfile
        fields = [
            'id',
            'first_name',
            'last_name',
            'gender', 
            'birth_date',
            'user',
            *audit_fields
            
        ]

    def to_internal_value(self, data):
        request = self.context.get('request')
        user_data = {}
        normal_fields = [
            'phone_number',
            'email',
            'password',
            'is_staff',
            'status_as_staff',
        ]

        for key in normal_fields:
            value = request.data.get(f'user[{key}]')
            if value is not None:
                user_data[key] = value

        id_image = request.FILES.get('user[id_image]')
        paperwork_image = request.FILES.get('user[paperwork_image]')
        if id_image:
            user_data['id_image'] = id_image

        if paperwork_image:
            user_data['paperwork_image'] = paperwork_image

        mutable_data = data.copy()
        if user_data:
            mutable_data['user'] = user_data

        return super().to_internal_value(mutable_data)

    def create(self, validated_data):
        user_payload = validated_data.pop('user')

        # manage_my_profile's POST branch calls serializer.save(user=user)
        # with the caller's own already-resolved User instance, bypassing
        # FlexibleUserField entirely — that instance lands here as-is,
        # not as the {"action": ...} dict the field normally produces.
        if isinstance(user_payload, User):
            user = user_payload
        elif user_payload["action"] == "link_existing":
            user = user_payload["user_instance"]
        else:
            user_serializer = user_payload["serializer"]
            user = user_serializer.save()

        profile = UserProfile.objects.create(user=user, **validated_data)
        return profile

    def update(self, instance, validated_data):
        user_payload = validated_data.pop('user', None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if user_payload and user_payload["action"] == "process_via_serializer":
            user_serializer = user_payload["serializer"]
            user_serializer.save()

        return instance

    def to_representation(self, instance):
        self.fields['user'] = SmallUserSerializer(read_only=True, context=self.context)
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
