from rest_framework import serializers
from nation.serializers import CitySerializer, CountrySerializer
from user_profile.models import UserProfile
from address.models import Address


class AddressGetSerializer(serializers.ModelSerializer):
    country = CountrySerializer(read_only=True)
    city = CitySerializer(read_only=True)
    
    class Meta:
        model = Address
        fields = [
            'id',

            'country',
            'city',

            'street',
            'apartment',
            'name',

            'is_primary',
        ]


class AddressCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = [
            'country',
            'city',

            'street',
            'apartment',
            'name',

            'is_primary',
        ]

    def create(self, validated_data):
        user_profile = getattr(self.context['request'].user, 'user_profile', None)
        if not user_profile:
            raise serializers.ValidationError('Please create your profile before adding an address.')

        address_count = user_profile.addresses.count()
        
        if address_count >= UserProfile.MAX_ADDRESSES_PER_USER:
            raise serializers.ValidationError(
                f"Cannot create more than {UserProfile.MAX_ADDRESSES_PER_USER} addresses per user."
            )
      
        if validated_data.get('is_primary'):
            Address.objects.filter(user_profile=user_profile, is_primary=True).update(is_primary=False)
        return Address.objects.create(user_profile=user_profile, **validated_data)

    def update(self, instance, validated_data):
        user_profile = getattr(self.context['request'].user, 'user_profile', None)
        if validated_data.get('is_primary'):
            Address.objects.filter(user_profile=user_profile, is_primary=True).update(is_primary=False)
        return super().update(instance, validated_data)
    
    def to_representation(self, instance):
        return AddressGetSerializer(instance).data
    

class SmallAddressGetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = [
            'country',
            'city',

            'street',
            'apartment',
            'name',

            'is_primary',
        ]
