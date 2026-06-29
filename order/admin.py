from django.contrib import admin
from order.models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('product', 'shop', 'product_name', 'price', 'quantity', 'subtotal')
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_number', 'user', 'status', 'total', 'payment_method', 'driver', 'created_at')
    list_filter = ('status', 'payment_method__type')
    search_fields = ('order_number', 'user__email', 'user__phone_number')
    readonly_fields = ('order_number', 'total', 'created_at', 'updated_at')
    raw_id_fields = ('user', 'driver', 'address', 'payment_method')
    inlines = (OrderItemInline,)


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order', 'product_name', 'shop', 'price', 'quantity', 'subtotal')
    search_fields = ('order__order_number', 'product_name')
    readonly_fields = ('order', 'product', 'shop', 'product_name', 'price', 'quantity', 'subtotal')