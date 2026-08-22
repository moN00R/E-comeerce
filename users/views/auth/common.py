from rest_framework.generics import UpdateAPIView
from rest_framework.permissions import IsAuthenticated
from common.rest_framework.permissions import IsStaff
from users.views.auth.base import BaseAuthView
from users.serializers.auth.common import (
    SignUpSerializer,
    StaffUploadDocumentsSerializer,
    RefreshSerializer,
    LogoutSerializer,
    ChangePasswordSerializer,
    ReSetPasswordSerializer,
)


class SignUpView(BaseAuthView):
    serializer_class = SignUpSerializer


class StaffUploadDocumentsView(UpdateAPIView):
    permission_classes = (IsAuthenticated, IsStaff)
    serializer_class = StaffUploadDocumentsSerializer

    def get_object(self):
        return self.request.user

class RefreshView(BaseAuthView):
    serializer_class = RefreshSerializer


class LogoutView(UpdateAPIView):
    permission_classes = (IsAuthenticated,)
    serializer_class = LogoutSerializer

    def get_object(self):
        return self.request.user


class ChangePasswordView(UpdateAPIView):
    permission_classes = (IsAuthenticated, IsStaff)
    serializer_class = ChangePasswordSerializer

    def get_object(self):
        return self.request.user


class ReSetPasswordView(UpdateAPIView):
    permission_classes = (IsAuthenticated, IsStaff)
    serializer_class = ReSetPasswordSerializer

    def get_object(self):
        return self.request.user
