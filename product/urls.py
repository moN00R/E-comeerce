from rest_framework import routers
from product.views import(
    ProductViewSet, 
    ProductImageViewSet,
    CustomerProductViewSet, 
)

router = routers.DefaultRouter()

router.register('customer-products', CustomerProductViewSet, 'customer-products')
router.register('products', ProductViewSet, 'products')
router.register('product-images', ProductImageViewSet, 'product-images')

urlpatterns = router.urls 
