from __future__ import annotations

from typing import Any, Literal

Provider = Literal["razorpay", "paypal"]


def _normalize_event_type(raw: str) -> str:
    return raw.replace(".", "_").lower()


def parse_webhook_payload(body: dict[str, Any]) -> tuple[str, str, str, Provider]:
    """
    Returns (event_id, payment_id, event_type_normalized, provider).
    Raises ValueError if required fields are missing.
    """
    if _is_razorpay_shape(body):
        return _parse_razorpay(body)
    if _is_paypal_shape(body):
        return _parse_paypal(body)
    raise ValueError("Unrecognized webhook payload shape (expected Razorpay or PayPal mock format).")


def _is_razorpay_shape(body: dict[str, Any]) -> bool:
    return isinstance(body.get("event"), str) and "payload" in body and isinstance(body.get("payload"), dict)


def _is_paypal_shape(body: dict[str, Any]) -> bool:
    et = body.get("event_type")
    return isinstance(et, str) and "resource" in body and isinstance(body.get("resource"), dict)


def _parse_razorpay(body: dict[str, Any]) -> tuple[str, str, str, Provider]:
    event_id = body.get("id")
    event_raw = body.get("event")
    payload = body.get("payload") or {}
    payment = (payload.get("payment") or {}).get("entity") or {}
    payment_id = payment.get("id")

    if not event_id or not isinstance(event_id, str):
        raise ValueError("Missing or invalid Razorpay event id.")
    if not event_raw or not isinstance(event_raw, str):
        raise ValueError("Missing or invalid Razorpay event type.")
    if not payment_id or not isinstance(payment_id, str):
        raise ValueError("Missing or invalid Razorpay payment id in payload.")

    return event_id, payment_id, _normalize_event_type(event_raw), "razorpay"


def _parse_paypal(body: dict[str, Any]) -> tuple[str, str, str, Provider]:
    event_id = body.get("id")
    event_raw = body.get("event_type")
    resource = body.get("resource") or {}

    if not event_id or not isinstance(event_id, str):
        raise ValueError("Missing or invalid PayPal webhook id.")
    if not event_raw or not isinstance(event_raw, str):
        raise ValueError("Missing or invalid PayPal event_type.")

    payment_id = resource.get("id") or resource.get("invoice_id")
    if not payment_id or not isinstance(payment_id, str):
        raise ValueError("Missing payment identifier in PayPal resource (id or invoice_id).")

    normalized = _normalize_event_type(event_raw)
    return event_id, payment_id, normalized, "paypal"
