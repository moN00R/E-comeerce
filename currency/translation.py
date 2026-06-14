from modeltranslation.translator import register, TranslationOptions
import simple_history
from currency.models import Currency


@register(Currency)
class CurrencyTranslationOptions(TranslationOptions):
    fields = (
        'name', 
        'symbol',
    )
simple_history.register(Currency)
