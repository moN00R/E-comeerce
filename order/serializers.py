import stripe
from django.db import transaction
from decimal import Decimal
from django.db.models import Sum
from django.core.exceptions import ValidationError as DjangoValidationError

from decouple import config
from safedelete.models import HARD_DELETE
from rest_framework import serializers

from transaction.models import Transaction
from payment.models import PaymentMethod
from product.models import Product
from users.models import User
from cart.models import CartItem
from order.models import Order, OrderItem
from order.methods import verify_sham_cash_payment, convert_to_usd

def try_assign_driver(order):
    busy_driver_ids = Order.objects.filter(
        status__in=[
            Order.STATUS_CONFIRMED,
            Order.STATUS_PICKED_UP,
            Order.STATUS_ON_THE_WAY,
        ],
        driver__isnull=False,
    ).values_list('driver_id', flat=True)

    free_driver = User.objects.filter(
        is_driver=True,
        is_active=True,
        deleted__isnull=True,
    ).exclude(id__in=busy_driver_ids).first()

    if free_driver:
        order.driver = free_driver
        order.status = Order.STATUS_CONFIRMED
        order.save(update_fields=['driver', 'status'])
        return True
    return False


def decrease_product_quantities(order_items_data):
    for item in order_items_data:
        product = item['product']
        product.quantity -= item['quantity']
        product.save(update_fields=['quantity'])


def restore_product_quantities(order):
    for item in order.items.select_related('product'):
        product = item.product
        product.quantity += item.quantity
        product.save(update_fields=['quantity'])


def fulfill_or_refund_stripe_payment(order, tx):
    '''
    Stock is only reserved once a Stripe payment actually succeeds, so by the
    time we get here the money has already been captured. If stock ran out in
    the meantime (someone else bought the last unit while this payment was in
    flight), we can't silently oversell or crash on a negative quantity — the
    customer already paid, so the only correct move is to refund them
    automatically and cancel the order instead of fulfilling it.

    Returns the (possibly now-cancelled) order.
    '''
    with transaction.atomic():
        items = list(order.items.select_related('product').select_for_update())
        out_of_stock = [item for item in items if item.quantity > item.product.quantity]

        if out_of_stock:
            names = ', '.join(item.product_name for item in out_of_stock)

            stripe.api_key = config('STRIPE_SECRET_KEY')
            refund = stripe.Refund.create(payment_intent=tx.reference)

            tx.status = Transaction.STATUS_FAILED
            tx.client_secret = None
            tx.notes = f'Automatically refunded — sold out before confirmation: {names}.'
            tx.save(update_fields=['status', 'client_secret', 'notes'])

            Transaction.objects.create(
                order=order,
                amount=tx.amount,
                type=Transaction.TYPE_REFUND,
                payment_type=PaymentMethod.TYPE_STRIPE,
                status=Transaction.STATUS_SUCCESS,
                reference=refund.id,
                notes='Automatic refund — stock ran out before payment could be confirmed.',
            )

            order.status = Order.STATUS_CANCELLED
            order.save(update_fields=['status'])
            return order

        for item in items:
            product = item.product
            product.quantity -= item.quantity
            product.save(update_fields=['quantity'])

        tx.status = Transaction.STATUS_SUCCESS
        tx.client_secret = None
        tx.save(update_fields=['status', 'client_secret'])

        try_assign_driver(order)

    return order


class OrderItemGetSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = (
            'id',
            'product',
            'shop',
            'product_name',
            'price',
            'quantity',
            'subtotal',
        )


class OrderGetSerializer(serializers.ModelSerializer):
    items = OrderItemGetSerializer(many=True, read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    payment_method_name = serializers.CharField(source='payment_method.name', read_only=True)

    class Meta:
        model = Order
        fields = (
            'id',
            'order_number',
            'status',
            'status_display',
            'total',
            'notes',
            'address',
            'payment_method',
            'payment_method_name',
            'driver',
            'items',
            'created_at',
        )


class PlaceOrderSerializer(serializers.ModelSerializer):
    sham_cash_recipient_id = serializers.CharField(required=False, allow_blank=True)

    class Meta:
        model = Order
        fields = (
            'address',
            'payment_method',
            'notes',
        )

    def validate_address(self, value):
        user = self.context['request'].user
        if value.user_profile != user.user_profile:
            raise serializers.ValidationError('This address does not belong to you.')
        return value

    def validate_payment_method(self, value):
        if not value.active:
            raise serializers.ValidationError('This payment method is not available.')
        return value

    def validate(self, attrs):
        validated_data = super().validate(attrs)
        user = self.context['request'].user

        try:
            cart = user.cart
        except Exception:
            raise serializers.ValidationError({'cart': 'You do not have a cart yet.'})

        if not cart.items.exists():
            raise serializers.ValidationError({'cart': 'Your cart is empty.'})

        validated_data['_cart'] = cart
        return validated_data

    def create(self, validated_data):
        user = self.context['request'].user
        cart = validated_data.pop('_cart')
        address = validated_data['address']
        payment_method = validated_data['payment_method']
        notes = validated_data.get('notes')

        cart_items_qs = cart.items.select_related('product__shop')

        for cart_item in cart_items_qs:
            product = cart_item.product
            if product.status != Product.STATUS_ACCEPTED:
                raise serializers.ValidationError(
                    f'"{product.name}" is no longer available.'
                )
            if cart_item.quantity > product.quantity:
                raise serializers.ValidationError(
                    f'Only {product.quantity} units left for "{product.name}". '
                    f'Please update your cart.'
                )

        with transaction.atomic():
            locked_items = CartItem.objects.select_for_update().filter(
                cart=cart,
            ).select_related('product__shop')

            total = Decimal('0.00')
            order_items_data = []

            for cart_item in locked_items:
                product = Product.objects.select_for_update().get(id=cart_item.product_id)

                if product.status != Product.STATUS_ACCEPTED:
                    raise Exception(f'"{product.name}" became unavailable. Please try again.')
                if cart_item.quantity > product.quantity:
                    raise Exception(
                        f'Stock changed for "{product.name}". Please update your cart.'
                    )

                subtotal = product.price * cart_item.quantity
                total += subtotal
                order_items_data.append({
                    'product': product,
                    'shop': product.shop,
                    'product_name': product.name,
                    'price': product.price ,
                    'quantity': cart_item.quantity,
                    'subtotal': subtotal,
                })

            order = Order.objects.create(
                user=user,
                address=address,
                payment_method=payment_method,
                total=total,
                notes=notes,
            )

            OrderItem.objects.bulk_create([
                OrderItem(order=order, **item_data)
                for item_data in order_items_data
            ])

            if payment_method.type == PaymentMethod.TYPE_CASH:
                Transaction.objects.create(
                    order=order,
                    amount=total,
                    type=Transaction.TYPE_PAYMENT,
                    payment_type=PaymentMethod.TYPE_CASH,
                    status=Transaction.STATUS_PENDING,
                )
                decrease_product_quantities(order_items_data)
                try_assign_driver(order)

            elif payment_method.type == PaymentMethod.TYPE_SHAM_CASH:
                Transaction.objects.create(
                    order=order,
                    amount=total,
                    type=Transaction.TYPE_PAYMENT,
                    payment_type=PaymentMethod.TYPE_SHAM_CASH,
                    status=Transaction.STATUS_PENDING,
                )
                
            elif payment_method.type == PaymentMethod.TYPE_STRIPE:
                stripe.api_key = config('STRIPE_SECRET_KEY')

                intent = stripe.PaymentIntent.create(
                    amount=int(total * 100),
                    currency='usd',
                    metadata={'order_number': order.order_number},
                )

                Transaction.objects.create(
                    order=order,
                    amount=total,
                    type=Transaction.TYPE_PAYMENT,
                    payment_type=PaymentMethod.TYPE_STRIPE,
                    status=Transaction.STATUS_PENDING,
                    reference=intent.id,
                    client_secret=intent.client_secret,
                )

            cart.items.all().delete(force_policy=HARD_DELETE)

        return order

    def to_representation(self, instance):
        return OrderGetSerializer(instance, context=self.context).data


class ConfirmShamCashPaymentSerializer(serializers.Serializer):
    sender_address = serializers.CharField()
    transaction_id = serializers.IntegerField()

    def validate(self, attrs):
        order = self.context['order']

        if order.status != Order.STATUS_PENDING:
            raise serializers.ValidationError({'order': 'This order has already been processed.'})

        if order.payment_method.type != PaymentMethod.TYPE_SHAM_CASH:
            raise serializers.ValidationError({'order': 'This order was not placed with ShamCash.'})

        if order.transactions.filter(
            reference=str(attrs['transaction_id']),
            status=Transaction.STATUS_SUCCESS,
        ).exists():
            raise serializers.ValidationError(
                {'transaction_id': 'This ShamCash transaction has already been applied to this order.'}
            )

        try:
            matched_tx = verify_sham_cash_payment(
                sender_address=attrs['sender_address'],
                transaction_id=attrs['transaction_id'],
                created_at=order.created_at,
            )
        except DjangoValidationError as e:
            raise serializers.ValidationError(
                e.message_dict if hasattr(e, 'message_dict') else e.message
            )

        amount_usd = convert_to_usd(
            matched_tx['amount'],
            matched_tx['currency']['code'],
        )

        already_paid = order.transactions.filter(
            type=Transaction.TYPE_PAYMENT,
            payment_type=PaymentMethod.TYPE_SHAM_CASH,
            status=Transaction.STATUS_SUCCESS,
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')

        attrs['_matched_tx'] = matched_tx
        attrs['_amount_usd'] = amount_usd
        attrs['_remaining'] = order.total - already_paid
        return attrs

    def save(self):
        order = self.context['order']
        amount_usd = self.validated_data['_amount_usd']
        remaining = self.validated_data['_remaining']
        transaction_id = self.validated_data['transaction_id']
        sender_address = self.validated_data['sender_address']

        with transaction.atomic():
            Transaction.objects.create(
                order=order,
                amount=amount_usd,
                type=Transaction.TYPE_PAYMENT,
                payment_type=PaymentMethod.TYPE_SHAM_CASH,
                status=Transaction.STATUS_SUCCESS,
                reference=str(transaction_id),
                notes=f'sender_address: {sender_address}',
            )

            if amount_usd >= remaining:
                if amount_usd > remaining:
                    excess = amount_usd - remaining
                    Transaction.objects.create(
                        order=order,
                        amount=excess,
                        type=Transaction.TYPE_REFUND,
                        payment_type=PaymentMethod.TYPE_SHAM_CASH,
                        status=Transaction.STATUS_PENDING,
                        notes=f'Overpayment of {excess} USD. Manual ShamCash refund needed.',
                    )

                items = list(order.items.select_related('product').select_for_update())
                out_of_stock = [item for item in items if item.quantity > item.product.quantity]

                if out_of_stock:
                    # ShamCash money already sits in the shop's account and
                    # can't be refunded automatically the way Stripe can — flag
                    # it for an admin to refund manually, same as the
                    # overpayment case above.
                    names = ', '.join(item.product_name for item in out_of_stock)
                    Transaction.objects.create(
                        order=order,
                        amount=amount_usd,
                        type=Transaction.TYPE_REFUND,
                        payment_type=PaymentMethod.TYPE_SHAM_CASH,
                        status=Transaction.STATUS_PENDING,
                        notes=f'Sold out before confirmation: {names}. Manual ShamCash refund needed.',
                    )
                    order.status = Order.STATUS_CANCELLED
                    order.save(update_fields=['status'])
                    return order

                for item in items:
                    product = item.product
                    product.quantity -= item.quantity
                    product.save(update_fields=['quantity'])
                try_assign_driver(order)

        return order

    def to_representation(self, instance):
        already_paid = instance.transactions.filter(
            type=Transaction.TYPE_PAYMENT,
            payment_type=PaymentMethod.TYPE_SHAM_CASH,
            status=Transaction.STATUS_SUCCESS,
        ).aggregate(total=Sum('amount'))['total'] or Decimal('0.00')

        remaining = max(instance.total - already_paid, Decimal('0.00'))
        data = OrderGetSerializer(instance, context=self.context).data
        data['fully_paid'] = remaining == Decimal('0.00')
        data['remaining_amount'] = remaining
        return data

class ConfirmStripePaymentSerializer(serializers.Serializer):
    payment_intent_id = serializers.CharField()

    def validate(self, attrs):
        stripe.api_key = config('STRIPE_SECRET_KEY')
        order = self.context['order']
        payment_intent_id = attrs['payment_intent_id']

        try:
            tx = order.transactions.get(
                type=Transaction.TYPE_PAYMENT,
                payment_type=PaymentMethod.TYPE_STRIPE,
            )
        except Transaction.DoesNotExist:
            raise serializers.ValidationError({'order': 'No Stripe transaction found for this order.'})

        if tx.reference != payment_intent_id:
            raise serializers.ValidationError(
                {'payment_intent_id': 'Payment intent does not match this order.'}
            )

        if tx.status == Transaction.STATUS_SUCCESS:
            raise serializers.ValidationError({'order': 'This order has already been paid.'})

        try:
            intent = stripe.PaymentIntent.retrieve(payment_intent_id)
        except stripe.error.StripeError as e:
            raise serializers.ValidationError({'stripe': str(e)})
        if intent.status != 'succeeded':
            tx.status = Transaction.STATUS_FAILED
            tx.notes = f'Stripe status: {intent.status}'
            tx.save(update_fields=['status', 'notes'])
            raise serializers.ValidationError(
                {'payment': f'Payment not completed. Stripe status: {intent.status}'}
            )

        attrs['_tx'] = tx
        return attrs

    def save(self):
        order = self.context['order']
        tx = self.validated_data['_tx']
        return fulfill_or_refund_stripe_payment(order, tx)

    def to_representation(self, instance):
        return OrderGetSerializer(instance, context=self.context).data


class CustomerCancelOrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = ()

    def validate(self, attrs):
        order = self.instance
        if order.status >= Order.CANCEL_BEFORE_STATUS:
            raise serializers.ValidationError(
                'You cannot cancel an order that has already been picked up.'
            )
        return attrs

    def save(self):
        order = self.instance

        with transaction.atomic():
            if order.payment_method.type == PaymentMethod.TYPE_CASH:
                restore_product_quantities(order)
                Transaction.objects.create(
                    order=order,
                    amount=order.total,
                    type=Transaction.TYPE_REFUND,
                    payment_type=PaymentMethod.TYPE_CASH,
                    status=Transaction.STATUS_PENDING,
                    notes='Cash refund — driver returns cash manually.',
                )

            elif order.payment_method.type == PaymentMethod.TYPE_SHAM_CASH:
                restore_product_quantities(order)
                Transaction.objects.create(
                    order=order,
                    amount=order.total,
                    type=Transaction.TYPE_REFUND,
                    payment_type=PaymentMethod.TYPE_SHAM_CASH,
                    status=Transaction.STATUS_PENDING,
                    notes='ShamCash refund — pending implementation.',
                )

            elif order.payment_method.type == PaymentMethod.TYPE_STRIPE:
                payment_tx = order.transactions.filter(
                    type=Transaction.TYPE_PAYMENT,
                    payment_type=PaymentMethod.TYPE_STRIPE,
                ).first()

                if payment_tx and payment_tx.reference:
                    try:
                        stripe.api_key = config('STRIPE_SECRET_KEY')
                        intent = stripe.PaymentIntent.retrieve(payment_tx.reference)

                        if intent.status == 'succeeded':
                            restore_product_quantities(order)
                            refund = stripe.Refund.create(
                                payment_intent=payment_tx.reference,
                            )
                            Transaction.objects.create(
                                order=order,
                                amount=order.total,
                                type=Transaction.TYPE_REFUND,
                                payment_type=PaymentMethod.TYPE_STRIPE,
                                status=Transaction.STATUS_SUCCESS,
                                reference=refund.id,
                            )
                            payment_tx.status = Transaction.STATUS_SUCCESS
                            payment_tx.save(update_fields=['status'])

                    except stripe.error.StripeError as e:
                        Transaction.objects.create(
                            order=order,
                            amount=order.total,
                            type=Transaction.TYPE_REFUND,
                            payment_type=PaymentMethod.TYPE_STRIPE,
                            status=Transaction.STATUS_FAILED,
                            notes=str(e),
                        )

            order.status = Order.STATUS_CANCELLED
            order.save(update_fields=['status'])

        return order

    def to_representation(self, instance):
        return OrderGetSerializer(instance, context=self.context).data


class DriverUpdateStatusSerializer(serializers.ModelSerializer):
    VALID_TRANSITIONS = {
        Order.STATUS_CONFIRMED: Order.STATUS_PICKED_UP,
        Order.STATUS_PICKED_UP: Order.STATUS_ON_THE_WAY,
        Order.STATUS_ON_THE_WAY: Order.STATUS_DELIVERED,
    }

    class Meta:
        model = Order
        fields = ('status',)

    def validate_status(self, value):
        current = self.instance.status
        expected_next = self.VALID_TRANSITIONS.get(current)

        if expected_next is None:
            raise serializers.ValidationError(
                'No further status updates allowed for this order.'
            )

        if value != expected_next:
            current_label = dict(Order.STATUS_CHOICES).get(current)
            expected_label = dict(Order.STATUS_CHOICES).get(expected_next)
            raise serializers.ValidationError(
                f'Order is "{current_label}". Next allowed status is "{expected_label}".'
            )

        return value

    def to_representation(self, instance):
        return OrderGetSerializer(instance, context=self.context).data


class ConfirmCashPaymentSerializer(serializers.Serializer):
    '''Driver confirms cash-on-delivery money was actually collected.'''

    def validate(self, attrs):
        order = self.instance

        if order.payment_method.type != PaymentMethod.TYPE_CASH:
            raise serializers.ValidationError({'order': 'This order was not paid with cash.'})

        if order.status != Order.STATUS_DELIVERED:
            raise serializers.ValidationError(
                {'order': 'Mark the order as delivered before confirming the cash was collected.'}
            )

        payment_tx = order.transactions.filter(
            type=Transaction.TYPE_PAYMENT,
            payment_type=PaymentMethod.TYPE_CASH,
        ).first()

        if not payment_tx:
            raise serializers.ValidationError({'order': 'No cash payment record found for this order.'})

        if payment_tx.status == Transaction.STATUS_SUCCESS:
            raise serializers.ValidationError({'order': 'Cash collection has already been confirmed for this order.'})

        attrs['_tx'] = payment_tx
        return attrs

    def save(self):
        tx = self.validated_data['_tx']
        tx.status = Transaction.STATUS_SUCCESS
        tx.save(update_fields=['status'])
        return self.instance

    def to_representation(self, instance):
        return OrderGetSerializer(instance, context=self.context).data


class AdminOrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = (
            'status',
            'driver',
            'notes',
            'address',
            'payment_method',
        )

    def update(self, instance, validated_data):
        new_status = validated_data.get('status')
        is_cancelling = (
            new_status == Order.STATUS_CANCELLED
            and instance.status != Order.STATUS_CANCELLED
        )

        with transaction.atomic():
            if is_cancelling:
                if instance.payment_method.type == PaymentMethod.TYPE_CASH:
                    restore_product_quantities(instance)
                    Transaction.objects.create(
                        order=instance,
                        amount=instance.total,
                        type=Transaction.TYPE_REFUND,
                        payment_type=PaymentMethod.TYPE_CASH,
                        status=Transaction.STATUS_PENDING,
                        notes='Cash refund — driver returns cash manually.',
                    )

                elif instance.payment_method.type == PaymentMethod.TYPE_SHAM_CASH:
                    restore_product_quantities(instance)
                    Transaction.objects.create(
                        order=instance,
                        amount=instance.total,
                        type=Transaction.TYPE_REFUND,
                        payment_type=PaymentMethod.TYPE_SHAM_CASH,
                        status=Transaction.STATUS_PENDING,
                        notes='ShamCash refund — pending implementation.',
                    )

                elif instance.payment_method.type == PaymentMethod.TYPE_STRIPE:
                    payment_tx = instance.transactions.filter(
                        type=Transaction.TYPE_PAYMENT,
                        payment_type=PaymentMethod.TYPE_STRIPE,
                    ).first()

                    if payment_tx and payment_tx.reference:
                        try:
                            stripe.api_key = config('STRIPE_SECRET_KEY')
                            intent = stripe.PaymentIntent.retrieve(payment_tx.reference)

                            if intent.status == 'succeeded':
                                restore_product_quantities(instance)
                                refund = stripe.Refund.create(
                                    payment_intent=payment_tx.reference,
                                )
                                Transaction.objects.create(
                                    order=instance,
                                    amount=instance.total,
                                    type=Transaction.TYPE_REFUND,
                                    payment_type=PaymentMethod.TYPE_STRIPE,
                                    status=Transaction.STATUS_SUCCESS,
                                    reference=refund.id,
                                )
                                payment_tx.status = Transaction.STATUS_SUCCESS
                                payment_tx.save(update_fields=['status'])

                        except stripe.error.StripeError as e:
                            Transaction.objects.create(
                                order=instance,
                                amount=instance.total,
                                type=Transaction.TYPE_REFUND,
                                payment_type=PaymentMethod.TYPE_STRIPE,
                                status=Transaction.STATUS_FAILED,
                                notes=str(e),
                            )

            return super().update(instance, validated_data)

    def to_representation(self, instance):
        return OrderGetSerializer(instance, context=self.context).data
