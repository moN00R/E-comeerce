from rest_framework import status
from rest_framework.viewsets import ModelViewSet
from rest_framework.response import Response
from rest_framework.exceptions import NotFound
from common.rest_framework.permissions import IsCustomer
from cart.models import Cart, CartItem
from cart.serializers import (
    CartGetSerializer,
    CartItemSerializer,
)


class CartView(ModelViewSet):
    http_method_names = ('get', 'delete')
    permission_classes = (IsCustomer,)
    serializer_class = CartGetSerializer

    def get_queryset(self):
        cart, _ = Cart.objects.get_or_create(user=self.request.user)
        return Cart.objects.filter(id=cart.id).prefetch_related('items__product__shop',)
    
    def list(self, request, *args, **kwargs):
        cart = self.get_queryset().first()
        serializer = self.get_serializer(cart)
        return Response(serializer.data)
    
    def destroy(self, request, *args, **kwargs):
        cart = self.get_queryset().first()
        serializer = self.get_serializer(cart)
        serializer.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


class CartItemView(ModelViewSet):
    http_method_names = ('post', 'patch', 'delete')
    permission_classes = (IsCustomer,)
    serializer_class = CartItemSerializer

    def get_queryset(self):
        cart = Cart.objects.filter(user=self.request.user).first()
        if not cart:
            return CartItem.objects.none()
        return CartItem.objects.filter(cart=cart).select_related(
            'product__shop',
        )
    
    def get_object(self):
        cart = Cart.objects.filter(user=self.request.user).first()
        if not cart:
            raise NotFound()
        try:
            return CartItem.objects.get(cart=cart, product_id=self.kwargs['pk'])
        except CartItem.DoesNotExist:
            raise NotFound()
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        serializer.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

