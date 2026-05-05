from __future__ import annotations

from typing import Optional, Tuple

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import PaymentWebhookEvent, utcnow
from app.services.parser import parse_webhook_payload


def store_webhook_event(db: Session, raw_payload: dict) -> Tuple[Optional[PaymentWebhookEvent], bool, str]:
    """
    Persists webhook. Returns (row, is_duplicate, event_id).
    """
    event_id, payment_id, event_type, provider = parse_webhook_payload(raw_payload)
    row = PaymentWebhookEvent(
        event_id=event_id,
        payment_id=payment_id,
        event_type=event_type,
        provider=provider,
        raw_payload=raw_payload,
        received_at=utcnow(),
    )
    db.add(row)
    try:
        db.commit()
        db.refresh(row)
        return row, False, event_id
    except IntegrityError:
        db.rollback()
        return None, True, event_id


def list_events_for_payment(db: Session, payment_id: str) -> list[PaymentWebhookEvent]:
    return (
        db.query(PaymentWebhookEvent)
        .filter(PaymentWebhookEvent.payment_id == payment_id)
        .order_by(PaymentWebhookEvent.received_at.asc())
        .all()
    )
