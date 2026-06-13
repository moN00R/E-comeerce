from django.urls import include, path
from rest_framework import routers
from national.views import (
    CountryListView,
    CountryDetailView,
    CityListView,
    CityDetailView,
    AdminCountryView,
    AdminCityView
)
router = routers.DefaultRouter()
# Admin routes
router.register('admin/countries', AdminCountryView)
router.register('admin/cities', AdminCityView)

urlpatterns = router.urls + [
    # User endpoints
    path('countries/', CountryListView.as_view(), name='country-list'),
    path('countries/<int:pk>/', CountryDetailView.as_view(), name='country-detail'),
    path('cities/', CityListView.as_view(), name='city-list'),
    path('cities/<int:pk>/', CityDetailView.as_view(), name='city-detail'),


#Admin endppints
path('', include(router.urls)),
]
