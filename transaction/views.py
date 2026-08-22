from rest_framework.viewsets import ModelViewSet
from common.rest_framework.permissions import IsCustomer, IsAdmin
from transaction.models import Transaction
from transaction.filters import TransactionFilter
from transaction.serializers import TransactionGetSerializer


class CustomerTransactionView(ModelViewSet):
    http_method_names = ('get',)
    permission_classes = (IsCustomer,)
    serializer_class = TransactionGetSerializer
    filterset_class = TransactionFilter

    def get_queryset(self):
        return Transaction.objects.filter(
            order__user=self.request.user,
        ).select_related('order').order_by('-created_at')


class AdminTransactionView(ModelViewSet):
    http_method_names = ('get', 'patch', 'delete')
    permission_classes = (IsAdmin,)
    serializer_class = TransactionGetSerializer
    filterset_class = TransactionFilter

    def get_queryset(self):
        return Transaction.objects.all()\
            .select_related('order__user')\
            .order_by('-created_at')
