from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field, field_serializer


class PaymentEventItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    event_type: str
    received_at: datetime = Field(description="UTC timestamp when the webhook was stored")

    @field_serializer("received_at")
    def serialize_received_at(self, v: datetime) -> str:
        if v.tzinfo is None:
            v = v.replace(tzinfo=timezone.utc)
        return v.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


class WebhookAcceptedResponse(BaseModel):
    status: str = "accepted"
    event_id: str
    payment_id: str


class WebhookDuplicateResponse(BaseModel):
    status: str = "duplicate"
    event_id: str
    message: str = "Event was already processed (idempotent)."
