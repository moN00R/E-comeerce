from currency.models import Currency


def get_primary_currency():
    for currency in Currency.objects.all():
        if currency.is_primary:
            return currency
    return None


def get_primary_currency_id():
    primary_currency = get_primary_currency()
    return getattr(primary_currency, 'id', None)
