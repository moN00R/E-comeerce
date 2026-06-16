from rest_framework import serializers
from common.audit.variables import audit_fields
from translation.methods import translate, translation_field_required_kwargs
from payment.models import PaymentMethod


class PaymentMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentMethod
        fields = (
            'id',
            'name',
            'description',
            'bank_details',
            'type',
            'icon',
        )


class GetAdminPaymentMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentMethod
        fields = (
            'id',
            *translate('name'),
            *translate('description'),
            *translate('bank_details'),
            'type',
            'icon',
            'active',
            'subscriptions_count',
            *audit_fields,
        )

    subscriptions_count = serializers.SerializerMethodField()

    def get_subscriptions_count(self, instance):
        return len(instance.subscriptions.all())


class AdminPaymentMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentMethod
        fields = (
            'id',
            *translate('name'),
            *translate('description'),
            *translate('bank_details'),
            'type',
            'icon',
            'active',
        )
        extra_kwargs = {
            **translation_field_required_kwargs('name'),
        }

    def to_representation(self, instance):
        return GetAdminPaymentMethodSerializer(instance, context=self.context).data
