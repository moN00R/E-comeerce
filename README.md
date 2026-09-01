# E-commerce Backend

A Django REST Framework backend for a multi-vendor e-commerce platform: shops/vendors, products, carts,
orders with delivery drivers, multiple payment methods (Cash, Bank, ShamCash, Stripe), push/email
notifications, and a machine-learning-backed customer churn prediction system.

## Tech stack

* **Python 3.12**, **Django**, **Django REST Framework**
* **MySQL** (via `mysqlclient`)
* **Redis** (optional, for caching — `django-redis`)
* **JWT auth** (`djangorestframework-simplejwt`) plus a custom header-based auth scheme
* **drf-spectacular** for OpenAPI schema / Swagger / Redoc
* **django-safedelete** (soft delete) + **django-simple-history** (audit trail) on most models
* **django-modeltranslation** for bilingual (English/Arabic) content
* **django-apscheduler** for recurring background jobs
* **fcm-django** (push notifications) and **Twilio** / **UltraMsg WhatsApp** (SMS/WhatsApp phone verification)
* **LightGBM** (optional) for the churn-prediction model, with a transparent rule-based fallback when no
  trained model is present

## Project structure

Each top-level directory is a self-contained Django app:

| App | Responsibility |
|---|---|
| `users`, `user_profile` | Accounts, roles (admin / staff / customer / driver), phone & email verification |
| `shop` | Vendor shops and their staff (`ShopEmployee`) |
| `category`, `attribute`, `product` | Product catalog, attributes/variants, favorites |
| `banner` | Promotional banners (with scheduled auto-expiry) |
| `cart` | Shopping cart + abandoned-cart reminder emails |
| `address`, `nation` | Customer addresses, countries/cities |
| `payment` | Payment methods: Cash, Bank, ShamCash, Stripe |
| `order` | Order lifecycle (pending → confirmed → picked up → on the way → delivered / cancelled), driver assignment |
| `transaction` | Payment/refund transaction ledger tied to orders |
| `currency` | Multi-currency support with live exchange-rate lookups |
| `feedback` | Product ratings/reviews |
| `churn` | ML-backed customer churn prediction and win-back actions (see below) |
| `system_info` | Public system settings: privacy policy / terms / about, and the shop's ShamCash receiving account |
| `notification` | Push notifications (FCM) |
| `content_type`, `translation`, `logger`, `backup`, `seeder`, `scheduler`, `test_app` | Framework/infrastructure support apps |

## Client apps & the `App-Type` header

The API is shared by four separate client apps, distinguished by a required `App-Type` header:

| App-Type | Client |
|---|---|
| `1` | Staff (shop-side app) |
| `2` | Customer (storefront app) |
| `3` | Admin (back-office) |
| `4` | Driver (delivery app) |

Most permission classes (`IsAdmin`, `IsStaff`, `IsCustomer`, `IsDriver`, ...) check both the user's role
flag **and** this header, so every authenticated request must send it.

## Getting started

Prerequisites:

* Git
* Python 3.12
* MySQL server
* Redis (only if `ACTIVATE_REDIS_CACHE=True`)
* Pipenv:
    ```
    pip install pipenv
    ```

Install dependencies:
```
pipenv install
```

Environment variables — copy `.env.example` to `.env` and fill it in:
```
cp .env.example .env
```

### Core settings

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Django secret key |
| `DEBUG` | `True`/`False` |
| `ALLOWED_HOSTS` | Comma-separated host list |
| `CORS_ALLOWED_ORIGINS` | Comma-separated allowed origins |
| `CSRF_TRUSTED_ORIGINS` | Comma-separated trusted origins |
| `DATABASE_ENGINE` / `DATABASE_HOST` / `DATABASE_PORT` / `DATABASE_USER` / `DATABASE_PASSWORD` / `DATABASE_NAME` | MySQL connection |
| `ACTIVATE_REDIS_CACHE`, `REDIS_KEY_PREFIX` | Redis cache (assumes Redis on `127.0.0.1:6379`) |
| `EMAIL_BACKEND` / `EMAIL_HOST` / `EMAIL_PORT` / `EMAIL_USE_TLS` / `EMAIL_HOST_USER` / `EMAIL_HOST_PASSWORD` | Outgoing email (used for cart/churn reminder & gift emails) |
| `ADMINS` | `name,email` pairs separated by `|`, e.g. `Admin,admin@example.com` |
| `REFRESH_TOKEN_LIFETIME` / `ACCESS_TOKEN_LIFETIME` | JSON, e.g. `{"days": 30}` |
| `EMAIL_VERIFICATION_CODE_ALWAYS_123456` | Dev convenience: skip real email codes |
| `PHONE_NUMBER_VERIFICATION_CODE_ALWAYS_123456` | Dev convenience: skip real phone verification codes |
| `SEEDING_ON_RUNSERVER` | Auto-run seeding when the dev server starts |
| `BACKUP_FILE_PREFIX` | Prefix for `django-dbbackup` files |
| `RAISE_EXCEPTION_FOR_MISSED_HEADER` | Whether a missing `App-Type`/`Os-Type` header is a hard error |

### Optional integrations (feature-flagged)

| Variable | Purpose |
|---|---|
| `ACTIVATE_FIREBASE`, `GOOGLE_APPLICATION_CREDENTIALS` | Firebase Admin SDK (push notifications) — needs a service-account JSON file |
| `ACTIVATE_TWILIO`, `ACCEPT_ANY_CODE_WHEN_TWILIO_IS_OFF`, `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_SERVICE` | SMS phone verification |
| `ULTRAMSG_INSTANCE_ID`, `ULTRAMSG_TOKEN` | WhatsApp phone-verification messages via UltraMsg |
| `STRIPE_SECRET_KEY` | Stripe payments |
| `SHAM_CASH_API_KEY`, `SHAM_CASH_ACCOUNT_ID` | ShamCash payment verification API |

Apply migrations and run the server:
```
pipenv run python manage.py migrate
pipenv run python manage.py runserver
```

Seed realistic demo data (products, shops, orders, users, etc.) for frontend testing:
```
pipenv run python manage.py seed_demo_data
```

## API documentation

With `DEBUG=True`:

* Swagger UI: `/docs/swagger/`
* Redoc: `/docs/redoc/`
* Raw OpenAPI schema: `/docs/schema/`

All API routes are namespaced under `/api/<version>/...` (version is optional in the URL — see
`common/rest_framework/api_versioning.py`), for example `/api/system-info/`, `/api/order/`, `/api/churn/`.

## Background jobs

`django-apscheduler` runs these on an interval once the app starts (`scheduler/schedular.py`):

| Job | Interval | What it does |
|---|---|---|
| Banner expiry | 1 min | Deactivates banners past their `expired_at` |
| Exchange rate refresh | 1 hour | Refreshes `Currency.exchange_rate` for every non-primary currency |
| Expired pending orders | 1 hour | Cancels ShamCash/Stripe orders left pending >24h (or fulfills them if Stripe shows the payment actually succeeded) |
| Cart abandonment reminders | 1 hour | Emails/notifies customers with inactive carts |

TThe churn scan is not on this schedule; it runs only when triggered manually via the API. Moving it to a recurring job is the obvious next step, but scan cost grows with the customer table, so it needs a batching strategy first.

## Currency handling

`currency/methods.py` centralizes all exchange-rate lookups (via `fxapi.app`). Note: **Syria's currency
was redenominated (two zeros dropped from the old SYP)**, but the external rate API still quotes SYP on
the old scale. `exchange_currency()` automatically rescales any rate touching SYP so the rest of the app
can keep working entirely in the new scale — this is the one place that logic lives, so every caller
(ShamCash conversion, Stripe conversion, the scheduler's rate refresh) is automatically correct.

## Churn prediction (`churn` app)

Scores every active customer with at least one order on a 0–1 churn-risk scale and suggests a win-back
action.

* **Features** (`churn/features.py`): RFM-style order/transaction/feedback history (frequency, monetary
  value, recency, cancellation rate, review activity, etc.) plus live engagement signals (days since
  last login, cart inactivity).
* **Scoring** (`churn/scoring.py`): uses a trained LightGBM model if one is present at
  `../model/artifacts/churn_model.txt` (with `feature_columns.json` alongside it, one directory above the
  Django project root); otherwise falls back to a transparent, hand-weighted rule-based score. Either
  way, a dormancy boost is layered on top, and the result is bucketed into Low / Medium / High risk.
* **Suggested actions**: no action / send a reminder / send a gift, based on risk band and customer
  loyalty.
* **Admin API** (`/api/churn/admin-churn-predictions/`, admin-only):
    * `GET` — list/filter/search predictions (by risk band, score, action, status, customer)
    * `POST .../run-scan/` — re-score every eligible customer; auto-alerts admins (push notification,
      throttled to once per 7 days per customer) when someone crosses into High risk
    * `POST <id>/send-reminder/` — sends a "we miss you" email + push notification
    * `POST <id>/send-gift/` — sends a generated gift code by email + push notification
    * `POST <id>/dismiss/` — marks the prediction as reviewed with no action taken

> **Note:** no trained model ships with the repo, so churn scoring currently always runs in rule-based
> fallback mode. If/when you have a trained LightGBM model, drop `churn_model.txt` and
> `feature_columns.json` into `model/artifacts/` at the repository root (sibling to this Django project
> directory).

## Admin panel

Django admin is available at `/admin/`. Most models are registered with search, filters, and (where
applicable) inline translation editing. `SystemInfo` and `ShamCashAccount` are singleton models — only
one record of each may exist at a time.

## Contact / support

[LinkedIn](https://www.linkedin.com/in/noor-alhasan-17baaa245/) · [GitHub](https://github.com/moN00R/)

## Links

* Repository: <https://github.com/moN00R/E-commerce>
