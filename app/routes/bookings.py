from datetime import datetime
from decimal import Decimal

from flask import Blueprint, abort, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from ..extensions import db
from ..forms import BookingForm
from ..models import Booking, BookingItem, Customer, Inventory, PricingRule, Product, Room

bp = Blueprint("bookings", __name__, url_prefix="/bookings")

MOVES = {
    "confirm": (("pending",), "confirmed"),
    "checkin": (("confirmed",), "checked_in"),
    "checkout": (("checked_in",), "checked_out"),
    "cancel": (("pending", "confirmed"), "cancelled"),
}


@bp.get("/")
@login_required
def index():
    return render_template("bookings.html", bookings=Booking.query.order_by(Booking.id.desc()).all())


@bp.route("/new", methods=["GET", "POST"])
@login_required
def new():
    form = BookingForm()
    form.customer_id.choices = [(c.id, f"{c.name} ({c.phone})") for c in Customer.query.order_by(Customer.name)]
    form.product_id.choices = [(p.id, p.name) for p in Product.query.order_by(Product.name)]
    form.room_id.choices = [(r.id, r.name) for r in Room.query.filter_by(status="active")]
    rules = PricingRule.query.filter_by(is_active=True).all()
    form.pricing_rule_id.choices = [(r.id, f"{r.name}: ₹{r.rate}") for r in rules]
    if form.validate_on_submit():
        if form.expected_end_date.data < form.start_date.data:
            flash("End date cannot be before start date", "danger")
        else:
            rule = db.session.get(PricingRule, form.pricing_rule_id.data)
            booking = Booking(customer_id=form.customer_id.data, room_id=form.room_id.data, pricing_rule_id=rule.id, agreed_rate=rule.rate, start_date=form.start_date.data, expected_end_date=form.expected_end_date.data, created_by=current_user.id)
            booking.items.append(BookingItem(product_id=form.product_id.data, quantity=form.quantity.data))
            db.session.add(booking)
            db.session.commit()
            flash("Booking saved as pending. Confirm it to reserve space.", "success")
            return redirect(url_for("bookings.index"))
    return render_template("form.html", form=form, title="Create booking")


@bp.post("/<int:booking_id>/<action>")
@login_required
def move(booking_id, action):
    if action not in MOVES:
        abort(404)
    room_id = db.get_or_404(Booking, booking_id).room_id
    db.session.rollback()
    room = Room.query.filter_by(id=room_id).with_for_update().one()
    booking = Booking.query.filter_by(id=booking_id).with_for_update().one()
    allowed, target = MOVES[action]
    error = None
    if booking.status not in allowed:
        error = "This action is not allowed for the booking's current status"
    elif action == "confirm":
        used = db.session.query(db.func.coalesce(db.func.sum(BookingItem.quantity), 0)).join(Booking, Booking.id == BookingItem.booking_id).filter(Booking.room_id == room.id, Booking.status.in_(["confirmed", "checked_in"])).scalar()
        free = room.total_capacity - Decimal(str(used))
        if room.status != "active":
            error = "The room is not active"
        elif sum(i.quantity for i in booking.items) > free:
            error = f"Not enough space. Only {free} tonnes available."
    elif action == "checkout" and Inventory.query.join(BookingItem).filter(BookingItem.booking_id == booking.id, Inventory.quantity > 0).first():
        error = "Record stock out for the remaining goods before check-out"
    if error:
        db.session.rollback()
        flash(error, "danger")
    else:
        booking.status = target
        if action == "checkin":
            booking.checked_in_at = datetime.now()
        if action == "checkout":
            booking.checked_out_at = datetime.now()
        db.session.commit()
        flash("Booking updated", "success")
    return redirect(url_for("bookings.index"))
