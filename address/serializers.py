from google_crc32c import value
from rest_framework import serializers
from users.models import User
from address.models import Address

class AddressSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Address
        fields = [
            'user',
            'city',
            'street',
            'apartment',
            'is_primary',
        ]
        
        def validate_country(self, value):
            if not value:
             raise serializers.ValidationError("Country is required")
            return value


class AddressListSerializer(serializers.ModelSerializer):
    """Simplified serializer for list view"""
    class Meta:
        model = Address
        fields = [ 'city', 'is_primary']