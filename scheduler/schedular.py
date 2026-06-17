from django.utils import timezone
from apscheduler.schedulers.background import BackgroundScheduler
from django_apscheduler.jobstores import register_events, register_job


def deactivate_expired_banners():
    from banner.models import Banner

    now = timezone.now()
    expired = Banner.objects.filter(is_active=True, expired_at__lte=now)
    count = expired.update(is_active=False)
    if count:
        print(f"Deactivated {count} expired banner(s).")


def start():
    scheduler = BackgroundScheduler()

    @register_job(scheduler, "interval", minutes=1)
    def banner_expired_job():
        deactivate_expired_banners()

    register_events(scheduler)
    scheduler.start()
