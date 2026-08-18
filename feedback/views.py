from rest_framework.permissions import AllowAny
from rest_framework.viewsets import ModelViewSet
from common.rest_framework.permissions import IsAdmin, IsCustomer, ModelPermissions
from feedback.models import Feedback
from feedback.filters import FeedbackFilter
from feedback.serializers import FeedbackGetSerializer, FeedbackWriteSerializer


class FeedbackViewSet(ModelViewSet):
    http_method_names = ('get', 'post', 'patch', 'delete')
    filterset_class = FeedbackFilter

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsCustomer()]

    def get_queryset(self):
        queryset = Feedback.objects.all().select_related('user__user_profile', 'product')
        if self.request.method == 'GET':
            return queryset
        return queryset.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return FeedbackGetSerializer
        return FeedbackWriteSerializer


class AdminFeedbackViewSet(ModelViewSet):
    http_method_names = ('get', 'delete')
    permission_classes = (IsAdmin, ModelPermissions)
    serializer_class = FeedbackGetSerializer
    filterset_class = FeedbackFilter
    queryset = Feedback.objects.all().select_related('user__user_profile', 'product')
