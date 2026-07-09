
import requests
from django.core.exceptions import ValidationError
from decouple import config
from decimal import Decimal 


def verify_sham_cash_payment(sender_address: str, transaction_id: int, created_at=None) -> dict:
    url = "https://api.shamcash-api.com/v1/transactions"
    headers = {
        "Authorization": f"Bearer {config('SHAM_CASH_API_KEY')}",
        "Accept": "application/json",
    }
    params = {
        "account_id": config("SHAM_CASH_ACCOUNT_ID"),
        "limit": 50,
    }
    if created_at:
        params["start_at"] = created_at.strftime("%Y-%m-%d")

    try:
        response = requests.get(url, headers=headers, params=params, timeout=10)
        response.raise_for_status()
        payload = response.json()

        if payload.get("status") != "success":
            raise ValidationError({
                "sham_cash": payload.get("message", "ShamCash request failed.")
            })

        transactions = (payload.get("data") or {}).get("transactions") or []

        for tx in transactions:
            if (
                tx.get("transaction_id") == transaction_id
                and tx.get("sender_address") == sender_address
            ):
                return tx

        raise ValidationError({
            "payment": "No ShamCash transaction found with this ID and sender address."
        })

    except requests.RequestException as e:
        raise ValidationError({"sham_cash": f"Could not connect to ShamCash: {str(e)}"})

def convert_to_usd(amount, currency_code: str) -> Decimal:
    from currency.methods import exchange_currency
    code = currency_code.upper()
    amount = Decimal(str(amount))
    if code == "USD":
        return amount
    rate = Decimal(str(exchange_currency(code.lower(), "usd")))
    return amount * rate