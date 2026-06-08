from rest_framework import routers
from category.views import (
   AdminCategoryViewSet,
   UserCategoryViewSet,
   TreeCategoryViewSet,

)

router = routers.DefaultRouter()

router.register('admin-categories', AdminCategoryViewSet, 'admin-categories')
router.register('categories', UserCategoryViewSet, 'categories')
router.register('tree-categories', TreeCategoryViewSet, 'tree-categories')

urlpatterns = router.urls
