from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated
from common.rest_framework.permissions import IsAdmin
from national.models import Country, City
from .serializers import CountrySerializer, CitySerializer


# ─── USER APIs (read-only) ────────────────────────────────────────────────────

class CountryListView(ListAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = CountrySerializer
    queryset = Country.objects.all()


class CountryDetailView(RetrieveAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = CountrySerializer
    queryset = Country.objects.all()


class CityListView(ListAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = CitySerializer

    def get_queryset(self):
        qs = City.objects.all()
        # Filter by country: GET /api/national/cities/?country=1
        country_id = self.request.query_params.get('country')
        if country_id:
            qs = qs.filter(country_id=country_id)
        return qs


class CityDetailView(RetrieveAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = CitySerializer
    queryset = City.objects.all()


# ─── ADMIN APIs (full CRUD) ───────────────────────────────────────────────────

class AdminCountryView(ModelViewSet):
    http_method_names = ['get', 'post', 'put', 'patch', 'delete']
    permission_classes = (IsAuthenticated, IsAdmin)
    serializer_class = CountrySerializer
    queryset = Country.objects.all()


class AdminCityView(ModelViewSet):
    http_method_names = ['get', 'post', 'put', 'patch', 'delete']
    permission_classes = (IsAuthenticated, IsAdmin)
    serializer_class = CitySerializer
    queryset = City.objects.all()
    