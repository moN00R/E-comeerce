from rest_framework import routers
from product.views import(
    ProviderProductViewSet, 
    # AdvViewSet, 
    # AdminAdvViewSet, 
    ProductImageViewSet
)

router = routers.DefaultRouter()

# router.register('advs', AdvViewSet, 'advs')
router.register('provider-products', ProviderProductViewSet, 'provider-products')
# router.register('admin-advs', AdminAdvViewSet, 'admin-advs')
router.register('product-images', ProductImageViewSet, 'product-images')

urlpatterns = router.urls 
