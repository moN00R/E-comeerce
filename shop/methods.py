from shop.models import Shop


def get_staff_shops(user):
    '''Shops a staff user (owner or employee) is allowed to see/manage.'''
    from users.models import User

    user_profile = getattr(user, 'user_profile', None)
    if not user_profile:
        return Shop.objects.none()

    if user.staff_type == User.STAFF_OWNER:
        return Shop.objects.filter(user_profile=user_profile)
    if user.staff_type == User.STAFF_EMPLOYEE:
        return Shop.objects.filter(employees__user_profile=user_profile)
    return Shop.objects.none()


def get_shop_staff_users(shop):
    '''Every user who works at a shop: its owner plus all of its employees.'''
    users = [shop.user_profile.user]
    users += [
        employee.user_profile.user
        for employee in shop.employees.select_related('user_profile__user').all()
    ]
    return users
