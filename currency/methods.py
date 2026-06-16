import requests
from currency.models import Currency


def get_primary_currency():
    for currency in Currency.objects.all():
        if currency.is_primary:
            return currency
    return None


def get_primary_currency_id():
    primary_currency = get_primary_currency()
    return getattr(primary_currency, 'id', None)


def exchange_currency(from_currency, to_currency):
    exchange_rate = requests.get(
        f"https://fxapi.app/api/{from_currency.lower()}/{to_currency.lower()}.json"
    ).json()
    
    return exchange_rate['rate']
