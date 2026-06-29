from rest_framework import routers
from transaction.views import CustomerTransactionView, AdminTransactionView

router = routers.DefaultRouter()
router.register('my-transactions', CustomerTransactionView, basename='my-transactions')
router.register('admin-transactions', AdminTransactionView, basename='admin-transactions')

urlpatterns = router.urls
