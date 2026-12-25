# SOSHOBARI (local development, not production ready)
Needs Python 3.12+ and Node.js 20.9+.

## Backend (terminal 1)
    cd backend
    python -m venv .venv
    source .venv/bin/activate        # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    export DEBUG=1                   # PowerShell: $env:DEBUG="1"
    python manage.py migrate
    python manage.py seed_demo
    python manage.py createsuperuser
    python manage.py runserver

## Frontend (terminal 2)
    cd frontend
    npm install
    npm run dev

Shop: http://localhost:3000 · Admin: http://127.0.0.1:8000/admin/

## Change demo data (admin)
- Price and picture: Products. Delivery charge: Delivery zones. Stock: Stock movements (+/-).

## Remaining
Customer accounts, coupons, reviews, policy pages, invoices, bKash/Nagad, PostgreSQL concurrency test, browser tests, deployment.
