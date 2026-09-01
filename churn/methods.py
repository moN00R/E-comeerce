import threading
from datetime import timedelta
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils import timezone
from common.code_generation import generate_code
from notification.methods import default_translated_push_notifications
from churn.models import ChurnPrediction
from churn.scoring import score_customer


User = get_user_model()

ADMIN_ALERT_COOLDOWN = timedelta(days=7)

ACTION_LABELS_EN = {
    ChurnPrediction.ACTION_NONE: 'No action needed',
    ChurnPrediction.ACTION_REMIND: 'Send a reminder',
    ChurnPrediction.ACTION_GIFT: 'Send a gift',
}
ACTION_LABELS_AR = {
    ChurnPrediction.ACTION_NONE: 'لا حاجة لإجراء',
    ChurnPrediction.ACTION_REMIND: 'إرسال تذكير',
    ChurnPrediction.ACTION_GIFT: 'إرسال هدية',
}


def get_display_name(user) -> str:
    profile = getattr(user, 'user_profile', None)
    if profile is not None:
        full_name = f'{profile.first_name} {profile.last_name}'.strip()
        if full_name:
            return full_name
    return user.email or str(user.phone_number)


def get_scan_queryset():
    return (
        User.objects
        .filter(is_customer=True, is_active=True, deleted__isnull=True, orders__isnull=False)
        .distinct()
        .select_related('user_profile', 'cart')
    )


def _should_alert_admins(prediction: ChurnPrediction, now) -> bool:
    if prediction.last_alerted_at is None:
        return True
    return now - prediction.last_alerted_at >= ADMIN_ALERT_COOLDOWN


def _send_admin_alert(prediction: ChurnPrediction):
    user = prediction.user
    display_name = get_display_name(user)
    risk_pct = round(prediction.risk_score * 100)

    default_translated_push_notifications(
        users=list(User.objects.filter(is_admin=True, deleted__isnull=True)),
        save=True,
        data={
            'title_en': 'Customer at risk of churn',
            'title_ar': 'عميل معرض لخطر المغادرة',
            'body_en': (
                f'{display_name} is at {risk_pct}% risk of churning. '
                f'Suggested action: {ACTION_LABELS_EN[prediction.suggested_action]}.'
            ),
            'body_ar': (
                f'{display_name} معرض لخطر المغادرة بنسبة {risk_pct}%. '
                f'الإجراء المقترح: {ACTION_LABELS_AR[prediction.suggested_action]}.'
            ),
        },
    )


def run_churn_scan() -> dict:
    now = timezone.now()
    scored = 0
    alerted = 0

    for user in get_scan_queryset():
        result = score_customer(user, as_of=now)

        prediction, _ = ChurnPrediction.objects.update_or_create(
            user=user,
            defaults={
                'risk_score': result.risk_score,
                'risk_band': result.risk_band,
                'suggested_action': result.suggested_action,
                'scored_with': result.scored_with,
                'features_snapshot': result.features_snapshot,
                'computed_at': now,
            },
        )
        scored += 1

        if prediction.risk_band == ChurnPrediction.RISK_HIGH and _should_alert_admins(prediction, now):
            _send_admin_alert(prediction)
            prediction.last_alerted_at = now
            prediction.save(update_fields=['last_alerted_at'])
            alerted += 1

    return {'scored': scored, 'alerted': alerted}


def _send_email(subject, template, context, to_email):
    def _send():
        send_mail(
            subject=subject,
            html_message=render_to_string(template, context),
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[to_email],
            message='',
        )
    threading.Thread(target=_send).start()


def send_reminder_action(prediction: ChurnPrediction, admin_user):
    user = prediction.user
    display_name = get_display_name(user)
    recency_days = round(prediction.features_snapshot.get('recency_days', 0))

    if user.email:
        _send_email(
            subject="We miss you!",
            template='churn_reminder_email.html',
            context={'display_name': display_name, 'recency_days': recency_days},
            to_email=user.email,
        )

    default_translated_push_notifications(
        users=[user],
        save=True,
        data={
            'title_en': 'We miss you!',
            'title_ar': 'اشتقنا لك!',
            'body_en': "It's been a while — come see what's new and pick up where you left off.",
            'body_ar': 'مضى وقت طويل - تعال وشاهد كل ما هو جديد.',
        },
    )

    prediction.admin_action_status = ChurnPrediction.STATUS_REMINDER_SENT
    prediction.action_taken_by = admin_user
    prediction.action_taken_at = timezone.now()
    prediction.save(update_fields=['admin_action_status', 'action_taken_by', 'action_taken_at'])
    return prediction


def send_gift_action(prediction: ChurnPrediction, admin_user, note: str = None):
    user = prediction.user
    display_name = get_display_name(user)
    gift_code = generate_code(8)

    if user.email:
        _send_email(
            subject='A gift for you 🎁',
            template='churn_gift_email.html',
            context={'display_name': display_name, 'gift_code': gift_code},
            to_email=user.email,
        )

    default_translated_push_notifications(
        users=[user],
        save=True,
        data={
            'title_en': 'A gift for you',
            'title_ar': 'هدية لك',
            'body_en': f'We value having you as a customer — here is a gift code just for you: {gift_code}.',
            'body_ar': f'نحن نقدر وجودك كعميل - إليك رمز هدية خاص بك: {gift_code}.',
        },
    )

    prediction.admin_action_status = ChurnPrediction.STATUS_GIFT_SENT
    prediction.action_taken_by = admin_user
    prediction.action_taken_at = timezone.now()
    prediction.action_note = note
    prediction.gift_code = gift_code
    prediction.save(update_fields=[
        'admin_action_status', 'action_taken_by', 'action_taken_at', 'action_note', 'gift_code',
    ])
    return prediction


def dismiss_action(prediction: ChurnPrediction, admin_user, note: str = None):
    prediction.admin_action_status = ChurnPrediction.STATUS_DISMISSED
    prediction.action_taken_by = admin_user
    prediction.action_taken_at = timezone.now()
    prediction.action_note = note
    prediction.save(update_fields=['admin_action_status', 'action_taken_by', 'action_taken_at', 'action_note'])
    return prediction
