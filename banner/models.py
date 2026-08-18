from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone
from common.audit.models import HistoricalAuditModel
from common.model_fields.document import DocumentField
from category.models import Category
from product.models import Product


class Banner(HistoricalAuditModel):
    product_id = models.ForeignKey(Product, on_delete=models.CASCADE, null=True, blank=True, related_name='banners')
    category_id=models.ForeignKey(Category, on_delete=models.CASCADE, null=True, blank=True, related_name='banners')

    title = models.CharField(max_length=100)
    image = DocumentField(max_length=500, upload_to='banners/')

    is_active=models.BooleanField(default=True)
    expired_at=models.DateTimeField(null=True, blank=True)


    def clean(self):
        if self.expired_at and self.expired_at < timezone.now():
            raise ValidationError("Expired date cannot be in the past.")

        if self.is_active and (self.expired_at and self.expired_at < timezone.now()):
            raise ValidationError("Expired date cannot be in the past.")

        if self.product_id_id and self.category_id_id:
            raise ValidationError("A banner cannot be associated with both a product and a category.")
        return super().clean()

    def save(self, keep_deleted=False, **kwargs):
        self.full_clean()
        return super().save(keep_deleted, **kwargs)
    
    def __str__(self):
        return self.title
