from django_filters import rest_framework as filters
from common.rest_framework.filters import FilterLookupExpr
from user_profile.models import UserProfile


class UserProfileFilter(filters.FilterSet):
    class Meta:
        model = UserProfile
        fields = {
            'first_name': FilterLookupExpr.STRING,
            'last_name': FilterLookupExpr.STRING,
            'gender': FilterLookupExpr.NUMBER,
            'user': FilterLookupExpr.OTHER,
            'user__is_staff': FilterLookupExpr.BOOLEAN,
            'user__is_customer': FilterLookupExpr.BOOLEAN,
            'user__staff_type': FilterLookupExpr.NUMBER,
            'user__status_as_staff': FilterLookupExpr.NUMBER,
            'user__phone_number': FilterLookupExpr.STRING,
            'user__email': FilterLookupExpr.STRING,
        }
