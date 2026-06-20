import requests
from django.contrib.auth.hashers import make_password
from django.utils import timezone
from decouple import config
from common.code_generation import generate_code
from users.models import User


def generate_phone_number_verification_code():
    if config('PHONE_NUMBER_VERIFICATION_CODE_ALWAYS_123456', cast=bool):
        return '123456'
    return generate_code(6)


def send_verification_code_phone_number_message_from_whatsapp(phone_number, message):
    url = f"https://api.ultramsg.com/{config('ULTRAMSG_INSTANCE_ID')}/messages/chat"

    payload = {
        "token": config('ULTRAMSG_TOKEN'),
        "to": str(phone_number),
        "body": message
    }

    response = requests.post(url, data=payload)

    return response.json()


def send_verification_code_phone_number_message_to_user(user: User):
    code = generate_phone_number_verification_code()
    user.phone_number_code = make_password(code)
    user.phone_number_code_time = timezone.now()
    user.phone_number_code_is_valid = True
    user.save()
    if not config('PHONE_NUMBER_VERIFICATION_CODE_ALWAYS_123456', cast=bool):
        send_verification_code_phone_number_message_from_whatsapp(user.phone_number, f"Your verification code is: {code}")


def check_verification_code_phone_number(to_phone_number, code):
    pass

def check_verification_code_phone_number_to_user(user: User, code):
    pass
