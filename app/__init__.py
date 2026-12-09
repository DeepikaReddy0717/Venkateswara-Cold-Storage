import logging

from pathlib import Path

import click
from flask import Flask, render_template
from sqlalchemy.exc import SQLAlchemyError

from config import Config
from .extensions import csrf, db, login_manager
from .models import User


def create_app(overrides=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    app.config.update(overrides or {})
    if not app.config["SECRET_KEY"] or not app.config["SQLALCHEMY_DATABASE_URI"]:
        raise RuntimeError("Set SECRET_KEY and DATABASE_URL")
    logging.basicConfig(level=logging.INFO)
    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    from .routes import auth, billing, bookings, catalog, customers, dashboard, inventory, temperature, reports, staff
    for module in (auth, billing, bookings, catalog, customers, dashboard, inventory, temperature, reports, staff):
        app.register_blueprint(module.bp)

    @login_manager.user_loader
    def load_user(user_id):
        user = db.session.get(User, int(user_id))
        return user if user and user.is_active else None

    @app.errorhandler(SQLAlchemyError)
    def database_error(error):
        db.session.rollback()
        app.logger.exception(error)
        return render_template("error.html"), 500

    @app.cli.command("create-user")
    @click.argument("username")
    @click.argument("full_name")
    @click.option("--role", type=click.Choice(["admin", "staff"]), default="staff")
    @click.password_option()
    def create_user(username, full_name, role, password):
        if len(password) < 8:
            raise click.BadParameter("Password needs at least 8 characters")
        user = User(username=username.lower(), full_name=full_name, role=role)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        click.echo("User created")

    @app.cli.command("init-db")
    def init_db():
        script = Path(__file__).resolve().parent.parent / "database" / "schema_postgres.sql"
        with db.engine.begin() as connection:
            for statement in script.read_text().split(";"):
                if statement.strip():
                    connection.exec_driver_sql(statement)
        click.echo("Database tables created")

    return app
