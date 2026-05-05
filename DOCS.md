# API documentation — payment webhook system

Base URL (local Docker): `http://localhost:8000`

All timestamps returned by the API are **UTC**, formatted as `YYYY-MM-DDTHH:MM:SSZ`.

---

## POST `/webhook/payments`

Accepts a JSON webhook body in **Razorpay** or **PayPal** mock shape. Validates authenticity using a **shared secret** and **HMAC-SHA256** over the **raw request body** (bytes as received, before JSON re-serialization).

### Headers

| Header | Required | Description |
|--------|----------|-------------|
| `Content-Type` | Recommended | `application/json` |
| `X-Razorpay-Signature` | One of the signature headers | Hex-encoded HMAC-SHA256(`secret`, `raw_body`). Used for Razorpay-style payloads. |
| `X-PayPal-Signature` | Alternative | Same HMAC algorithm; use for PayPal-style mocks. |

If both signature headers are present, **`X-Razorpay-Signature` is checked first**; it must match when present.

### Signature algorithm

- Secret: configurable; default `test_secret` (env: `WEBHOOK_SHARED_SECRET`).
- `expected_signature = HMAC_SHA256(key=secret, message=raw_body).hexdigest()` (lowercase hex).
- Request is rejected if no valid signature header matches.

### Razorpay mock shape

- `id` — webhook event id (**idempotency key**).
- `event` — e.g. `payment.authorized` (stored normalized as `payment_authorized`).
- `payload.payment.entity.id` — **payment_id**.

### PayPal mock shape

- `id` — webhook / transmission id (**idempotency key**).
- `event_type` — e.g. `PAYMENT.CAPTURE.COMPLETED` (normalized to lowercase with `.` → `_`).
- `resource.id` or `resource.invoice_id` — **payment_id**.

### Responses

| Status | Meaning |
|--------|---------|
| `201` | Event stored. Body: `{ "status": "accepted", "event_id": "...", "payment_id": "..." }`. |
| `200` | Duplicate `event_id` (idempotent no-op). Body: `{ "status": "duplicate", "event_id": "...", "message": "..." }`. |
| `400` | Body is not valid JSON or root is not a JSON object. |
| `403` | Missing or incorrect signature. |
| `422` | JSON OK but required fields missing / unknown payload shape. |

### Example (Razorpay)

```bash
SIG=$(python3.12 scripts/compute_signature.py mock_payloads/payment_authorized.json)
curl -X POST "http://localhost:8000/webhook/payments" \
  -H "Content-Type: application/json" \
  -H "X-Razorpay-Signature: $SIG" \
  --data-binary "@mock_payloads/payment_authorized.json"
```

### Example (PayPal mock)

```bash
SIG=$(python3.12 scripts/compute_signature.py mock_payloads/paypal_capture_completed.json)
curl -X POST "http://localhost:8000/webhook/payments" \
  -H "Content-Type: application/json" \
  -H "X-PayPal-Signature: $SIG" \
  --data-binary "@mock_payloads/paypal_capture_completed.json"
```

---

## GET `/payments/{payment_id}/events`

Returns all stored webhook events for the given **payment_id**, sorted by **`received_at`** ascending (oldest first).

### Response

JSON array of objects:

```json
[
  {
    "event_type": "payment_authorized",
    "received_at": "2025-07-08T12:00:00Z"
  }
]
```

- `event_type` — Normalized name (e.g. Razorpay `payment.captured` → `payment_captured`).
- `received_at` — Server time when the event was persisted (not the provider’s `created_at`).

### Example

```bash
curl "http://localhost:8000/payments/pay_014/events"
```

---

## GET `/health`

Returns `{ "status": "ok" }` for load balancers and Compose health checks.

---

## Data model (PostgreSQL)

Table **`payment_webhook_events`** (visible in PgAdmin):

| Column | Type | Notes |
|--------|------|--------|
| `id` | serial | Surrogate primary key. |
| `event_id` | varchar | Unique — enforces idempotency. |
| `payment_id` | varchar | Indexed with `received_at` for listing. |
| `event_type` | varchar | Normalized event name. |
| `provider` | varchar | `razorpay` or `paypal`. |
| `raw_payload` | jsonb | Full original JSON. |
| `received_at` | timestamptz | Insert time (UTC). |

---

## Configuration (environment)

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql://webhook:webhook@localhost:5432/webhook_db` | SQLAlchemy URL. |
| `WEBHOOK_SHARED_SECRET` | `test_secret` | HMAC secret for simulated signatures. |
