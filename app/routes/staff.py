from functools import wraps

from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required
from sqlalchemy.exc import IntegrityError

from ..extensions import db
from ..forms import StaffEditForm, StaffForm
from ..models import User

bp = Blueprint("staff", __name__, url_prefix="/staff")


def admin_only(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if current_user.role != "admin":
            abort(403)
        return view(*args, **kwargs)
    return wrapped


@bp.get("/")
@admin_only
def index():
    return render_template("staff.html", users=User.query.order_by(User.full_name).all())


@bp.route("/new", methods=["GET", "POST"])
@admin_only
def new():
    form = StaffForm()
    if form.validate_on_submit():
        user = User(username=form.username.data.lower(), full_name=form.full_name.data, role=form.role.data)
        user.set_password(form.password.data)
        db.session.add(user)
        try:
            db.session.commit()
            flash("User added. Share the username and password with them securely.", "success")
            return redirect(url_for("staff.index"))
        except IntegrityError:
            db.session.rollback()
            flash("That username is already taken", "danger")
    return render_template("form.html", form=form, title="Add staff member")


@bp.route("/<int:user_id>", methods=["GET", "POST"])
@admin_only
def edit(user_id):
    user = db.get_or_404(User, user_id)
    form = StaffEditForm(obj=user)
    if form.validate_on_submit():
        if user.id == current_user.id and form.role.data != "admin":
            flash("You cannot remove your own admin role", "danger")
        else:
            user.full_name, user.role = form.full_name.data, form.role.data
            if form.password.data:
                user.set_password(form.password.data)
            db.session.commit()
            flash("Saved", "success")
            return redirect(url_for("staff.index"))
    return render_template("form.html", form=form, title=f"Edit {user.username}")


@bp.post("/<int:user_id>/toggle")
@admin_only
def toggle(user_id):
    user = db.get_or_404(User, user_id)
    if user.id == current_user.id:
        flash("You cannot deactivate your own account", "danger")
    else:
        user.is_active = not user.is_active
        db.session.commit()
        flash("Access enabled" if user.is_active else "Access removed", "success")
    return redirect(url_for("staff.index"))
