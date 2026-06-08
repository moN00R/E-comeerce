from rest_framework import serializers
from user_profile.models import UserProfile
from national.serializers import CountrySerializer,CitySerializer
from address.models import Address

class AddressSerializer(serializers.ModelSerializer):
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
           user_profile = self.context['request'].user.userprofile
           address_count= user_profile.addresses.count()
           if address_count >=UserProfile.MAX_ADDRESSES_PER_USER:
            raise serializers.ValidationError(f"You can't Create more than' {UserProfile.MAX_ADDRESSES_PER_USER} addresses."
            )

            if validated_data.get('is_primary', False):
                Address.objects.filter(user_profile=user_profile, is_primary=True).update(is_primary=False) 
            return Address.objects.create(user_profile=user_profile, **validated_data)    

        def update(self, instance, validated_data):
            user_profile=self.context['request'].user.userprofile
            if self.validated_data.get('is_primary'):
                Address.objects.filter(user_profile=user_profile, is_primary=True).exclude(id=instance.id).update(is_primary=False)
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

        