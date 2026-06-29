from django.contrib import admin
from transaction.models import Transaction


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('order', 'type', 'payment_type', 'amount', 'status', 'reference', 'created_at')
    list_filter = ('type', 'status', 'payment_type')
    search_fields = ('order__order_number', 'reference')
    readonly_fields = ('order', 'amount', 'type', 'payment_type', 'reference', 'client_secret', 'created_at', 'updated_at')