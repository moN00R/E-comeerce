from notification.methods import default_translated_push_notifications


def _users_who_favorited(product):
    from users.models import User
    from product.models import FavoriteProduct

    favorited_user_ids = FavoriteProduct.objects.filter(product=product).values_list('user_id', flat=True)
    return list(User.objects.filter(id__in=favorited_user_ids))


def notify_product_status_changed(product):
    owner = product.shop.user_profile.user

    if product.status == product.STATUS_ACCEPTED:
        title_en, title_ar = 'Product approved', 'تمت الموافقة على المنتج'
        body_en = f'Your product "{product.name}" has been approved and is now live.'
        body_ar = f'تمت الموافقة على منتجك "{product.name}" وهو الآن متاح للعرض.'
    elif product.status == product.STATUS_REJECTED:
        title_en, title_ar = 'Product rejected', 'تم رفض المنتج'
        body_en = f'Your product "{product.name}" was rejected.'
        body_ar = f'تم رفض منتجك "{product.name}".'
        if product.rejection_message:
            body_en += f' Reason: {product.rejection_message}'
            body_ar += f' السبب: {product.rejection_message}'
    else:
        return

    default_translated_push_notifications(
        users=[owner],
        save=True,
        data={
            'title_en': title_en,
            'title_ar': title_ar,
            'body_en': body_en,
            'body_ar': body_ar,
        },
    )


def notify_back_in_stock(product):
    users = _users_who_favorited(product)
    if not users:
        return

    default_translated_push_notifications(
        users=users,
        save=True,
        data={
            'title_en': 'Back in stock',
            'title_ar': 'متوفر مجددًا',
            'body_en': f'"{product.name}" is back in stock — grab it before it sells out again.',
            'body_ar': f'"{product.name}" متوفر مجددًا. احصل عليه قبل نفاد الكمية مرة أخرى.',
        },
    )


def notify_price_drop(product):
    users = _users_who_favorited(product)
    if not users:
        return

    default_translated_push_notifications(
        users=users,
        save=True,
        data={
            'title_en': 'Price drop',
            'title_ar': 'انخفاض السعر',
            'body_en': f'Good news — the price of "{product.name}" just dropped.',
            'body_ar': f'خبر سار! انخفض سعر "{product.name}".',
        },
    )
