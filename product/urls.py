from rest_framework import routers
from product.views import(
    ProductViewSet,
    ProductImageViewSet,
    CustomerProductViewSet,
    AdminProductViewSet,
)

router = routers.DefaultRouter()

router.register('customer-products', CustomerProductViewSet, 'customer-products')
router.register('products', ProductViewSet, 'products')
router.register('product-images', ProductImageViewSet, 'product-images')
router.register('admin-products', AdminProductViewSet, 'admin-products')

urlpatterns = router.urls
