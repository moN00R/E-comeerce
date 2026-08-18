from rest_framework import serializers
from order.models import Order, OrderItem
from feedback.models import Feedback


class ReviewerSerializer(serializers.Serializer):
    id = serializers.UUIDField(source='user.id', read_only=True)
    first_name = serializers.SerializerMethodField()
    last_name = serializers.SerializerMethodField()

    def get_first_name(self, instance):
        profile = getattr(instance.user, 'user_profile', None)
        return profile.first_name if profile else None

    def get_last_name(self, instance):
        profile = getattr(instance.user, 'user_profile', None)
        return profile.last_name if profile else None


class FeedbackGetSerializer(serializers.ModelSerializer):
    reviewer = ReviewerSerializer(source='*', read_only=True)

    class Meta:
        model = Feedback
        fields = (
            'id',
            'product',
            'reviewer',
            'rating',
            'body',
            'created_at',
            'updated_at',
        )


class FeedbackWriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feedback
        fields = (
            'id',
            'product',
            'rating',
            'body',
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance is not None:
            # A review's product can't be reassigned on update — silently
            # ignore it if sent, only rating/body are editable.
            self.fields['product'].read_only = True

    def validate(self, attrs):
        validated_data = super().validate(attrs)

        user = self.context['request'].user
        product = attrs.get('product') or (self.instance.product if self.instance else None)
        rating = attrs.get('rating', self.instance.rating if self.instance else None)
        body = attrs.get('body', self.instance.body if self.instance else None)

        if rating is None and not body:
            raise serializers.ValidationError('Provide a rating, a review, or both.')

        if not self.instance and Feedback.objects.filter(user=user, product=product).exists():
            raise serializers.ValidationError(
                'You have already reviewed this product. Update your existing review instead.'
            )

        if not OrderItem.objects.filter(
            product=product,
            order__user=user,
            order__status=Order.STATUS_DELIVERED,
        ).exists():
            raise serializers.ValidationError(
                'You can only rate or review a product you have purchased and received.'
            )

        return validated_data

    def create(self, validated_data):
        validated_data['user'] = self.context['request'].user
        return super().create(validated_data)

    def to_representation(self, instance):
        return FeedbackGetSerializer(instance, context=self.context).data
