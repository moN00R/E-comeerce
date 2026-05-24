from rest_framework.viewsets import ModelViewSet
from rest_framework.generics import CreateAPIView, RetrieveUpdateAPIView
from rest_framework.permissions import IsAuthenticated
from common.rest_framework.permissions import IsAdmin
from common.rest_framework.authentication import HeadersAuthentication
from user_profile.models import UserProfile
from user_profile.serializers import(
    UserCreateGetProfileSerializer, 
    UserUpdateProfileSerializer,
    AdminProfileSerializer,
)


class ProfileView(CreateAPIView, RetrieveUpdateAPIView):
    http_method_names = ['post', 'get', 'put', 'patch']
    permission_classes = (IsAuthenticated, )
    serializer_class = UserCreateGetProfileSerializer

    def get_object(self):
        return UserProfile.objects.get(user=self.request.user)

    def get_queryset(self):
        return UserProfile.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.request.method in ['GET', 'POST']:
            return UserCreateGetProfileSerializer
        return UserUpdateProfileSerializer 


class AdminProfileView(ModelViewSet):
    http_method_names = ['get', 'put', 'patch', 'post']
    permission_classes = (IsAuthenticated, IsAdmin)
    serializer_class = AdminProfileSerializer
    queryset = UserProfile.objects.all()
