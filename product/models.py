from django.db import models
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from common.audit.models import AuditModel, HistoricalAuditModel
from common.model_fields.currency import CurrencyField
from common.model_fields.document import DocumentField
from shop.models import Shop
from category.models import Category
from attribute.models import Attribute


User = get_user_model()


class Product(AuditModel):

    STATUS_DRAFT = 1
    STATUS_PENDING = 2
    STATUS_REJECTED = 3
    STATUS_ACCEPTED = 4
    STATUS_OUT_OF_STOCK = 5

    STATUS_CHOICES = (
        (STATUS_DRAFT, 'Draft'),
        (STATUS_PENDING, 'Pending'),
        (STATUS_REJECTED, 'Rejected'),
        (STATUS_ACCEPTED, 'Accepted'),
        (STATUS_OUT_OF_STOCK, 'Out Of Stock'),
    )

    shop = models.ForeignKey(Shop, on_delete=models.PROTECT, related_name='products')
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products')

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True, null=True)

    cover_image = DocumentField(upload_to='advs/cover_images', blank=True, null=True)

    status = models.PositiveIntegerField(choices=STATUS_CHOICES, default=STATUS_DRAFT)
    rejection_message = models.TextField(null=True, blank=True)

    price = models.DecimalField(max_digits=10, decimal_places=2)
    currency = CurrencyField()

    quantity = models.PositiveIntegerField(default=0)
    
    submitted_at = models.DateTimeField(null=True, blank=True)
    rejected_at = models.DateTimeField(null=True, blank=True)
    accepted_at = models.DateTimeField(null=True, blank=True)
    
    favorite_users = models.ManyToManyField(User, through='FavoriteProduct', related_name='favorite_products')
    
    def clean(self):
        if not self.category.related_to_product:
            raise ValidationError('This category can not be assigned to product')
        return super().clean()
    
    def save(self, keep_deleted=False, **kwargs):
        self.full_clean()
        return super().save(keep_deleted, **kwargs)
    
    def __str__(self):
        return self.name


class ProductImage(HistoricalAuditModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = DocumentField(upload_to='products/images')


class ProductValue(HistoricalAuditModel):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='values')
    attribute = models.ForeignKey(Attribute, on_delete=models.CASCADE, related_name='values')
    value = models.TextField(null=True, blank=True)
    min = models.TextField(null=True, blank=True)
    max = models.TextField(null=True, blank=True)


class FavoriteProduct(HistoricalAuditModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('user', 'product')
