from __future__ import annotations

import json
from typing import Dict, List, Optional, Union

from typing_extensions import Annotated

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db, init_db
from app.schemas import PaymentEventItem, WebhookAcceptedResponse, WebhookDuplicateResponse
from app.services.signature import signature_valid
from app.services.webhook_service import list_events_for_payment, store_webhook_event

app = FastAPI(title="Payment Webhook System", version="1.0.0")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


def _extract_signature_header(request: Request, settings) -> Optional[str]:
    raz = request.headers.get(settings.signature_header_razorpay)
    if raz:
        return raz
    return request.headers.get(settings.signature_header_paypal)


@app.post(
    "/webhook/payments",
    response_model=Union[WebhookAcceptedResponse, WebhookDuplicateResponse],
    responses={400: {"description": "Invalid JSON"}, 403: {"description": "Invalid or missing signature"}},
)
async def receive_payment_webhook(request: Request, db: Annotated[Session, Depends(get_db)]) -> Response:
    settings = get_settings()
    raw_body = await request.body()

    try:
        payload = json.loads(raw_body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise HTTPException(status_code=400, detail="Invalid JSON body.")

    if not isinstance(payload, dict):
        raise HTTPException(status_code=400, detail="JSON root must be an object.")

    provided = _extract_signature_header(request, settings)
    if not signature_valid(settings.webhook_shared_secret, raw_body, provided):
        raise HTTPException(
            status_code=403,
            detail="Missing or invalid webhook signature. "
            f"Send HMAC-SHA256 hex of raw body using header {settings.signature_header_razorpay} "
            f"or {settings.signature_header_paypal}.",
        )

    try:
        _row, is_dup, event_id = store_webhook_event(db, payload)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e

    if is_dup:
        return JSONResponse(
            status_code=200,
            content=WebhookDuplicateResponse(event_id=event_id).model_dump(mode="json"),
        )

    assert _row is not None
    return JSONResponse(
        status_code=201,
        content=WebhookAcceptedResponse(
            event_id=_row.event_id,
            payment_id=_row.payment_id,
        ).model_dump(mode="json"),
    )


@app.get("/payments/{payment_id}/events", response_model=List[PaymentEventItem])
def get_payment_events(
    payment_id: str,
    db: Annotated[Session, Depends(get_db)],
) -> List[PaymentEventItem]:
    rows = list_events_for_payment(db, payment_id)
    return [PaymentEventItem(event_type=r.event_type, received_at=r.received_at) for r in rows]


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}
