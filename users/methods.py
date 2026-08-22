from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import Permission
from django.utils import timezone
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from common.code_generation import generate_code
from translation.methods import get_languages_codes, get_default_language_code
from users.models import User


def save_user(user: User, save: bool):
    if save:
        user.save()


def staff_status(user: User):
     return {
        'status_as_staff': user.status_as_staff,
        'staff_type': user.staff_type,
        'rejection_message':user.rejection_message
     }


def get_tokens(user: User, save: bool = False):
    user.last_refresh = timezone.now()
    save_user(user, save)
    refresh = TokenObtainPairSerializer.get_token(user)
    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }


def login(user: User, save: bool = False):
    user.first_login = user.first_login if user.first_login else timezone.now()
    user.last_login = timezone.now()
    tokens = get_tokens(user, False)
    save_user(user, True)
    return tokens


def verify(user: User, save: bool = False):
    reset_password_code = generate_code(20)
    user.reset_password_code = make_password(reset_password_code)
    user.reset_password_code_time = timezone.now()
    user.reset_password_code_is_valid = True
    save_user(user, save)
    return {
        'reset_password_code': reset_password_code,
    }


def verify_email(user: User, save: bool = False):
    tokens = login(user, False)
    reset_password_code = verify(user, False)
    user.email_code_is_valid = False
    user.email_verified = True
    save_user(user, save)
    return {
        **tokens, 
        **reset_password_code,
    }


def verify_phone_number(user: User, request, save: bool = False):
    # Everyone gets logged in as soon as their phone number is verified — for
    # a new shop owner this is only an interim session, just enough to
    # authenticate the document-upload step. It does NOT mean they're an
    # accepted staff member yet: that still requires status_as_staff ==
    # STATUS_AS_STAFF_ACCEPTED, which is checked separately wherever "fully
    # active staff" is actually required (e.g. shop creation).
    tokens = login(user, False)

    user.phone_number_verified = True
    user.phone_number_code_is_valid = False
    save_user(user, True)
    return {
        **tokens,
    }


def get_user_language_code(user: User):
    return user.language_code if user.language_code in get_languages_codes() else get_default_language_code()


def notify_staff_status_changed(user: User):
    from notification.methods import default_translated_push_notifications

    if user.status_as_staff == User.STATUS_AS_STAFF_ACCEPTED:
        title_en, title_ar = 'Account approved', 'تمت الموافقة على حسابك'
        body_en = 'Your staff account has been approved. You can now log in and get started.'
        body_ar = 'تمت الموافقة على حسابك. يمكنك الآن تسجيل الدخول والبدء.'
    elif user.status_as_staff == User.STATUS_AS_STAFF_REJECTED:
        title_en, title_ar = 'Account rejected', 'تم رفض حسابك'
        body_en = 'Your staff account application was rejected.'
        body_ar = 'تم رفض طلب حسابك.'
        if user.rejection_message:
            body_en += f' Reason: {user.rejection_message}'
            body_ar += f' السبب: {user.rejection_message}'
    else:
        return

    default_translated_push_notifications(
        users=[user],
        save=True,
        data={
            'title_en': title_en,
            'title_ar': title_ar,
            'body_en': body_en,
            'body_ar': body_ar,
        },
    )


def get_permission_full_name(permission: Permission):
        return f'{permission.content_type.app_label}.{permission.codename}'
