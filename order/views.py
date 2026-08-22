from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from common.rest_framework.permissions import IsCustomer, IsDriver, IsStaff, IsAdmin
from shop.methods import get_staff_shops
from payment.models import PaymentMethod
from order.models import Order, OrderItem
from order.filters import OrderFilter
from order.serializers import (
    OrderGetSerializer,
    PlaceOrderSerializer,
    ConfirmShamCashPaymentSerializer,
    ConfirmStripePaymentSerializer,
    CustomerCancelOrderSerializer,
    DriverUpdateStatusSerializer,
    ConfirmCashPaymentSerializer,
    ShopOrderItemSerializer,
    AdminOrderSerializer,
)


class CustomerOrderView(viewsets.ModelViewSet):
    http_method_names = ('get', 'post')
    permission_classes = (IsCustomer,)
    filterset_class = OrderFilter
    search_fields = ('order_number',)

    def get_queryset(self):
        return Order.objects.filter(
            user=self.request.user,
        ).select_related(
            'user',
            'user__user_profile',
            'address',
            'payment_method',
            'driver',
        ).prefetch_related(
            'items__product',
            'items__shop',
            )\
        .order_by('-created_at')

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return OrderGetSerializer
        return PlaceOrderSerializer

    @action(detail=True, methods=['post'], url_path='confirm-stripe-payment')
    def confirm_stripe_payment(self, request, pk=None):
        order = self.get_object()

        if order.payment_method.type != PaymentMethod.TYPE_STRIPE:
            return Response(
                {'detail': 'This order was not paid with Stripe.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = ConfirmStripePaymentSerializer(
            data=request.data,
            context={**self.get_serializer_context(), 'order': order},
        )
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        return Response(
            OrderGetSerializer(order, context=self.get_serializer_context()).data,
            status=status.HTTP_200_OK,
        )
    @action(detail=True, methods=['post'], url_path='confirm-sham-cash-payment')
    def confirm_sham_cash_payment(self, request, pk=None):
        order = self.get_object()
        if order.payment_method.type != PaymentMethod.TYPE_SHAM_CASH:
            return Response(
                {'detail': 'This order was not paid with Sham Cash.'},
                status=status.HTTP_400_BAD_REQUEST,
            )
        serializer = ConfirmShamCashPaymentSerializer(
            data=request.data,
            context={**self.get_serializer_context(), 'order': order},
        )
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        return Response(
            serializer.to_representation(order),
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=['post'], url_path='cancel')
    def cancel(self, request, pk=None):
        order = self.get_object()
        serializer = CustomerCancelOrderSerializer(
            order,
            data={},
            context=self.get_serializer_context(),
        )
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        return Response(
            OrderGetSerializer(order, context=self.get_serializer_context()).data,
            status=status.HTTP_200_OK,
        )


class DriverOrderView(viewsets.ModelViewSet):
    http_method_names = ('get', 'patch', 'post')
    permission_classes = (IsDriver,)
    filterset_class = OrderFilter
    search_fields = ('order_number',)

    def get_queryset(self):
        return Order.objects.filter(
            driver=self.request.user,
        ).select_related(
            'user',
            'user__user_profile',
            'address',
            'payment_method',
            'driver',
        ).prefetch_related(
            'items__product',
            'items__shop',
        ).order_by('-created_at')

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return OrderGetSerializer
        return DriverUpdateStatusSerializer

    @action(detail=True, methods=['post'], url_path='confirm-cash-payment')
    def confirm_cash_payment(self, request, pk=None):
        order = self.get_object()
        serializer = ConfirmCashPaymentSerializer(
            order,
            data={},
            context=self.get_serializer_context(),
        )
        serializer.is_valid(raise_exception=True)
        order = serializer.save()
        return Response(
            OrderGetSerializer(order, context=self.get_serializer_context()).data,
            status=status.HTTP_200_OK,
        )


class ShopOrderView(viewsets.ReadOnlyModelViewSet):
    http_method_names = ('get',)
    permission_classes = (IsStaff,)
    serializer_class = ShopOrderItemSerializer
    filterset_fields = ('shop', 'order__status')

    def get_queryset(self):
        return OrderItem.objects.filter(
            shop__in=get_staff_shops(self.request.user),
        ).exclude(
            order__status=Order.STATUS_CANCELLED,
        ).select_related(
            'order',
            'order__driver',
            'product',
        ).order_by('-order__created_at')


class AdminOrderView(viewsets.ModelViewSet):
    permission_classes = (IsAdmin,)
    filterset_class = OrderFilter
    search_fields = ('order_number',)

    def get_queryset(self):
        return Order.objects.all()\
            .select_related(
                'user',
                'user__user_profile',
                'driver',
                'address',
                'payment_method',
            ).prefetch_related(
                'items__product',
                'items__shop',
            ).order_by('-created_at')

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return OrderGetSerializer
        return AdminOrderSerializer