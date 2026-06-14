from django.db import models
from common.audit.models import AuditModel
from common.model_fields.decimal import CustomDecimalField


class Currency(AuditModel):
    name = models.CharField(max_length=50)
    symbol = models.CharField(max_length=10)
    exchange_rate = CustomDecimalField()
    is_primary = models.BooleanField()

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['is_primary'],
                condition=models.Q(is_primary=True, deleted__isnull=True),
                name='single_is_primary_currency',
            ),
        ]

    def __str__(self) -> str:
        return f'{self.name} - {self.symbol}'
