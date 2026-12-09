from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from ..extensions import db
from ..forms import CategoryForm, PricingForm, ProductForm, RoomForm
from ..models import Category, PricingRule, Product, Room

bp = Blueprint("catalog", __name__)

KINDS = {
    "categories": (Category, CategoryForm, "category", "Categories"),
    "products": (Product, ProductForm, "product", "Products"),
    "pricing": (PricingRule, PricingForm, "pricing rule", "Pricing"),
    "rooms": (Room, RoomForm, "storage room", "Storage rooms"),
}


def lookup(kind):
    return KINDS.get(kind) or abort(404)


def occupied():
    rows = db.session.execute(text("SELECT room_id, occupied_capacity FROM room_capacity"))
    return {row.room_id: row.occupied_capacity for row in rows}


@bp.get("/manage/<kind>")
@login_required
def index(kind):
    model, _, singular, title = lookup(kind)
    items = model.query.order_by(model.name).all()
    used = occupied() if kind == "rooms" else {}
    return render_template("list.html", kind=kind, items=items, singular=singular, title=title, used=used)


@bp.route("/manage/<kind>/new", methods=["GET", "POST"])
@bp.route("/manage/<kind>/<int:item_id>", methods=["GET", "POST"])
@login_required
def save(kind, item_id=None):
    model, form_class, singular, _ = lookup(kind)
    if kind == "pricing" and current_user.role != "admin":
        abort(403)
    item = db.get_or_404(model, item_id) if item_id else model()
    form = form_class(obj=item if item_id else None)
    if kind == "products":
        form.category_id.choices = [(c.id, c.name) for c in Category.query.order_by(Category.name)]
    if form.validate_on_submit():
        low = getattr(form, "min_temp", None)
        high = getattr(form, "max_temp", None)
        if low and low.data is not None and high.data is not None and (low.data > high.data or (kind == "rooms" and low.data == high.data)):
            flash("Maximum temperature must be higher than minimum", "danger")
        elif kind == "rooms" and item_id and form.total_capacity.data < occupied().get(item_id, 0):
            flash("Capacity cannot be less than the occupied amount", "danger")
        else:
            form.populate_obj(item)
            db.session.add(item)
            try:
                db.session.commit()
                flash("Saved", "success")
                return redirect(url_for("catalog.index", kind=kind))
            except IntegrityError:
                db.session.rollback()
                flash("That name already exists", "danger")
    return render_template("form.html", form=form, title=("Edit " if item_id else "Add ") + singular)


@bp.post("/manage/<kind>/<int:item_id>/delete")
@login_required
def delete(kind, item_id):
    if current_user.role != "admin":
        abort(403)
    db.session.delete(db.get_or_404(lookup(kind)[0], item_id))
    try:
        db.session.commit()
        flash("Deleted", "success")
    except IntegrityError:
        db.session.rollback()
        flash("This record is in use and cannot be deleted", "danger")
    return redirect(url_for("catalog.index", kind=kind))
