from django.utils import timezone
from rest_framework import serializers, exceptions
from common.audit.variables import audit_fields
from translation.methods import translate, translation_field_required_kwargs
from attribute.serializers import AttributeSerializer
from category.serializers import CategorySerializer
from currency.serializers import CurrencySerializer
from shop.serializers import CustomerShopSerializer
from shop.methods import get_staff_shops
from product.models import Product, ProductValue, ProductImage
from product.validators import (
    full_validate_attributes_values,
    validate_required_attributes_provided,
    validate_required_attribute_for_product,
)
from product.methods import notify_product_status_changed, notify_back_in_stock, notify_price_drop


class GetProductValueSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductValue
        fields = (
            'id',
            'product',
            'attribute',
            'value',
            'min',
            'max',
        )


class BaseProductAttributeGetterSerializer():
    def get_attributes_values(self, instance):
        dict_attributes_values = {}
        # instance.values.all() (rather than re-querying with
        # .prefetch_related here) lets this reuse the
        # values__attribute__choices prefetch done by the viewset's
        # queryset, instead of issuing a fresh query per product.
        values = instance.values.all()
        for value in values:
            attribute = value.attribute
            attribute_id = str(attribute.id)
            dict_attributes_values.setdefault(attribute_id, {
                'attribute': AttributeSerializer(attribute, context=self.context).data, 
                'values': [],
            })
            dict_attributes_values[attribute_id]['values'].append(
                GetProductValueSerializer(value, context=self.context).data
            )
        attributes_values = list(dict_attributes_values.values())
        return {
            'base': [o for o in attributes_values if o['attribute']['is_base']],
            'other': [o for o in attributes_values if not o['attribute']['is_base']],
        }

# -----------------------------------------------------------------------------------------------------

class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = (
            'id',
            'product',
            'image',
        )
    
    def validate(self, attrs):
        from shop.methods import get_staff_shops

        product = attrs.get('product')
        user = self.context['request'].user
        if product and not user.is_admin:
            if not get_staff_shops(user).filter(id=product.shop_id).exists():
                raise exceptions.PermissionDenied("you don't have permission to update this product.")
        return super().validate(attrs)
    
# -----------------------------------------------------------------------------------------------------

class GetProductSerializer(BaseProductAttributeGetterSerializer, serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = (
            'id',
            *translate('name'),
            *translate('description'),
            'category',
            'shop',
            'price',
            'currency',
            'cover_image',
            'submitted_at',
            'rejected_at',
            'accepted_at',
            'status',
            'rejection_message',
            'images',
            'attributes_values',
            'is_favorite',
            'average_rating',
            'review_count',
            *audit_fields,
        )

    category = CategorySerializer()
    currency = CurrencySerializer()
    images = ProductImageSerializer(many=True)
    attributes_values = serializers.SerializerMethodField()
    shop = CustomerShopSerializer(read_only=True)
    is_favorite = serializers.SerializerMethodField()
    average_rating = serializers.SerializerMethodField()
    review_count = serializers.SerializerMethodField()

    def get_is_favorite(self, instance):
        return getattr(instance, 'is_favorite', False)

    def get_average_rating(self, instance):
        value = getattr(instance, 'average_rating', None)
        return round(value, 2) if value is not None else None

    def get_review_count(self, instance):
        return getattr(instance, 'review_count', 0)

# -----------------------------------------------------------------------------------------------------

class CreateProductValueSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductValue
        fields = (
            'value',
            'min',
            'max',
        )


class CreateProductValuesSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductValue
        fields = (
            'attribute',
            'values',
        )
    
    values = CreateProductValueSerializer(many=True)

# -----------------------------------------------------------------------------------------------------

class StaffProductSerializer(serializers.ModelSerializer):
    attributes_values = CreateProductValuesSerializer(many=True, required=False)
    currency = CurrencySerializer(read_only=True)

    class Meta:
        model = Product
        fields = [
            'id',
            'category',
            'shop',

            *translate('name'),
            *translate('description'),

            'cover_image',

            'status',
            'rejection_message',

            'price',
            'currency',

            'quantity',

            'attributes_values',
        ]
        extra_kwargs = {
            **translation_field_required_kwargs('name', 'description'),
        }
        
    
    def validate_status(self, value):
        if value not in (Product.STATUS_DRAFT, Product.STATUS_PENDING):
            raise serializers.ValidationError(
                'A product can only be saved as draft or submitted for review here. '
                'Approving or rejecting a product is done by an admin.'
            )
        return value

    def validate(self, attrs):
        user = self.context['request'].user
        validated_data = super().validate(attrs)
        validated_data.setdefault('attributes_values', [])

        # On a partial update (e.g. a shop owner just restocking quantity or
        # tweaking price) these fields won't be in attrs at all — fall back
        # to the existing instance's values instead of KeyError-ing.
        category = validated_data.get('category', self.instance.category if self.instance else None)
        shop = validated_data.get('shop', self.instance.shop if self.instance else None)
        quantity = validated_data.get('quantity', self.instance.quantity if self.instance else None)

        full_validate_attributes_values(
            category=category,
            attributes_values=validated_data['attributes_values'],
        )

        status = validated_data.get(
            'status',
            self.instance.status if self.instance else Product.STATUS_DRAFT,
        )
        if status == Product.STATUS_PENDING:
            if 'attributes_values' in self.initial_data:
                validate_required_attributes_provided(
                    category=category,
                    attributes_values=validated_data['attributes_values'],
                )
            elif self.instance:
                validate_required_attribute_for_product(self.instance)
            else:
                validate_required_attributes_provided(
                    category=category,
                    attributes_values=[],
                )

        if user.is_staff:
            if shop not in get_staff_shops(user):
                raise serializers.ValidationError('Cant create Product for a Shop you dont have access to')

        if shop.is_base and shop.allows_branches:
            raise serializers.ValidationError('Cant create product for a base shop that has branches. Create products on a branch instead.')

        if not quantity:
            raise serializers.ValidationError('Quantity is required')

        return validated_data


    def create(self, validated_data):
        attributes_values = validated_data.pop('attributes_values')
        if validated_data.get('status') == Product.STATUS_PENDING:
            validated_data['submitted_at'] = timezone.now()
        product = super().create(validated_data)
        values_objs = [
            ProductValue(
                product=product,
                attribute=attribute_value['attribute'],
                value=value['value'],
                min=value['min'],
                max=value['max'],
            )
            for attribute_value in attributes_values
            for value in attribute_value['values']
        ]
        ProductValue.objects.bulk_create(values_objs)
        return product
    
    def update(self, product, validated_data):
        was_out_of_stock = product.quantity == 0
        old_price = product.price

        attributes_values = validated_data.pop('attributes_values')
        if product.status in [Product.STATUS_PENDING, Product.STATUS_ACCEPTED, Product.STATUS_REJECTED]:
            product.status = Product.STATUS_DRAFT
        if validated_data.get('status') == Product.STATUS_PENDING:
            validated_data['submitted_at'] = timezone.now()
        product = super().update(product, validated_data)

        if was_out_of_stock and product.quantity > 0:
            notify_back_in_stock(product)
        elif product.price < old_price:
            notify_price_drop(product)

        ProductValue.objects.filter(product=product, attribute__in=[attribute_value['attribute'] for attribute_value in attributes_values]).delete()
        values_objs = [
            ProductValue(
                product=product,
                attribute=attribute_value['attribute'],
                value=value['value'],
                min=value['min'],
                max=value['max'],
            )
            for attribute_value in attributes_values
            for value in attribute_value['values']
        ]
        ProductValue.objects.bulk_create(values_objs)
        return product

    def to_representation(self, instance):
        return GetProductSerializer(instance, context=self.context).data

# -----------------------------------------------------------------------------------------------------

class AdminProductSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = (
            'status',
            'rejection_message',
        )

    def validate_status(self, value):
        if self.instance.status != Product.STATUS_PENDING:
            raise serializers.ValidationError('Only a product pending review can be approved or rejected.')
        if value not in (Product.STATUS_ACCEPTED, Product.STATUS_REJECTED):
            raise serializers.ValidationError('Status must be either accepted or rejected.')
        return value

    def validate(self, attrs):
        validated_data = super().validate(attrs)
        if validated_data.get('status') == Product.STATUS_REJECTED and not validated_data.get('rejection_message'):
            raise serializers.ValidationError({'rejection_message': 'A rejection message is required when rejecting a product.'})
        return validated_data

    def update(self, instance, validated_data):
        status = validated_data.get('status')
        if status == Product.STATUS_ACCEPTED:
            instance.accepted_at = timezone.now()
            validated_data['rejection_message'] = None
        elif status == Product.STATUS_REJECTED:
            instance.rejected_at = timezone.now()
        instance = super().update(instance, validated_data)
        notify_product_status_changed(instance)
        return instance

    def to_representation(self, instance):
        return GetProductSerializer(instance, context=self.context).data

