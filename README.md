# Cold Storage Management and Inventory Monitoring System

Consultancy project for M/s. Venkateswara Earth Movers, Dachepalli (KLEF).

Stack: Flask, Flask-SQLAlchemy, Flask-Login, PostgreSQL, Bootstrap 5, Chart.js.

Modules: login and roles, staff management, customers, categories, products, storage rooms, pricing, bookings, inventory, temperature (manual readings), billing and payments, reports, dashboard.

Not yet done: full evaluation testing, public deployment, consultancy documents.

## Run

    py -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    copy .env.example .env
    flask --app wsgi init-db
    flask --app wsgi create-user admin "Administrator" --role admin
    flask --app wsgi run

Set SECRET_KEY and DATABASE_URL in .env first. Tests: python -m pytest

database/schema_postgres.sql is the schema in use. database/schema.sql is the earlier MySQL version and is not used.
