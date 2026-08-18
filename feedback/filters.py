from django_filters import rest_framework as filters
from common.rest_framework.filters import FilterLookupExpr
from feedback.models import Feedback


class FeedbackFilter(filters.FilterSet):
    class Meta:
        model = Feedback
        fields = {
            'product': FilterLookupExpr.OTHER,
            'user': FilterLookupExpr.OTHER,
            'rating': FilterLookupExpr.NUMBER,
            'body': FilterLookupExpr.STRING,
        }
