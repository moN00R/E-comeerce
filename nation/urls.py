from rest_framework import routers
from nation.views import (
    AdminCountryViewSet, 
    CountryViewSet, 
    AdminCityViewSet, 
    CityViewSet,
)

router = routers.DefaultRouter()

router.register('admin-cities', AdminCityViewSet, 'admin-cities')
router.register('cities', CityViewSet, 'cities')
router.register('admin-countries', AdminCountryViewSet, 'admin-countries')
router.register('countries', CountryViewSet, 'countries')

urlpatterns = router.urls 
