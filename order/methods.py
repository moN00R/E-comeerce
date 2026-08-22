
import requests
from django.core.exceptions import ValidationError
from decouple import config
from decimal import Decimal

from notification.methods import default_translated_push_notifications
from shop.methods import get_shop_staff_users
from transaction.models import Transaction


ORDER_STATUS_NOTIFICATION_MESSAGES = {
    # Order.STATUS_PICKED_UP / ON_THE_WAY / DELIVERED -> (title_en, title_ar, body_en, body_ar)
    3: (
        'Order picked up',
        'تم استلام الطلب',
        'Your order {order_number} has been picked up by the driver.',
        'تم استلام طلبك {order_number} من قبل السائق.',
    ),
    4: (
        'Order on the way',
        'الطلب في الطريق',
        'Your order {order_number} is on its way to you.',
        'طلبك {order_number} في طريقه إليك.',
    ),
    5: (
        'Order delivered',
        'تم توصيل الطلب',
        'Your order {order_number} has been delivered. Enjoy!',
        'تم توصيل طلبك {order_number}. بالهناء والشفاء!',
    ),
}


def notify_order_placed(order):
    default_translated_push_notifications(
        users=[order.user],
        save=True,
        data={
            'title_en': 'Order placed',
            'title_ar': 'تم تقديم الطلب',
            'body_en': f'Your order {order.order_number} has been placed successfully.',
            'body_ar': f'تم تقديم طلبك {order.order_number} بنجاح.',
        },
    )


def notify_shops_new_order(order, shops):
    for shop in shops:
        default_translated_push_notifications(
            users=get_shop_staff_users(shop),
            save=True,
            data={
                'title_en': 'New order',
                'title_ar': 'طلب جديد',
                'body_en': f'You have a new order ({order.order_number}) to prepare.',
                'body_ar': f'لديك طلب جديد ({order.order_number}) لتجهيزه.',
            },
        )


def notify_driver_assigned(order):
    if not order.driver_id:
        return
    default_translated_push_notifications(
        users=[order.driver],
        save=True,
        data={
            'title_en': 'New delivery assigned',
            'title_ar': 'تم تعيين توصيلة جديدة',
            'body_en': f'Order {order.order_number} has been assigned to you for delivery.',
            'body_ar': f'تم تعيين الطلب {order.order_number} لك للتوصيل.',
        },
    )


def notify_order_status_changed(order):
    message = ORDER_STATUS_NOTIFICATION_MESSAGES.get(order.status)
    if not message:
        return
    title_en, title_ar, body_en, body_ar = message
    default_translated_push_notifications(
        users=[order.user],
        save=True,
        data={
            'title_en': title_en,
            'title_ar': title_ar,
            'body_en': body_en.format(order_number=order.order_number),
            'body_ar': body_ar.format(order_number=order.order_number),
        },
    )


def notify_payment_success(order):
    default_translated_push_notifications(
        users=[order.user],
        save=True,
        data={
            'title_en': 'Payment received',
            'title_ar': 'تم استلام الدفعة',
            'body_en': f'Your payment for order {order.order_number} was successful.',
            'body_ar': f'تم بنجاح دفع طلبك {order.order_number}.',
        },
    )


def notify_payment_failed(order):
    default_translated_push_notifications(
        users=[order.user],
        save=True,
        data={
            'title_en': 'Payment failed',
            'title_ar': 'فشلت عملية الدفع',
            'body_en': f'Your payment for order {order.order_number} did not go through. Please try again.',
            'body_ar': f'لم تتم عملية الدفع لطلبك {order.order_number}. الرجاء المحاولة مرة أخرى.',
        },
    )


def notify_refund(order, refund_transaction):
    if refund_transaction.status == Transaction.STATUS_SUCCESS:
        title_en, title_ar = 'Refund completed', 'تم إتمام الاسترداد'
        body_en = f'You have been refunded for order {order.order_number}.'
        body_ar = f'تم استرداد المبلغ الخاص بطلبك {order.order_number}.'
    elif refund_transaction.status == Transaction.STATUS_FAILED:
        title_en, title_ar = 'Refund issue', 'مشكلة في الاسترداد'
        body_en = f'We could not process your refund for order {order.order_number} automatically. Our support team will follow up.'
        body_ar = f'لم نتمكن من معالجة استرداد طلبك {order.order_number} تلقائيًا. سيتواصل معك فريق الدعم.'
    else:
        title_en, title_ar = 'Refund in progress', 'الاسترداد قيد المعالجة'
        body_en = f'A refund for order {order.order_number} is being processed.'
        body_ar = f'يتم حاليًا معالجة استرداد المبلغ الخاص بطلبك {order.order_number}.'

    default_translated_push_notifications(
        users=[order.user],
        save=True,
        data={
            'title_en': title_en,
            'title_ar': title_ar,
            'body_en': body_en,
            'body_ar': body_ar,
        },
    )


def verify_sham_cash_payment(sender_address: str, transaction_id: int, created_at=None) -> dict:
    url = "https://api.shamcash-api.com/v1/transactions"
    headers = {
        "Authorization": f"Bearer {config('SHAM_CASH_API_KEY')}",
        "Accept": "application/json",
    }
    params = {
        "account_id": config("SHAM_CASH_ACCOUNT_ID"),
        "limit": 50,
    }
    if created_at:
        params["start_at"] = created_at.strftime("%Y-%m-%d")

    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        payload = response.json()

        if payload.get("status") != "success":
            raise ValidationError({
                "sham_cash": payload.get("message", "ShamCash request failed.")
            })

        transactions = (payload.get("data") or {}).get("transactions") or []

        for tx in transactions:
            if (
                tx.get("transaction_id") == transaction_id
                and tx.get("sender_address") == sender_address
            ):
                return tx

        raise ValidationError({
            "payment": "No ShamCash transaction found with this ID and sender address."
        })

    except requests.RequestException as e:
        raise ValidationError({"sham_cash": f"Could not connect to ShamCash: {str(e)}"})

def convert_to_usd(amount, currency_code: str) -> Decimal:
    from currency.methods import exchange_currency
    code = currency_code.upper()
    amount = Decimal(str(amount))
    if code == "USD":
        return amount
    rate = Decimal(str(exchange_currency(code.lower(), "usd")))
    return amount * rate