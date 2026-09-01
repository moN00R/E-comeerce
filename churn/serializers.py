from rest_framework import serializers
from common.audit.variables import audit_fields, audit_read_only_kwargs
from churn.models import ChurnPrediction


class ChurnCustomerSerializer(serializers.Serializer):
    id = serializers.UUIDField(source='user.id', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    phone_number = serializers.SerializerMethodField()
    first_name = serializers.SerializerMethodField()
    last_name = serializers.SerializerMethodField()

    def get_phone_number(self, instance):
        return str(instance.user.phone_number) if instance.user.phone_number else None

    def get_first_name(self, instance):
        profile = getattr(instance.user, 'user_profile', None)
        return profile.first_name if profile else None

    def get_last_name(self, instance):
        profile = getattr(instance.user, 'user_profile', None)
        return profile.last_name if profile else None


class ChurnPredictionSerializer(serializers.ModelSerializer):
    customer = ChurnCustomerSerializer(source='*', read_only=True)
    risk_band_display = serializers.CharField(source='get_risk_band_display', read_only=True)
    suggested_action_display = serializers.CharField(source='get_suggested_action_display', read_only=True)
    admin_action_status_display = serializers.CharField(source='get_admin_action_status_display', read_only=True)

    class Meta:
        model = ChurnPrediction
        fields = (
            'id',
            'customer',
            'risk_score',
            'risk_band',
            'risk_band_display',
            'suggested_action',
            'suggested_action_display',
            'scored_with',
            'features_snapshot',
            'computed_at',

            'admin_action_status',
            'admin_action_status_display',
            'action_taken_by',
            'action_taken_at',
            'action_note',
            'gift_code',
            'last_alerted_at',

            *audit_fields,
        )
        extra_kwargs = {
            **audit_read_only_kwargs,
            'risk_score': {'read_only': True},
            'risk_band': {'read_only': True},
            'suggested_action': {'read_only': True},
            'scored_with': {'read_only': True},
            'features_snapshot': {'read_only': True},
            'computed_at': {'read_only': True},
            'admin_action_status': {'read_only': True},
            'action_taken_by': {'read_only': True},
            'action_taken_at': {'read_only': True},
            'action_note': {'read_only': True},
            'gift_code': {'read_only': True},
            'last_alerted_at': {'read_only': True},
        }


class ChurnActionSerializer(serializers.Serializer):
    note = serializers.CharField(required=False, allow_blank=True, allow_null=True)


class ChurnScanResultSerializer(serializers.Serializer):
    scored = serializers.IntegerField(read_only=True)
    alerted = serializers.IntegerField(read_only=True)
