from modeltranslation.translator import register, TranslationOptions
import simple_history
from attribute.models import Attribute


@register(Attribute)
class AttributeTranslationOptions(TranslationOptions):
    fields = (
        'name',
    )

simple_history.register(Attribute)
