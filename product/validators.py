from django.core.exceptions import ValidationError
from category.models import Category
from attribute.models import Attribute
from attribute.methods import get_attributes_by_category, get_attributes_ids_by_category
from product.models import Product, ProductValue
from product.attribute_validators import (
    validate_bool,
    validate_float,
    validate_str,
    validate_date,
    validate_time,
    validate_datetime,
    validate_color,
    validate_float_range,
    validate_date_range,
    validate_time_range,
    validate_datetime_range,
)


def validate_attribute_value(
        attribute: Attribute, 
        value: str, 
        min: str, 
        max: str,
    ):
    type = attribute.type

    if type == Attribute.TYPE_BOOLEAN:
        validate_bool(value)

    elif type == Attribute.TYPE_NUMBER:
        validate_float(value)

    elif type == Attribute.TYPE_STRING:
        validate_str(value)

    elif type == Attribute.TYPE_DATE:
        validate_date(value)

    elif type == Attribute.TYPE_TIME:
        validate_time(value)

    elif type == Attribute.TYPE_DATETIME:
        validate_datetime(value)

    elif type == Attribute.TYPE_COLOR:
        validate_color(value)

    elif type == Attribute.TYPE_NUMBER_RANGE:
        validate_float_range(min, max)

    elif type == Attribute.TYPE_DATE_RANGE:
        validate_date_range(min, max)

    elif type == Attribute.TYPE_TIME_RANGE:
        validate_time_range(min, max)

    elif type == Attribute.TYPE_DATETIME_RANGE:
        validate_datetime_range(min, max)

    elif type == Attribute.TYPE_SELECT:
        choices = attribute.choices.all()
        choices_values = [choice.value for choice in choices]
        if value not in choices_values:
            raise ValidationError(f'{value} is invalid choice | attribute of type {attribute.name} must be one of {choices_values}')


def validate_attribute_values_count(
        attribute: Attribute, 
        values_count: int,
    ):
    if not attribute.is_multiple and values_count > 1:
        raise ValidationError(f"{attribute.name} accept single value while {values_count} are provided.")


def validate_attribute_values(
        attribute: Attribute,
        values: list[dict[str, str]],
    ):
    for value in values:
        validate_attribute_value(
            attribute=attribute,
            value=value['value'],
            min=value['min'],
            max=value['max'],
        )


def full_validate_attribute_values(
        attribute: Attribute,
        values: list[dict[str, str]],
    ):
    validate_attribute_values_count(attribute=attribute, values_count=len(values))
    validate_attribute_values(attribute=attribute, values=values)


def validate_attributes_is_active(attributes: list[Attribute]):
    inactive_attributes = list(filter(lambda attribute: not attribute.is_active, attributes))
    if inactive_attributes:
        inactive_attributes_ids = [attribute.id for attribute in inactive_attributes]
        raise ValidationError(f'inactive attributes ids: {inactive_attributes_ids}.')


def validate_attributes_category(
        category: Category,
        attributes: list[Attribute],
    ):
    attributes_ids = get_attributes_ids_by_category(category)
    for attribute in attributes:
        if attribute.id not in attributes_ids:
            raise ValidationError(f"{attribute.name} is not valid for {category.name}.")


def validate_required_attributes_provided(
        category: Category,
        attributes_values: list[dict],
    ):
    required_attributes = get_attributes_by_category(category).filter(
        is_required=True,
        is_active=True,
    )
    provided_attribute_ids = {
        attribute_value['attribute'].id for attribute_value in attributes_values
    }
    missing = [
        attribute for attribute in required_attributes
        if attribute.id not in provided_attribute_ids
    ]
    if missing:
        missing_names = ', '.join(attribute.name for attribute in missing)
        raise ValidationError(f'These required attributes are missing: {missing_names}.')


def validate_attributes_values(attributes_values: list[dict]):
    for attribute_value in attributes_values:
        full_validate_attribute_values(
            attribute=attribute_value['attribute'],
            values=attribute_value['values'],
        )


def full_validate_attributes_values(
        category: Category,
        attributes_values: list[dict],
    ):
    attributes = [attribute_value['attribute'] for attribute_value in attributes_values]
    validate_attributes_is_active(attributes)
    validate_attributes_category(
        category=category, 
        attributes=attributes,
    )
    validate_attributes_values(attributes_values=attributes_values)


def full_validate_attribute_values_by_product(product: Product):
    values:list[ProductValue] = product.values.all()
    attributes_values_dict = {}
    for value in values:
        attribute = value.attribute
        if not attribute.is_active:
            continue
        attribute_id = str(attribute.id)
        attributes_values_dict.setdefault(
            attribute_id, 
            {
                'attribute': attribute, 
                'values': [],
            }
        )
        attributes_values_dict[attribute_id]['values'].append({
            'value': value.value,
            'min': value.min,
            'max': value.max,
        })
    attributes_values = list(attributes_values_dict.values())
    full_validate_attributes_values(
        category=product.category,
        attributes_values=attributes_values,
    )


def validate_required_attribute_for_product(product: Product):
    attributes = get_attributes_by_category(product.category)
    for attribute in attributes:
        if attribute.is_active and attribute.is_required and not ProductValue.objects.filter(product=product, attribute=attribute).exists():
            raise ValidationError(f"{attribute.name} is required and it is not provided in {product.name}.")


def validate_required_image_for_product(product: Product):
    if product.images.count() < 1:
        raise ValidationError(f"at least one image in product is required and it is not provided in {product.name}.")


def full_validate_attribute_values_with_required_by_product(product: Product):
    full_validate_attribute_values_by_product(product=product)
    validate_required_attribute_for_product(product=product)
    validate_required_image_for_product(product=product)
