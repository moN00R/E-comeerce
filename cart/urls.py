from django.urls import path
from rest_framework import routers
from cart.views import CartView, CartItemView

router = routers.DefaultRouter()
router.register('cart-items', CartItemView, basename='cart-items')

urlpatterns = router.urls + [
    path('my-cart/', CartView.as_view({'get': 'list', 'delete': 'destroy'}), name='my-cart'),
]