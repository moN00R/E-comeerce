import uuid
from django.db import models
from django.conf import settings
from common.audit.models import HistoricalAuditModel
from address.models import Address
from payment.models import PaymentMethod
from product.models import Product
from shop.models import Shop


def generate_order_number():
    return f'ORD-{uuid.uuid4().hex[:8].upper()}'


class Order(HistoricalAuditModel):
    STATUS_PENDING = 1
    STATUS_CONFIRMED = 2
    STATUS_PICKED_UP = 3
    STATUS_ON_THE_WAY = 4
    STATUS_DELIVERED = 5
    STATUS_CANCELLED = 6

    STATUS_CHOICES = (
        (STATUS_PENDING, 'Pending'),
        (STATUS_CONFIRMED, 'Confirmed'),
        (STATUS_PICKED_UP, 'Picked Up'),
        (STATUS_ON_THE_WAY, 'On The Way'),
        (STATUS_DELIVERED, 'Delivered'),
        (STATUS_CANCELLED, 'Cancelled'),
    )

    CANCEL_BEFORE_STATUS = STATUS_PICKED_UP

    user = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.PROTECT,related_name='orders',)
    driver = models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.SET_NULL,related_name='driver_orders',null=True,blank=True,)
    address = models.ForeignKey(Address, on_delete=models.PROTECT, related_name='orders')
    payment_method = models.ForeignKey(PaymentMethod, on_delete=models.PROTECT, related_name='orders')
    order_number = models.CharField(max_length=20, unique=True, default=generate_order_number)
    status = models.PositiveIntegerField(choices=STATUS_CHOICES, default=STATUS_PENDING)
    total = models.DecimalField(max_digits=12, decimal_places=2)
    notes = models.TextField(null=True, blank=True)

    def __str__(self):
        return f'{self.order_number} — {self.user}'


class OrderItem(HistoricalAuditModel):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='order_items')
    shop = models.ForeignKey(Shop, on_delete=models.PROTECT, related_name='order_items')
    product_name = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    quantity = models.PositiveIntegerField()
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)

    def __str__(self):
        return f'{self.product_name} x{self.quantity} — {self.order.order_number}'
