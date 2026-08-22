from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from common.rest_framework.permissions import IsAdmin, IsStaff, IsCustomer
from notification.methods import default_translated_push_notifications
from users.verification.phone_number import send_verification_code_phone_number_message_to_user
from users.models import User
from user_profile.serializers import AdminProfileSerializer, UserCreateGetProfileSerializer
from shop.models import Shop, ShopEmployee
from shop.methods import get_staff_shops
from shop.filters import ShopFilter, ShopEmployeeFilter
from shop.serializers import (
    AdminShopSerializer,
    StaffShopSerializer,
    CustomerShopSerializer,
    ShopEmployeeSerializer,
)


class AdminShopView(viewsets.ModelViewSet):
    permission_classes = (IsAdmin, )
    serializer_class = AdminShopSerializer
    filterset_class = ShopFilter
    search_fields = ('name', 'description')
    queryset = Shop.objects.all()\
        .select_related('user_profile')\
        .select_related('parent')\
        .prefetch_related('categories')
    

class StaffShopView(viewsets.ModelViewSet):
    http_method_names = ('get', 'post', 'put', 'patch')
    permission_classes = (IsStaff, )
    serializer_class = StaffShopSerializer
    filterset_class = ShopFilter
    search_fields = ('name', 'description')

    def get_queryset(self):
        return get_staff_shops(self.request.user)\
            .select_related('user_profile')\
            .select_related('parent')\
            .prefetch_related('categories')

    @action(detail=True, methods=['post'], url_path='create-employee')
    def create_employee(self, request, pk=None):
        if request.user.staff_type != User.STAFF_OWNER:
            return Response(
                {'detail': 'Only shop owners can create employees.'},
                status=status.HTTP_403_FORBIDDEN
            )

        shop = self.get_object()

        serializer = AdminProfileSerializer(
            data=request.data,
            context=self.get_serializer_context()
        )
        serializer.is_valid(raise_exception=True)
        profile = serializer.save()

        ShopEmployee.objects.create(shop=shop, user_profile=profile)

        send_verification_code_phone_number_message_to_user(profile.user)

        # A brand-new employee has no app device registered yet, so this
        # push won't reach anyone live — but it still lands in their
        # notification list for when they log in for the first time.
        default_translated_push_notifications(
            users=[profile.user],
            save=True,
            data={
                'title_en': "You've been added as an employee",
                'title_ar': 'تمت إضافتك كموظف',
                'body_en': f'You were added as an employee at {shop.name}. Use the credentials you were given to log in.',
                'body_ar': f'تمت إضافتك كموظف في {shop.name}. استخدم بيانات الدخول التي حصلت عليها لتسجيل الدخول.',
            },
        )

        return Response(
            UserCreateGetProfileSerializer(profile, context=self.get_serializer_context()).data,
            status=status.HTTP_201_CREATED
        )

    @action(detail=False, methods=['get'], url_path='my-employees')
    def my_employees(self, request):
        if request.user.staff_type != User.STAFF_OWNER:
            return Response(
                {'detail': 'Only shop owners can view employees.'},
                status=status.HTTP_403_FORBIDDEN
            )

        employees = ShopEmployee.objects.filter(
            shop__in=get_staff_shops(request.user)
        ).select_related('shop', 'user_profile__user')
        employees = ShopEmployeeFilter(request.query_params, queryset=employees).qs

        serializer = ShopEmployeeSerializer(employees, many=True)
        return Response(serializer.data)


class CustomerShopView(viewsets.ModelViewSet):
    http_method_names = ('get',)
    permission_classes = (IsCustomer, )
    serializer_class = CustomerShopSerializer
    filterset_class = ShopFilter
    search_fields = ('name', 'description')
    queryset = Shop.objects.filter(is_active=True).select_related('user_profile')\
    .select_related('parent')\
    .prefetch_related('categories')
