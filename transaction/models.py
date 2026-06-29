from django.db import models
from common.audit.models import HistoricalAuditModel
from order.models import Order


class Transaction(HistoricalAuditModel):
    TYPE_PAYMENT = 1
    TYPE_REFUND = 2

    TYPE_CHOICES = (
        (TYPE_PAYMENT, 'Payment'),
        (TYPE_REFUND, 'Refund'),
    )

    STATUS_PENDING = 1
    STATUS_SUCCESS = 2
    STATUS_FAILED = 3

    STATUS_CHOICES = (
        (STATUS_PENDING, 'Pending'),
        (STATUS_SUCCESS, 'Success'),
        (STATUS_FAILED, 'Failed'),
    )

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='transactions')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    type = models.IntegerField(choices=TYPE_CHOICES)
    payment_type = models.IntegerField()
    status = models.IntegerField(choices=STATUS_CHOICES, default=STATUS_PENDING)
    reference = models.CharField(max_length=255, null=True, blank=True)
    client_secret = models.CharField(max_length=500, null=True, blank=True)
    notes = models.TextField(null=True, blank=True)

    def __str__(self):
        return f'{self.get_type_display()} — {self.order.order_number} — {self.get_status_display()}'
