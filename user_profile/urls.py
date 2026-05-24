from django.urls import path
from rest_framework import routers
from user_profile.views import (
    ProfileView,
    AdminProfileView
)


router = routers.DefaultRouter()

router.register('admin-profile', AdminProfileView, basename='admin-profile')

urlpatterns = router.urls + [
    path('profile/', ProfileView.as_view(), name='profile'),
    
]
