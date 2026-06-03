from rest_framework import routers
from attribute.views import AdminAttributeViewSet, AttributeViewSet

router = routers.DefaultRouter()

router.register('admin-attributes', AdminAttributeViewSet, 'admin-attributes')
router.register('attributes', AttributeViewSet, 'attributes')

urlpatterns = router.urls 
