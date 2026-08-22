from django.utils import timezone
from rest_framework import serializers
from safedelete.models import HARD_DELETE
from cart.models import Cart, CartItem
from product.models import Product


class CartItemProductSerializer(serializers.ModelSerializer):
    shop_name = serializers.CharField(source='shop.name', read_only=True)

    class Meta:
        model = Product
        fields = (
            'id',
            'name',
            'price',
            'quantity',
            'cover_image',
            'shop',
            'shop_name',
        )


class CartItemGetSerializer(serializers.ModelSerializer):
    product = CartItemProductSerializer(read_only=True)
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = (
            'id',
            'product',
            'quantity',
            'subtotal',
        )

    def get_subtotal(self, obj):
        return obj.product.price * obj.quantity


class CartGetSerializer(serializers.ModelSerializer):
    items = CartItemGetSerializer(many=True, read_only=True)
    total = serializers.SerializerMethodField()
    items_count = serializers.SerializerMethodField()

    class Meta:
        model = Cart
        fields = (
            'id',
            'items_count',
            'items',
            'total',
        )

    def get_total(self, obj):
        return sum(item.product.price * item.quantity for item in obj.items.all())

    def get_items_count(self, obj):
        return obj.items.count()
    
    def delete(self):
        self.instance.items.all().delete(force_policy=HARD_DELETE)

class CartItemSerializer(serializers.ModelSerializer):
    product = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(),
        required=False,
    )

    class Meta:
        model = CartItem
        fields = (
            'product',
            'quantity',
        )

    def validate(self, attrs):
        validated_data = super().validate(attrs)

        product = validated_data.get('product') or self.instance.product
        quantity = validated_data.get('quantity')

        if product.status != Product.STATUS_ACCEPTED:
            raise serializers.ValidationError(
                {'product': 'This product is not available.'}
            )
        
        if quantity is not None:
            if quantity < 1:
                raise serializers.ValidationError(
                    {'quantity': 'Quantity must be at least 1.'}
                )

            if quantity > product.quantity:
                raise serializers.ValidationError(
                    {'quantity': f'Only {product.quantity} units available for "{product.name}".'}
                )

        return validated_data

    def create(self, validated_data):
        user = self.context['request'].user
        product = validated_data['product']
        quantity = validated_data['quantity']

        cart, _ = Cart.objects.get_or_create(user=user)

        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': quantity},
        )

        if not created:
            new_quantity = cart_item.quantity + quantity
            if new_quantity > product.quantity:
                raise serializers.ValidationError({'quantity': (f'Cannot add {quantity} more units. 'f'You already have {cart_item.quantity} in your cart 'f'and only {product.quantity} units are available.')})
            cart_item.quantity = new_quantity
            cart_item.save()

        # Fresh activity — restart the abandoned-cart reminder clock.
        cart.last_activity_at = timezone.now()
        cart.reminder_count = 0
        cart.last_reminder_sent_at = None
        cart.save(update_fields=['last_activity_at', 'reminder_count', 'last_reminder_sent_at'])

        return cart_item

    def delete(self):
        self.instance.delete(force_policy=HARD_DELETE)

    def to_representation(self, instance):
        return CartItemGetSerializer(instance).data