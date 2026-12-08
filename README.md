# Cold Storage Management and Inventory Monitoring System

Consultancy project for M/s. Venkateswara Earth Movers, Dachepalli (KLEF).

Working scope: login, logout, password change, admin and staff roles, customer add, edit, delete and search, customer dashboard.

Not yet built: products, storage rooms, bookings, inventory, temperature, billing, reports.

## Run on Windows (Command Prompt)

    mysql -u root -p -e "source database/schema.sql"
    py -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    copy .env.example .env
    flask --app wsgi create-user admin "Administrator" --role admin
    flask --app wsgi run

Before creating the user, create the MySQL account and set SECRET_KEY and DATABASE_URL in .env.

    CREATE USER 'cold_app'@'localhost' IDENTIFIED BY 'your-password';
    GRANT SELECT, INSERT, UPDATE, DELETE ON cold_storage.* TO 'cold_app'@'localhost';

## Test

    python -m pytest
