from decimal import Decimal
from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth import get_user_model
from common.audit.models import HistoricalAuditModel
from product.models import Product


User = get_user_model()


class Feedback(HistoricalAuditModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')

    rating = models.DecimalField(
        max_digits=2,
        decimal_places=1,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('1')), MaxValueValidator(Decimal('5'))],
    )
    body = models.TextField(null=True, blank=True)

    class Meta:
        unique_together = ('user', 'product')

    def clean(self):
        super().clean()

        if self.rating is None and not self.body:
            raise ValidationError('Provide a rating, a review, or both.')

        if self.rating is not None and (self.rating * 2) % 1 != 0:
            raise ValidationError({'rating': 'Rating must be in half-point steps (1, 1.5, 2, ... 5).'})

    def save(self, keep_deleted=False, **kwargs):
        self.full_clean()
        return super().save(keep_deleted, **kwargs)

    def __str__(self):
        return f'{self.user} — {self.product} ({self.rating})'
