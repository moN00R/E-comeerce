from modeltranslation.translator import register, TranslationOptions
import simple_history
from payment.models import PaymentMethod


@register(PaymentMethod)
class PaymentMethodTranslationOptions(TranslationOptions):
    fields = (
        'name',
        'description',
        'bank_details',
    )

simple_history.register(PaymentMethod)
