from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework.generics import CreateAPIView, RetrieveUpdateAPIView
from rest_framework.permissions import IsAuthenticated
from common.rest_framework.permissions import IsAdmin
from user_profile.models import UserProfile
from user_profile.filters import UserProfileFilter
from user_profile.serializers import(
    UserCreateGetProfileSerializer, 
    UserUpdateProfileSerializer,
    AdminProfileSerializer,
)
from users.models import User


class ProfileView(CreateAPIView, RetrieveUpdateAPIView):
    http_method_names = ['post', 'get', 'put', 'patch']
    permission_classes = (IsAuthenticated, )
    serializer_class = UserCreateGetProfileSerializer

    def get_object(self):
        return get_object_or_404(self.get_queryset())

    def get_queryset(self):
        return UserProfile.objects.filter(user=self.request.user)\
            .select_related('user')\
            .prefetch_related('addresses')

    def get_serializer_class(self):
        if self.request.method in ['GET', 'POST']:
            return UserCreateGetProfileSerializer
        return UserUpdateProfileSerializer 


class AdminProfileView(ModelViewSet):
    http_method_names = ['get', 'put', 'patch', 'post']
    permission_classes = (IsAdmin, )
    serializer_class = AdminProfileSerializer
    filterset_class = UserProfileFilter
    search_fields = ('first_name', 'last_name', 'user__email', 'user__phone_number')
    queryset = UserProfile.objects.all().select_related('user').prefetch_related('addresses')

    @action(detail=False, methods=['get', 'post', 'patch'], url_path='me')
    def manage_my_profile(self, request, *args, **kwargs):
        user = request.user
        instance = UserProfile.objects.filter(user=user).first()

        if request.method == 'GET':
            if not instance:
                return Response({"detail": "Profile not found for this admin user."}, status=status.HTTP_404_NOT_FOUND)
            
            serializer = self.get_serializer(instance)
            return Response(serializer.data, status=status.HTTP_200_OK)
    
        if request.method == 'POST':
            if instance:
                return Response({"detail": "Profile already exists for this admin user. Use PATCH to update it."},status=status.HTTP_400_BAD_REQUEST)

            # The `user` field only exists so an admin can link/create a
            # profile for someone else; here the user is always the caller,
            # so satisfy the field with their own id rather than asking the
            # client to send one. save(user=user) still wins either way
            # (see AdminProfileSerializer.create), this just gets the
            # request past field-level validation first.
            data = request.data.copy()
            data['user'] = str(user.id)
            serializer = self.get_serializer(data=data)
            serializer.is_valid(raise_exception=True)
            serializer.save(user=user)
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        if request.method == 'PATCH':
            if not instance:
                return Response({"detail": "Profile not found. Use POST to create it first."},status=status.HTTP_404_NOT_FOUND)

            serializer = self.get_serializer(instance, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
