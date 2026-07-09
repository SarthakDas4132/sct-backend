# Inventory Billing Service

Production-ready FastAPI backend for inventory, customers, billing, invoice PDFs, QR profile tracking, warranties, service records, and dashboard reporting.

## Tech Stack

- FastAPI with Swagger/OpenAPI documentation
- PostgreSQL with SQLAlchemy ORM
- Alembic migrations
- Pydantic v2 validation and response models
- ReportLab PDF invoice generation
- qrcode for QR profile links

## Project Structure

```text
app/
├── core/          # settings, database, exceptions
├── models/        # SQLAlchemy ORM models
├── routers/       # HTTP endpoints
├── schemas/       # Pydantic request/response models
├── services/      # business logic and transactions
├── utils/         # QR and stock helpers
└── main.py        # FastAPI application
alembic/
└── versions/      # database migrations
```

## Setup

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Update `DATABASE_URL` in `.env` for your PostgreSQL database.

## Database

Run migrations:

```bash
alembic upgrade head
```

The app intentionally uses Alembic for schema creation instead of calling `create_all()` at startup.

## Run

```bash
uvicorn app.main:app --reload
```

Open Swagger docs at:

```text
http://localhost:8000/docs
```

## Core Workflow

1. Create a customer with `POST /customers`.
2. Create products with `POST /products`.
3. Add stock with `POST /stock/add`.
4. Create a bill with `POST /bills`.
5. Stock is validated and deducted inside a database transaction.
6. Warranty records are created automatically for purchased products.
7. Download invoice PDF from `GET /bills/{bill_id}/invoice`.
8. Scan the invoice QR to open `/customers/{customer_id}/profile`.

## API Summary

### Customers

- `POST /customers`
- `GET /customers`
- `GET /customers/{customer_id}`
- `PUT /customers/{customer_id}`
- `GET /customers/search?mobile=...`
- `GET /customers/{customer_id}/profile`

### Products

- `POST /products`
- `GET /products`
- `GET /products/{product_id}`
- `PUT /products/{product_id}`
- `DELETE /products/{product_id}`

### Stock

- `POST /stock/add`
- `GET /stock/low`

### Bills

- `POST /bills`
- `GET /bills`
- `GET /bills/{bill_id}`
- `GET /bills/{bill_id}/invoice`

### Warranty

- `GET /customers/{customer_id}/warranties`

### Service

- `POST /services`
- `GET /customers/{customer_id}/services`

### Dashboard

- `GET /dashboard/summary`

## Example Bill Payload

```json
{
  "customer_id": 1,
  "items": [
    {
      "product_id": 1,
      "qty": 2
    },
    {
      "product_id": 2,
      "qty": 1
    }
  ]
}
```

## Environment Variables

- `APP_NAME`
- `DEBUG`
- `DATABASE_URL`
- `DATABASE_ECHO`
- `CORS_ORIGINS`
- `LOW_STOCK_THRESHOLD`
- `COMPANY_NAME`
- `COMPANY_ADDRESS`
- `COMPANY_PHONE`
- `COMPANY_EMAIL`
- `PUBLIC_BASE_URL`
- `DEFAULT_WARRANTY_MONTHS`
