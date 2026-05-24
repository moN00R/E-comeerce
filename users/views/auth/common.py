from rest_framework.generics import UpdateAPIView
from rest_framework.permissions import IsAuthenticated
from common.rest_framework.permissions import IsProvider
from users.models import User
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
    permission_classes = ()
    serializer_class = ProviderUploadDocumentsSerializer

    def get_object(self):
        phone_number = self.request.data.get('phone_number')
        return User.objects.filter(phone_number=phone_number).first()

class RefreshView(BaseAuthView):
    serializer_class = RefreshSerializer


class ChangePasswordView(UpdateAPIView):
    permission_classes = (IsAuthenticated, IsProvider)
    serializer_class = ChangePasswordSerializer

    def get_object(self):
        return self.request.user


class ReSetPasswordView(UpdateAPIView):
    permission_classes = (IsAuthenticated, IsProvider)
    serializer_class = ReSetPasswordSerializer

    def get_object(self):
        return self.request.user
