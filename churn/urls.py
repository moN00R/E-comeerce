from rest_framework import routers
from churn.views import AdminChurnViewSet

router = routers.DefaultRouter()

router.register('admin-churn-predictions', AdminChurnViewSet, 'admin-churn-predictions')

urlpatterns = router.urls
