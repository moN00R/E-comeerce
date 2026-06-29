from django.contrib import admin
from cart.models import Cart, CartItem


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = ('product', 'quantity')
    can_delete = False


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'items_count', 'created_at')
    search_fields = ('user__email', 'user__phone_number')
    readonly_fields = ('user', 'created_at', 'updated_at')
    inlines = (CartItemInline,)

    def items_count(self, obj):
        return obj.items.count()
    items_count.short_description = 'Items'


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('cart', 'product', 'quantity', 'created_at')
    search_fields = ('cart__user__email', 'product__name')
    readonly_fields = ('created_at', 'updated_at')