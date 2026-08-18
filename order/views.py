from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from common.rest_framework.permissions import IsCustomer, IsDriver, IsAdmin
from order.models import Order
from order.serializers import (
    OrderGetSerializer,
    PlaceOrderSerializer,
    ConfirmShamCashPaymentSerializer,
    ConfirmStripePaymentSerializer,
    CustomerCancelOrderSerializer,
    DriverUpdateStatusSerializer,
    ConfirmCashPaymentSerializer,
    AdminOrderSerializer,
)


class CustomerOrderView(viewsets.ModelViewSet):
    http_method_names = ('get', 'post')
    permission_classes = (IsCustomer,)

    def get_queryset(self):
        return Order.objects.filter(
            user=self.request.user,
        ).select_related(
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

        if order.payment_method.type != 4:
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
        if order.payment_method.type != 3:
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

    def get_queryset(self):
        return Order.objects.filter(
            driver=self.request.user,
        ).select_related(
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


class AdminOrderView(viewsets.ModelViewSet):
    permission_classes = (IsAdmin,)

    def get_queryset(self):
        return Order.objects.all()\
            .select_related(
                'user',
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