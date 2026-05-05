# Payment webhook system

Minimal, secure webhook listener for mocked **Razorpay** and **PayPal** payment status updates: validates an HMAC signature, deduplicates by `event_id`, stores the full JSON in **PostgreSQL**, and exposes a read API per `payment_id`.

## Stack

- **FastAPI** + **Uvicorn**
- **PostgreSQL** (SQLAlchemy + JSONB)
- **PgAdmin** (via Docker Compose) for browsing the database

## Quick start (Docker)

1. Clone the repository and from the project root run:

```bash
docker compose up --build
```

2. Services:

| Service    | URL / port |
|-----------|------------|
| API       | http://localhost:8000 |
| PostgreSQL | localhost:5432 (user `webhook`, password `webhook`, database `webhook_db`) |
| PgAdmin   | http://localhost:5050 — email `admin@local.test`, password `admin` |

3. **Register Postgres in PgAdmin** (PgAdmin runs in the same Compose network as Postgres)

   - Add New Server → **General** → Name: `webhook` (any name).
   - **Connection** → **Host name/address**: `postgres` → **Port**: `5432` → **Username**: `webhook` → **Password**: `webhook` → **Maintenance database**: `webhook_db`.

4. **Compute the webhook signature** (must match the **exact** raw JSON bytes you POST):

```bash
python3.12 scripts/compute_signature.py mock_payloads/payment_authorized.json
```

5. **Send the webhook** (replace `YOUR_HEX` with the printed signature):

```bash
SIG=$(python3.12 scripts/compute_signature.py mock_payloads/payment_authorized.json)
curl -sS -X POST "http://localhost:8000/webhook/payments" \
  -H "Content-Type: application/json" \
  -H "X-Razorpay-Signature: $SIG" \
  --data-binary "@mock_payloads/payment_authorized.json"
```

Note: the assignment sample used `TEST_SIGNATURE`; this implementation applies the stated rule: **HMAC-SHA256 hex** of the raw body with secret `test_secret`.

6. **Fetch events** for a payment:

```bash
curl -sS "http://localhost:8000/payments/pay_014/events"
```

## Local run (without Docker for the API)

1. Start only PostgreSQL (or use an existing instance):

```bash
docker compose up -d postgres
```

2. Create a virtualenv, install dependencies, set `DATABASE_URL`, run migrations implicitly on startup (`create_all`):

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=postgresql://webhook:webhook@localhost:5432/webhook_db
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Copy `.env.example` to `.env` and adjust variables if you prefer file-based config.

## Project layout

- `app/` — FastAPI application, DB models, signature and payload parsing.
- `mock_payloads/` — Sample Razorpay-style JSON (and one PayPal-style sample).
- `scripts/compute_signature.py` — Helper to print a valid `X-Razorpay-Signature` / `X-PayPal-Signature` value for a file.
- `DOCS.md` — API documentation.

## OpenAPI

Interactive docs: http://localhost:8000/docs
