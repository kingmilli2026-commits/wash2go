import hashlib
import hmac
import json
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode
from urllib.request import Request, urlopen

from flask import current_app


API_BASE_URL = "https://api.paystack.co"


class PaystackError(Exception):
    def __init__(self, message, *, code="provider_error", retryable=False):
        super().__init__(message)
        self.code = code
        self.retryable = retryable


def _request(path, *, method="GET", payload=None, query=None):
    secret_key = current_app.config.get("PAYSTACK_API_SECRET_KEY")
    if not secret_key:
        raise PaystackError(
            "PAYSTACK_API_SECRET_KEY is not configured.",
            code="configuration",
        )

    url = f"{API_BASE_URL}{path}"
    if query:
        url = f"{url}?{urlencode(query)}"
    body = json.dumps(payload).encode("utf-8") if payload is not None else None
    api_request = Request(
        url,
        data=body,
        headers={
            "Authorization": f"Bearer {secret_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "Wash2Go-Payments/1.0",
        },
        method=method,
    )
    try:
        with urlopen(api_request, timeout=20) as response:
            response_body = response.read().decode("utf-8")
    except HTTPError as error:
        try:
            error_body = json.loads(error.read().decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            error_body = {}
        message = (
            error_body.get("message")
            if isinstance(error_body, dict)
            else None
        )
        message = message if isinstance(message, str) else "Paystack API request failed."
        retryable = error.code >= 500 or error.code == 429
        code = "insufficient_balance" if "insufficient" in message.lower() else "provider_error"
        raise PaystackError(message, code=code, retryable=retryable) from error
    except (URLError, TimeoutError, OSError) as error:
        raise PaystackError(
            "Could not connect to Paystack.",
            code="network",
            retryable=True,
        ) from error

    try:
        result = json.loads(response_body)
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        raise PaystackError(
            "Paystack returned an invalid response.",
            code="invalid_response",
        ) from error
    if not isinstance(result, dict) or result.get("status") is not True:
        message = result.get("message") if isinstance(result, dict) else None
        message = message if isinstance(message, str) else "Paystack API request failed."
        code = "insufficient_balance" if "insufficient" in message.lower() else "provider_error"
        raise PaystackError(message, code=code)
    return result.get("data")


def _data_object(result, label):
    if not isinstance(result, dict):
        raise PaystackError(f"Paystack returned an invalid {label} response.")
    return result


def initialize_transaction(*, email, amount_kobo, reference, callback_url, booking_id):
    data = _data_object(
        _request(
            "/transaction/initialize",
            method="POST",
            payload={
                "email": email,
                "amount": amount_kobo,
                "currency": "NGN",
                "reference": reference,
                "callback_url": callback_url,
                "metadata": {"booking_id": booking_id},
            },
        ),
        "transaction initialization",
    )
    authorization_url = data.get("authorization_url")
    if not isinstance(authorization_url, str) or not authorization_url.startswith(
        "https://checkout.paystack.com/"
    ):
        raise PaystackError("Paystack returned an invalid checkout URL.")
    return authorization_url


def verify_transaction(reference):
    return _data_object(
        _request(f"/transaction/verify/{quote(reference, safe='')}"),
        "transaction verification",
    )


def list_banks():
    banks = _request(
        "/bank",
        query={"currency": "NGN", "type": "nuban", "perPage": 200},
    )
    if not isinstance(banks, list):
        raise PaystackError("Paystack returned an invalid bank list.")
    return [
        bank
        for bank in banks
        if isinstance(bank, dict)
        and isinstance(bank.get("name"), str)
        and isinstance(bank.get("code"), str)
    ]


def resolve_account(account_number, bank_code):
    return _data_object(
        _request(
            "/bank/resolve",
            query={
                "account_number": account_number,
                "bank_code": bank_code,
            },
        ),
        "account resolution",
    )


def create_transfer_recipient(*, name, account_number, bank_code, email):
    return _data_object(
        _request(
            "/transferrecipient",
            method="POST",
            payload={
                "type": "nuban",
                "name": name,
                "account_number": account_number,
                "bank_code": bank_code,
                "currency": "NGN",
                "email": email,
            },
        ),
        "recipient creation",
    )


def get_balance():
    balances = _request("/balance", query={"currency": "NGN"})
    if not isinstance(balances, list):
        raise PaystackError("Paystack returned an invalid balance response.")
    for balance in balances:
        if isinstance(balance, dict) and balance.get("currency") == "NGN":
            return balance.get("balance")
    return 0


def initiate_transfer(*, amount_kobo, recipient_code, reference, reason):
    return _data_object(
        _request(
            "/transfer",
            method="POST",
            payload={
                "source": "balance",
                "amount": amount_kobo,
                "recipient": recipient_code,
                "reference": reference,
                "reason": reason[:100],
                "currency": "NGN",
            },
        ),
        "transfer initialization",
    )


def verify_transfer(reference):
    return _data_object(
        _request(f"/transfer/verify/{quote(reference, safe='')}"),
        "transfer verification",
    )


def initiate_refund(*, transaction_id, amount_kobo, reason):
    payload = {
        "transaction": transaction_id,
        "amount": amount_kobo,
        "currency": "NGN",
        "customer_note": reason[:255],
        "merchant_note": reason[:255],
    }
    return _data_object(
        _request("/refund", method="POST", payload=payload),
        "refund initialization",
    )


def verify_webhook_signature(payload, signature):
    secret_key = current_app.config.get("PAYSTACK_API_SECRET_KEY")
    if not secret_key:
        raise PaystackError(
            "PAYSTACK_API_SECRET_KEY is not configured.",
            code="configuration",
        )
    if not signature:
        return False
    expected = hmac.new(
        secret_key.encode("utf-8"),
        payload,
        hashlib.sha512,
    ).hexdigest()
    return hmac.compare_digest(expected, signature)
