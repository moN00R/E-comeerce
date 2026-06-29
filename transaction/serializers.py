from rest_framework import serializers
from transaction.models import Transaction


class TransactionGetSerializer(serializers.ModelSerializer):
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Transaction
        fields = (
            'id',
            'order',
            'amount',
            'type',
            'type_display',
            'payment_type',
            'status',
            'status_display',
            'reference',
            'client_secret',
            'notes',
            'created_at',
        )
