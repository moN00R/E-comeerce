from django.db import models
from common.audit.models import HistoricalAuditModel
# Create your models here.
class Product(HistoricalAuditModel):
    category = models.ForeignKey('category.Category', on_delete=models.PROTECT, related_name='products')
    attribute = models.ForeignKey('attribute.Attribute', on_delete=models.PROTECT, related_name='products')

    name = models.CharField(max_length=255)
    description = models.TextField()
    image = models.ImageField(upload_to='products/images')

    price = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.PositiveIntegerField()
    


    def __str__(self):
        return self.name