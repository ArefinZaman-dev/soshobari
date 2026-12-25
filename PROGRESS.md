# SOSHOBARI progress (read this first in a new chat)
Location: E:\soshobari\soshobari (Windows, PowerShell, Python 3.14)
Stack: Django 5 + DRF (backend/, SQLite locally), Next.js + Tailwind v4 (frontend/)
Language: storefront Bangla, admin English

## Done
- Products, sizes, stock history, COD checkout, order tracking, Django admin
- Storefront: logo, moving tagline, size picker, cart drawer
- Demo data: `python manage.py seed_demo` (prices, stock, charges are NOT real)

## Remaining (in order)
1. Real products, prices, pictures
2. Policy / About / Contact pages
3. Customer accounts, coupons, reviews, invoices
4. PostgreSQL + concurrency test, deployment, backups
5. bKash/Nagad (needs merchant credentials)

## Rules
- Mobile first: design for small screens, then add sm/md/lg
- Read the current code before editing; change only what is needed
- Run `python manage.py test shop` and `npm run build` after changes
- Never claim something works without running it
- Update this file after each step
- The local code is the source of truth

## Run
Terminal 1 (backend folder): `.\.venv\Scripts\Activate.ps1`, `$env:DEBUG="1"`, `python manage.py runserver`
Terminal 2 (frontend folder): `npm run dev`
