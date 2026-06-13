from rest_framework import serializers
from common.audit.variables import audit_fields
from common.serializer_fields.svg_string_or_file_field import SVGStringOrFileField
from translation.methods import translate, translation_field_required_kwargs
from category.serializers import CategorySerializer
from attribute.models import Attribute, Choice


class ChoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = (
            'id',
            'attribute',
            'value',
            'is_filterable',
        )


class AttributeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attribute
        fields = (
            'id',
            'category',
            'name',
            'icon',
            'type',
            'is_multiple',
            'is_required',
            'is_filterable',
            'is_base',
            'is_active',
            'choices',
        )

    choices = ChoiceSerializer(many=True)


class GetAdminChoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = (
            'id',
            'attribute',
            'value',
            'is_filterable',
            *audit_fields,
        )


class CreateAdminChoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = (
            'value',
            'is_filterable',
        )


class UpdateAdminChoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = (
            'id',
            'value',
            'is_filterable',
        )
    
    id = serializers.CharField()


class DeleteAdminChoiceSerializer(serializers.ModelSerializer):
    id = serializers.CharField()
    delete = serializers.BooleanField()


class GetAdminAttributeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attribute
        fields = (
            'id',
            'category',
            *translate('name'),
            'icon',
            'type',
            'is_multiple',
            'is_required',
            'is_filterable',
            'is_base',
            'is_active',
            'choices',
            *audit_fields,
        )

    category = CategorySerializer()
    choices = GetAdminChoiceSerializer(many=True)


class CreateAdminAttributeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attribute
        fields = (
            'id',
            'category',
            *translate('name'),
            'icon',
            'type',
            'is_multiple',
            'is_required',
            'is_filterable',
            'is_base',
            'is_active',
            'choices',
        )
        extra_kwargs = {
            **translation_field_required_kwargs('name'),
        }

    icon = SVGStringOrFileField()
    choices = CreateAdminChoiceSerializer(many=True, required=False)

    def validate(self, attrs):
        validated_data = super().validate(attrs)
        can_has_choices = bool(validated_data.get('type') == Attribute.TYPE_SELECT)
        has_choices = bool(validated_data.get('choices'))
        category = validated_data.get('category')

        if not can_has_choices and has_choices:
            raise serializers.ValidationError('This type can not has choices')

        if can_has_choices and not has_choices:
            raise serializers.ValidationError('Select type must include choices')

        if category and not category.related_to_product:
            raise serializers.ValidationError('This category can not be assigned to attribute')

        return validated_data
        
    def create(self, validated_data):
        choices_data = validated_data.pop('choices', [])
        attribute = super().create(validated_data)
        choices = [
            Choice(attribute=attribute, **choice_data)
            for choice_data in choices_data
        ]
        Choice.objects.bulk_create(choices)
        return attribute
    
    def to_representation(self, instance):
        return GetAdminAttributeSerializer(instance, context=self.context).data


class UpdateAdminAttributeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attribute
        fields = (
            'id',
            'category',
            *translate('name'),
            'icon',
            'type',
            'is_multiple',
            'is_required',
            'is_filterable',
            'is_base',
            'is_active',
            'delete_choices_ids',
            'update_choices',
            'create_choices',
        )
        extra_kwargs = {
            **translation_field_required_kwargs('name'),
        }

    icon = SVGStringOrFileField(required=False)
    delete_choices_ids = serializers.ListField(required=False)
    update_choices = UpdateAdminChoiceSerializer(many=True, required=False)
    create_choices = CreateAdminChoiceSerializer(many=True, required=False)

    def to_internal_value(self, data):
        choices = data.pop('choices', [])
        if choices:
            data['delete_choices_ids'] = [choice['id'] for choice in choices if choice.get('id') and choice.get('delete')]
            data['update_choices'] = [choice for choice in choices if choice.get('id') and not choice.get('delete')]
            data['create_choices'] = [choice for choice in choices if not choice.get('id')]
        return super().to_internal_value(data)

    def validate(self, attrs):
        validated_data = super().validate(attrs)
        instance_type = validated_data.get('type') or self.instance.type
        can_has_choices = bool(instance_type == Attribute.TYPE_SELECT)
        category = validated_data.get('category') or self.instance.category
        has_choices = bool(
            validated_data.get('delete_choices_ids') or
            validated_data.get('update_choices') or 
            validated_data.get('create_choices') 
        )
        if not can_has_choices and has_choices:
            raise serializers.ValidationError('This type can not has choices')
        if not category.related_to_product:
            raise serializers.ValidationError('This category can not be assigned to attribute')

        return validated_data
    
    def update(self, instance, validated_data):
        delete_choices_ids = validated_data.pop('delete_choices_ids', [])
        update_choices_data = validated_data.pop('update_choices', [])
        create_choices_data = validated_data.pop('create_choices', [])
        attribute = super().update(instance, validated_data)
        if not attribute.type == Attribute.TYPE_SELECT:
            Choice.objects.filter(attribute=attribute).delete()
        else:
            update_choices = [Choice(**choice_data) for choice_data in update_choices_data]
            create_choices = [Choice(attribute=attribute, **choice_data) for choice_data in create_choices_data]
            Choice.objects.filter(id__in=delete_choices_ids).delete()
            Choice.objects.bulk_update(update_choices, ['value', 'is_filterable'])
            Choice.objects.bulk_create(create_choices)
        return attribute
    
    def to_representation(self, instance):
        return GetAdminAttributeSerializer(instance, context=self.context).data
