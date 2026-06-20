from rest_framework import serializers, exceptions
from common.audit.variables import audit_fields
from translation.methods import translate, translation_field_required_kwargs
from attribute.serializers import AttributeSerializer
from category.serializers import CategorySerializer
from currency.serializers import CurrencySerializer
from shop.serializers import CustomerShopSerializer 
from product.models import Product, ProductValue, ProductImage
from product.validators import full_validate_attributes_values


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
        values = instance.values.prefetch_related('attribute__choices')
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
        product = attrs.get('product')
        user = self.context['request'].user
        if product and not user.is_admin:
            if product and product.user_profile != user.user_profile:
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
            *audit_fields,
        )
    
    category = CategorySerializer()
    currency = CurrencySerializer()
    images = ProductImageSerializer(many=True)
    attributes_values = serializers.SerializerMethodField()
    shop = CustomerShopSerializer(read_only=True)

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

class ProviderProductSerializer(serializers.ModelSerializer):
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
        
    
    def validate(self, attrs):
        user = self.context['request'].user
        validated_data = super().validate(attrs)
        validated_data.setdefault('attributes_values', [])
        full_validate_attributes_values(
            category=validated_data['category'],
            attributes_values=validated_data['attributes_values'],
        )

        if user.is_provider:
            if user.user_profile != validated_data['shop'].user_profile:
                raise serializers.ValidationError('Cant create Product for Shop that you dont owned')
            
        if validated_data['shop'].child_shops.exists() or validated_data['shop'].is_base:
            raise serializers.ValidationError('Cant create product for Base Branch (parent Shop)')
        
        if not validated_data['quantity']:
            raise serializers.ValidationError('Quantity is required')

        return validated_data
    

    def create(self, validated_data):
        attributes_values = validated_data.pop('attributes_values')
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
        attributes_values = validated_data.pop('attributes_values')
        if product.status in [Product.STATUS_PENDING, Product.STATUS_ACCEPTED, Product.STATUS_REJECTED]:
            product.status = Product.STATUS_DRAFT
        product = super().update(product, validated_data)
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

