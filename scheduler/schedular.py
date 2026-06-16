from django.utils import timezone
from apscheduler.schedulers.background import BackgroundScheduler
from django_apscheduler.jobstores import register_events, register_job
from currency.methods import exchange_currency
from currency.models import Currency
from banner.models import Banner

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

def start():
    scheduler = BackgroundScheduler()

    @register_job(scheduler, "interval", minutes=1)
    def banner_expired_job():
        deactivate_expired_banners()

    @register_job(scheduler, "interval", hours=24)
    def exchange_rate():
        get_exchange_for_currency()

    register_events(scheduler)
    print('here')
    scheduler.start()
