from rest_framework import routers
from category.views import TreeCategoryViewSet
from product.views import (
   AdminProductViewSet,
   UserProductViewSet,
   TreeProductViewSet
)

router = routers.DefaultRouter()
router.register('admin-products', AdminProductViewSet, 'admin-products')
router.register('products', UserProductViewSet, 'products')
router.register('tree-products', TreeProductViewSet, 'tree-products')

urlpatterns = router.urls