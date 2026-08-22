import threading
from datetime import timedelta
from django.conf import settings
from django.core.mail import send_mail
from django.db.models import Q
from django.template.loader import render_to_string
from django.utils import timezone
from cart.models import Cart
from notification.methods import default_translated_push_notifications


REMINDER_INTERVAL = timedelta(hours=24)
MAX_REMINDERS = 15


def _build_reminder_email_context(cart_items):
    rows = []
    total = 0
    currency_symbol = ''

    for cart_item in cart_items:
        product = cart_item.product
        subtotal = product.price * cart_item.quantity
        total += subtotal
        currency_symbol = getattr(product.currency, 'symbol', '') or currency_symbol
        rows.append({
            'name': product.name,
            'quantity': cart_item.quantity,
            'price': product.price,
            'subtotal': subtotal,
        })

    return {'items': rows, 'total': total, 'currency_symbol': currency_symbol}


def _send_cart_reminder_email(user, cart_items):
    context = _build_reminder_email_context(cart_items)
    send_mail(
        subject='Your cart misses you 🛒',
        html_message=render_to_string('cart_reminder_email.html', context),
        from_email=settings.EMAIL_HOST_USER,
        recipient_list=[user.email],
        message='',
    )


def send_cart_reminder_email(user, cart_items):
    threading.Thread(target=_send_cart_reminder_email, args=(user, list(cart_items))).start()


def get_due_abandoned_carts():
    '''
    Carts with items, whose owner hasn't been reminded 15 times yet, and
    where a reminder is actually due: 24h after the cart's last activity for
    the first reminder, then 24h after the previous reminder for every one
    after that.
    '''
    now = timezone.now()
    cutoff = now - REMINDER_INTERVAL

    return Cart.objects.filter(
        Q(reminder_count=0, last_activity_at__lte=cutoff) |
        Q(reminder_count__gt=0, last_reminder_sent_at__lte=cutoff),
        reminder_count__lt=MAX_REMINDERS,
        items__isnull=False,
        user__is_active=True,
        user__deleted__isnull=True,
    ).distinct().select_related('user').prefetch_related('items__product__currency')


def send_cart_abandonment_reminders():
    now = timezone.now()
    sent_count = 0

    for cart in get_due_abandoned_carts():
        user = cart.user
        cart_items = list(cart.items.all())

        if not cart_items:
            continue

        if user.email:
            send_cart_reminder_email(user, cart_items)

        default_translated_push_notifications(
            users=[user],
            save=True,
            data={
                'title_en': 'You left something in your cart',
                'title_ar': 'تركت شيئا في سلتك',
                'body_en': 'Complete your purchase before it sells out!',
                'body_ar': 'أكمل عملية الشراء قبل نفاد الكمية!',
            },
        )

        cart.reminder_count += 1
        cart.last_reminder_sent_at = now
        cart.save(update_fields=['reminder_count', 'last_reminder_sent_at'])
        sent_count += 1

    return sent_count
