from rest_framework import routers
from product.views import(
    ProviderProductViewSet, 
    ProviderProductImageViewSet,
    CustomerProductViewSet, 
    # AdminAdvViewSet, 
)

router = routers.DefaultRouter()

router.register('customer-products', CustomerProductViewSet, 'customer-products')
router.register('provider-products', ProviderProductViewSet, 'provider-products')
router.register('product-images', ProviderProductImageViewSet, 'product-images')
# router.register('admin-advs', AdminAdvViewSet, 'admin-advs')

urlpatterns = router.urls 
