from django.utils import timezone
from datetime import timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from django_apscheduler.jobstores import register_events, register_job
from currency.methods import exchange_currency
from currency.models import Currency
from banner.models import Banner
from order.models import Order
from payment.models import PaymentMethod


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
    cutoff = timezone.now() - timedelta(hours=24)
    expired = Order.objects.filter(
        status=Order.STATUS_PENDING,
        payment_method__type__in=[
            PaymentMethod.TYPE_SHAM_CASH,
            PaymentMethod.TYPE_STRIPE,
        ],
        created_at__lt=cutoff,
    )
    count = expired.count()
    for order in expired:
        order.status = Order.STATUS_CANCELLED
        order.save(update_fields=['status'])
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

    register_events(scheduler)
    scheduler.start()
