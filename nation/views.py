from rest_framework.viewsets import ModelViewSet
from common.rest_framework.permissions import ModelPermissions, IsAdmin
from nation.models import Country, City
from nation.filters import CountryFilter, CityFilter
from nation.serializers import (
    CountrySerializer, 
    AdminCountrySerializer,
    CitySerializer,
    GetAdminCitySerializer, 
    AdminCitySerializer,
)


class AdminCountryViewSet(ModelViewSet):
    permission_models = Country
    permission_classes = (ModelPermissions, IsAdmin)
    queryset = Country.objects.all()
    filterset_class = CountryFilter
    serializer_class = AdminCountrySerializer


class CountryViewSet(ModelViewSet):
    http_method_names = ['get']
    queryset = Country.objects.all()
    filterset_class = CountryFilter
    serializer_class = CountrySerializer


class AdminCityViewSet(ModelViewSet):
    permission_models = City
    permission_classes = (ModelPermissions, IsAdmin)
    queryset = City.objects.select_related('country')
    filterset_class = CityFilter

    def get_serializer_class(self):
        if self.request.method == "GET":
            return GetAdminCitySerializer
        return AdminCitySerializer


class CityViewSet(ModelViewSet):
    http_method_names = ['get']
    queryset = City.objects.select_related('country')
    filterset_class = CityFilter
    serializer_class = CitySerializer
