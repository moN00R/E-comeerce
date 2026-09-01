from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from common.rest_framework.permissions import IsAdmin
from churn.models import ChurnPrediction
from churn.filters import ChurnPredictionFilter
from churn.methods import run_churn_scan, send_reminder_action, send_gift_action, dismiss_action
from churn.serializers import (
    ChurnPredictionSerializer,
    ChurnActionSerializer,
    ChurnScanResultSerializer,
)


class AdminChurnViewSet(viewsets.ModelViewSet):
    http_method_names = ('get', 'post')
    permission_classes = (IsAdmin,)
    serializer_class = ChurnPredictionSerializer
    filterset_class = ChurnPredictionFilter
    search_fields = (
        'user__email',
        'user__phone_number',
    )
    ordering_fields = (
        'risk_score',
        'computed_at',
        'created_at',
    )

    def get_queryset(self):
        return (
            ChurnPrediction.objects
            .all()
            .select_related('user__user_profile', 'action_taken_by')
            .order_by('-risk_score')
        )

    @action(detail=False, methods=['post'], url_path='run-scan')
    def run_scan(self, request, *args, **kwargs):
        result = run_churn_scan()
        return Response(ChurnScanResultSerializer(result).data)

    @action(detail=True, methods=['post'], url_path='send-reminder')
    def send_reminder(self, request, *args, **kwargs):
        prediction = self.get_object()
        send_reminder_action(prediction, request.user)
        return Response(self.get_serializer(prediction).data)

    @action(detail=True, methods=['post'], url_path='send-gift')
    def send_gift(self, request, *args, **kwargs):
        prediction = self.get_object()
        serializer = ChurnActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        send_gift_action(prediction, request.user, note=serializer.validated_data.get('note'))
        return Response(self.get_serializer(prediction).data)

    @action(detail=True, methods=['post'], url_path='dismiss')
    def dismiss(self, request, *args, **kwargs):
        prediction = self.get_object()
        serializer = ChurnActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        dismiss_action(prediction, request.user, note=serializer.validated_data.get('note'))
        return Response(self.get_serializer(prediction).data)
