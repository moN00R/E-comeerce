from modeltranslation.translator import register, TranslationOptions
import simple_history
from category.models import Category


@register(Category)
class CategoryTranslationOptions(TranslationOptions):
    fields = (
        'name',
        'description',
    )
simple_history.register(Category)
