from django.urls import path
from system_info.views import (
    AdminSystemInfoView,
    SystemInfoView,
    AdminShamCashAccountView,
    ShamCashAccountView,
)


urlpatterns = [
    path('admin-system-info/', AdminSystemInfoView.as_view(), name='admin-system-info'),
    path('system-info/', SystemInfoView.as_view(), name='system-info'),
    path('admin-sham-cash-account/', AdminShamCashAccountView.as_view(), name='admin-sham-cash-account'),
    path('sham-cash-account/', ShamCashAccountView.as_view(), name='sham-cash-account'),
]
