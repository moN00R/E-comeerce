from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from common.rest_framework.permissions import IsAdmin, IsStaff, IsCustomer
from users.verification.phone_number import send_verification_code_phone_number_message_to_user
from users.models import User
from user_profile.serializers import AdminProfileSerializer, UserCreateGetProfileSerializer
from shop.models import Shop, ShopEmployee
from shop.serializers import (
    AdminShopSerializer,
    StaffShopSerializer,
    CustomerShopSerializer,
    ShopEmployeeSerializer,
)


class AdminShopView(viewsets.ModelViewSet):
    permission_classes = (IsAdmin, )
    serializer_class = AdminShopSerializer
    queryset = Shop.objects.all()\
        .select_related('user_profile')\
        .select_related('parent')\
        .prefetch_related('categories')
    

class StaffShopView(viewsets.ModelViewSet):
    http_method_names = ('get', 'post', 'put', 'patch')
    permission_classes = (IsStaff, )
    serializer_class = StaffShopSerializer

    def get_queryset(self):
        user = self.request.user
        if user.staff_type == User.STAFF_OWNER:
            return Shop.objects.filter(user_profile=user.user_profile).select_related('parent')\
            .prefetch_related('categories')
        elif user.staff_type == User.STAFF_EMPLOYEE:
            return Shop.objects.filter(employees__user_profile=user.user_profile)\
            .select_related('user_profile')\
            .select_related('parent')\
            .prefetch_related('categories')
        return Shop.objects.none()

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

        owner_shops = Shop.objects.filter(user_profile=request.user.user_profile)
        employees = ShopEmployee.objects.filter(
            shop__in=owner_shops
        ).select_related('shop', 'user_profile__user')

        serializer = ShopEmployeeSerializer(employees, many=True)
        return Response(serializer.data)


class CustomerShopView(viewsets.ModelViewSet):
    http_method_names = ('get',)
    permission_classes = (IsCustomer, )
    serializer_class = CustomerShopSerializer
    queryset = Shop.objects.filter(is_active=True).select_related('user_profile')\
    .select_related('parent')\
    .prefetch_related('categories')
