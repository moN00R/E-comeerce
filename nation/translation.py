from modeltranslation.translator import register, TranslationOptions
import simple_history
from nation.models import Country, City


@register(Country)
class CountryTranslationOptions(TranslationOptions):
    fields = (
        'name',
    )
simple_history.register(Country)


@register(City)
class CityTranslationOptions(TranslationOptions):
    fields = (
        'name',
    )
simple_history.register(City)
