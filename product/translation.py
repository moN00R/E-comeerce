from modeltranslation.translator import register, TranslationOptions
import simple_history
from product.models import Product


@register(Product)
class ProductTranslationOptions(TranslationOptions):
    fields = (
        'name',
        'description',
    )
simple_history.register(Product)
