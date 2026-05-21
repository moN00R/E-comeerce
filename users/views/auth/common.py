from rest_framework.generics import UpdateAPIView
from rest_framework.permissions import IsAuthenticated
from common.rest_framework.permissions import IsProvider
from users.views.auth.base import BaseAuthView
from users.serializers.auth.common import (
    SignUpSerializer,
    ProviderUploadDocumentsSerializer,
    RefreshSerializer,
    ChangePasswordSerializer,
    ReSetPasswordSerializer,
)


class SignUpView(BaseAuthView):
    serializer_class = SignUpSerializer


class ProviderUploadDocumentsView(UpdateAPIView):
    permission_classes = (IsAuthenticated, IsProvider)
    serializer_class = ProviderUploadDocumentsSerializer

    def get_object(self):
        return self.request.user



class RefreshView(BaseAuthView):
    serializer_class = RefreshSerializer


class ChangePasswordView(UpdateAPIView):
    serializer_class = ChangePasswordSerializer

    def get_object(self):
        return self.request.user


class ReSetPasswordView(UpdateAPIView):
    serializer_class = ReSetPasswordSerializer

    def get_object(self):
        return self.request.user
