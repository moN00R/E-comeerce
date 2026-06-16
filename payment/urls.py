from rest_framework import routers
from payment.views import PaymentMethodViewSet, AdminPaymentMethodViewSet

router = routers.DefaultRouter()

router.register('payment-methods', PaymentMethodViewSet, 'payment-methods')
router.register('admin-payment-methods', AdminPaymentMethodViewSet, 'admin-payment-methods')

urlpatterns = router.urls 
