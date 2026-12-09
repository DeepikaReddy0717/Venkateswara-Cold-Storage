from flask import Blueprint, flash, redirect, render_template, session, url_for
from flask_login import current_user, login_required, login_user, logout_user

from ..extensions import db
from ..forms import LoginForm, PasswordForm
from ..models import User

bp = Blueprint("auth", __name__)


@bp.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter(db.func.lower(User.username) == form.username.data.strip().lower()).first()
        if user and user.check_password(form.password.data) and login_user(user):
            session.permanent = True
            return redirect(url_for("dashboard.index"))
        flash("Invalid username or password", "danger")
    return render_template("form.html", form=form, title="Sign in")


@bp.post("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))


@bp.route("/password", methods=["GET", "POST"])
@login_required
def password():
    form = PasswordForm()
    if form.validate_on_submit():
        if current_user.check_password(form.current.data):
            current_user.set_password(form.new.data)
            db.session.commit()
            flash("Password changed", "success")
            return redirect(url_for("dashboard.index"))
        flash("Current password is incorrect", "danger")
    return render_template("form.html", form=form, title="Change password")
