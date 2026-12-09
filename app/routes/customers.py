from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy.exc import IntegrityError

from ..extensions import db
from ..forms import CustomerForm
from ..models import Booking, Customer, Invoice

bp = Blueprint("customers", __name__, url_prefix="/customers")


@bp.get("/")
@login_required
def index():
    q = request.args.get("q", "").strip()
    query = Customer.query
    if q:
        query = query.filter(db.or_(Customer.name.icontains(q, autoescape=True), Customer.phone.icontains(q, autoescape=True)))
    page = query.order_by(Customer.name).paginate(per_page=20, error_out=False)
    return render_template("customers.html", page=page, q=q)


@bp.route("/new", methods=["GET", "POST"])
@bp.route("/<int:customer_id>/edit", methods=["GET", "POST"])
@login_required
def save(customer_id=None):
    customer = db.get_or_404(Customer, customer_id) if customer_id else Customer()
    form = CustomerForm(obj=customer)
    if form.validate_on_submit():
        form.populate_obj(customer)
        customer.email = customer.email or None
        db.session.add(customer)
        try:
            db.session.commit()
            flash("Customer saved", "success")
            return redirect(url_for("customers.index"))
        except IntegrityError:
            db.session.rollback()
            flash("Phone or email is already registered", "danger")
    return render_template("form.html", form=form, title="Edit customer" if customer_id else "Add customer")


@bp.post("/<int:customer_id>/delete")
@login_required
def delete(customer_id):
    if current_user.role != "admin":
        abort(403)
    db.session.delete(db.get_or_404(Customer, customer_id))
    try:
        db.session.commit()
        flash("Customer deleted", "success")
    except IntegrityError:
        db.session.rollback()
        flash("This customer has bookings and cannot be deleted", "danger")
    return redirect(url_for("customers.index"))


@bp.get("/<int:customer_id>")
@login_required
def history(customer_id):
    customer = db.get_or_404(Customer, customer_id)
    bookings = Booking.query.filter_by(customer_id=customer.id).order_by(Booking.id.desc()).all()
    invoices = Invoice.query.join(Booking).filter(Booking.customer_id == customer.id).all()
    return render_template("history.html", customer=customer, bookings=bookings, invoices=invoices)
