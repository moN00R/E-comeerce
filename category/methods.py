from category.models import Category


def get_parents_by_category(category):
    parents = [category]
    while category and category.parent:
        category = category.parent
        parents.append(category)
    return parents


def get_parents_ids_by_category(category):
    parents = get_parents_by_category(category)
    parents_ids = [category.id for category in parents]
    return parents_ids


def get_parents_by_category_id(category_id):
    category = Category.objects.get(id=category_id)
    return get_parents_by_category(category)


def get_parents_ids_by_category_id(category_id):
    category = Category.objects.get(id=category_id)
    return get_parents_ids_by_category(category)

# --------------------------------------------------------------

def get_children_by_category(category):
    children = []
    children_layer = [category]
    while children_layer:
        children.extend(children_layer)
        children_layer = Category.objects.filter(parent__in=children_layer)
    return children


def get_children_ids_by_category(category):
    children = get_children_by_category(category)
    children_ids = [child.id for child in children]
    return children_ids


def get_children_by_category_id(category_id):
    category = Category.objects.get(id=category_id)
    return get_children_by_category(category)


def get_children_ids_by_category_id(category_id):
    category = Category.objects.get(id=category_id)
    return get_children_ids_by_category(category)
