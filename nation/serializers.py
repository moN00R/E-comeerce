from rest_framework import serializers
from common.audit.variables import audit_fields
from translation.methods import translate, translation_field_required_kwargs
from nation.models import Country, City


class CountrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = (
            'id',
            'name',
            'short_code',
            *audit_fields,
        )


class AdminCountrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Country
        fields = (
            'id',
            *translate('name'),
            'short_code',
            *audit_fields,
        )
        extra_kwargs = {
            **translation_field_required_kwargs('name'),
        }


class CitySerializer(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = (
            'id',
            'name',
            'country',
            *audit_fields,
        )

    country = CountrySerializer()


class GetAdminCitySerializer(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = (
            'id',
            *translate('name'),
            'country',
            *audit_fields,
        )

    country = CountrySerializer()


class AdminCitySerializer(serializers.ModelSerializer):
    class Meta:
        model = City
        fields = (
            'id',
            *translate('name'),
            'country',
            *audit_fields,
        )
        extra_kwargs = {
            **translation_field_required_kwargs('name'),
        }

    def to_representation(self, instance):
        return GetAdminCitySerializer(instance, context=self.context).data
