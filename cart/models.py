from django.db import models
from django.conf import settings
from common.audit.models import HistoricalAuditModel
from product.models import Product


class Cart(HistoricalAuditModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name='cart')

    def __str__(self):
        return f'Cart({self.user})'


class CartItem(HistoricalAuditModel):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='cart_items')
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ('cart', 'product')

    def __str__(self):
        return f'{self.product.name} x{self.quantity}'
