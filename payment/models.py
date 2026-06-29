from django.db import models
from django.core.exceptions import ValidationError
from common.audit.models import AuditModel
from common.model_fields.svg import SVGField


class PaymentMethod(AuditModel):

    TYPE_CASH = 1
    TYPE_BANK = 2
    TYPE_SHAM_CASH = 3
    TYPE_STRIPE = 4 

    TYPE_CHOICES = (
        (TYPE_CASH, 'Cash'),
        (TYPE_BANK, 'Bank'),
        (TYPE_SHAM_CASH, 'Sham Cash'),
        (TYPE_STRIPE, 'Stripe'),
    )

    name = models.CharField(max_length=50)
    description = models.TextField(blank=True, null=True)
    bank_details = models.TextField(blank=True, null=True)
    type = models.IntegerField(choices=TYPE_CHOICES)
    icon = SVGField(upload_to='payment_methods/icons')
    active = models.BooleanField(default=True)

    def clean(self):
        if self.deleted:
            return
        
        if self.type == self.TYPE_BANK and not self.bank_details:
            raise ValidationError("bank_details is required when the payment type is Bank.")

    def save(self, *args, **kwargs):
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f'{self.name} - {self.type}'
