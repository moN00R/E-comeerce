import stripe
from decouple import config
from django.db import transaction as db_transaction
from django.utils import timezone
from datetime import timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from django_apscheduler.jobstores import register_events, register_job
from currency.methods import exchange_currency
from currency.models import Currency
from banner.models import Banner
from order.models import Order
from payment.models import PaymentMethod
from transaction.models import Transaction


def deactivate_expired_banners():
    now = timezone.now()
    expired = Banner.objects.filter(is_active=True, expired_at__lte=now)
    count = expired.update(is_active=False)
    if count:
        print(f"Deactivated {count} expired banner(s).")


def get_exchange_for_currency():
    is_primary = Currency.objects.get(is_primary=True)
    currencies = Currency.objects.filter(is_primary=False)
    for currency in currencies:
        exchange_rate = exchange_currency(is_primary.symbol, currency.symbol)
        currency.exchange_rate = exchange_rate
        currency.save()
        print(f"exhange rate value {exchange_rate} and the currency object is {currency}")


def cancel_expired_pending_orders():
    '''
    Orders paid by Stripe/ShamCash stay STATUS_PENDING (with stock never
    reserved) until the customer actually confirms payment — so someone who
    adds to cart, places the order, then abandons the app at the payment step
    just leaves a dangling pending order and transaction forever. Clean those
    up after 24h.

    For Stripe specifically, check with Stripe first: if the payment actually
    succeeded but the client never called back to confirm (app crash, lost
    connection, etc.), fulfill the order instead of cancelling a paid order.
    '''
    from order.serializers import fulfill_or_refund_stripe_payment

    cutoff = timezone.now() - timedelta(hours=24)
    expired = Order.objects.filter(
        status=Order.STATUS_PENDING,
        payment_method__type__in=[
            PaymentMethod.TYPE_SHAM_CASH,
            PaymentMethod.TYPE_STRIPE,
        ],
        created_at__lt=cutoff,
    ).select_related('payment_method')

    count = 0

    for order in expired:
        count += 1

        if order.payment_method.type == PaymentMethod.TYPE_STRIPE:
            tx = order.transactions.filter(
                type=Transaction.TYPE_PAYMENT,
                payment_type=PaymentMethod.TYPE_STRIPE,
                status=Transaction.STATUS_PENDING,
            ).first()

            if tx and tx.reference:
                stripe.api_key = config('STRIPE_SECRET_KEY')
                try:
                    intent = stripe.PaymentIntent.retrieve(tx.reference)
                except stripe.error.StripeError:
                    intent = None

                if intent and intent.status == 'succeeded':
                    fulfill_or_refund_stripe_payment(order, tx)
                    continue

        with db_transaction.atomic():
            order.status = Order.STATUS_CANCELLED
            order.save(update_fields=['status'])
            order.transactions.filter(
                type=Transaction.TYPE_PAYMENT,
                status=Transaction.STATUS_PENDING,
            ).update(status=Transaction.STATUS_FAILED, notes='Payment never completed — order expired after 24h.')

    return count

def start():
    scheduler = BackgroundScheduler()

    @register_job(scheduler, "interval", minutes=1)
    def banner_expired_job():
        deactivate_expired_banners()

    @register_job(scheduler, "interval", hours=1)
    def exchange_rate():
        get_exchange_for_currency()
    
    @register_job(scheduler, "interval", hours=1)
    def cancel_expired_orders():
        cancel_expired_pending_orders()

    @register_job(scheduler, "interval", hours=1)
    def cart_abandonment_reminders():
        from cart.methods import send_cart_abandonment_reminders
        send_cart_abandonment_reminders()

    register_events(scheduler)
    scheduler.start()
