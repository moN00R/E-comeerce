from category.models import Category
from category.methods import get_parents_ids_by_category, get_parents_ids_by_category_id
from attribute.models import Attribute


def get_attributes_by_category(category: Category):
    categories_ids = get_parents_ids_by_category(category)
    return Attribute.objects.filter(category_id__in=categories_ids)


def get_attributes_by_category_id(category_id):
    categories_ids = get_parents_ids_by_category_id(category_id)
    return Attribute.objects.filter(category_id__in=categories_ids)


def get_attributes_ids_by_category(category: Category):
    categories_ids = get_parents_ids_by_category(category)
    return Attribute.objects.filter(category_id__in=categories_ids).values_list('id', flat=True)


def get_attributes_ids_by_category_id(category_id):
    categories_ids = get_parents_ids_by_category_id(category_id)
    return Attribute.objects.filter(category_id__in=categories_ids).values_list('id', flat=True)
