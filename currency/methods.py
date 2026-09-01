import requests
from currency.models import Currency

# Syria redenominated its currency, dropping two zeros (e.g. old 50,000 SYP
# == new 500 SYP). The app stores every amount in the NEW scale, but the
# third-party rate API below was never updated for the redenomination and
# still quotes SYP on the OLD scale (~13000 SYP/USD instead of ~130). Every
# rate touching SYP has to be rescaled by this factor before it's usable
# against amounts stored in the app.
OLD_TO_NEW_SYP_FACTOR = 100


def get_primary_currency():
    for currency in Currency.objects.all():
        if currency.is_primary:
            return currency
    return None


def get_primary_currency_id():
    primary_currency = get_primary_currency()
    return getattr(primary_currency, 'id', None)


def exchange_currency(from_currency, to_currency):
    from_code = from_currency.lower()
    to_code = to_currency.lower()

    exchange_rate = requests.get(
        f"https://fxapi.app/api/{from_code}/{to_code}.json"
    ).json()
    rate = exchange_rate['rate']

    # The API's rate is priced against the OLD SYP scale on whichever side
    # of the pair is SYP; rescale it so callers can apply it directly to
    # NEW-scale amounts without knowing about the redenomination.
    if from_code == 'syp':
        rate *= OLD_TO_NEW_SYP_FACTOR
    if to_code == 'syp':
        rate /= OLD_TO_NEW_SYP_FACTOR

    # The */ 100 rescale above introduces float noise (e.g. 11059.6 / 100 ==
    # 110.59599999999999), and that noise otherwise flows straight into every
    # conversion downstream. Round to the same precision Currency.exchange_rate
    # is stored at, so callers always get a clean number.
    return round(rate, 6)
