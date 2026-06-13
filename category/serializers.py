from rest_framework import serializers
from common.audit.variables import audit_fields
from translation.methods import translate, translation_field_required_kwargs
from category.models import Category


class AdminCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = (
            'id',
            'parent',
            *translate('name'), 
            *translate('description'), 
            'icon', 
            'related_to_shop',
            'related_to_product',
            *audit_fields,
        )
        extra_kwargs = {
            **translation_field_required_kwargs('name', 'description'),
        }


class AdminUpdateCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = (
            'id',
            'parent', 
            *translate('name'), 
            *translate('description'), 
            'icon',
            'related_to_shop',
            'related_to_product',
            *audit_fields,
        )
    

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = (
            'id',
            'parent',
            'name', 
            'description', 
            'icon', 
            'related_to_shop',
            'related_to_product',
        )
    

class TreeCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = (
            'id',
            'parent',
            'name', 
            'description', 
            'icon', 
            'related_to_shop',
            'related_to_product',
            'children',
        )

    children = serializers.SerializerMethodField()

    def get_children(self, instance):
        return TreeCategorySerializer(instance.children.all(), many=True, context=self.context).data
    