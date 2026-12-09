from collections import defaultdict

from flask import Blueprint, flash, redirect, render_template, url_for
from flask_login import current_user, login_required

from ..extensions import db
from ..forms import StockForm
from ..models import Booking, BookingItem, Inventory, Movement

bp = Blueprint("inventory", __name__, url_prefix="/inventory")


def record(item_id, txn_type, quantity, note, user_id):
    booking_id = db.get_or_404(BookingItem, item_id).booking_id
    db.session.rollback()
    booking = Booking.query.filter_by(id=booking_id).with_for_update().one()
    item = db.session.get(BookingItem, item_id)
    stock = Inventory.query.filter_by(booking_item_id=item_id).with_for_update().first()
    current = stock.quantity if stock else 0
    new = current + quantity if txn_type == "in" else current - quantity
    error = None
    if booking.status != "checked_in":
        error = "The booking is not checked in"
    elif new < 0:
        error = f"Only {current} tonnes in stock"
    elif new > item.quantity:
        error = f"Only {item.quantity - current} tonnes can still be received for this booking"
    if error:
        db.session.rollback()
        return error
    stock = stock or Inventory(booking_item_id=item_id)
    stock.quantity = new
    db.session.add(Movement(inventory=stock, txn_type=txn_type, quantity=quantity, note=note, created_by=user_id))
    db.session.commit()


@bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    form = StockForm()
    items = BookingItem.query.join(Booking, Booking.id == BookingItem.booking_id).filter(Booking.status == "checked_in").all()
    form.item_id.choices = [(i.id, f"#{i.booking_id} {i.booking.customer.name}, {i.product.name}, {i.booking.room.name} (booked {i.quantity} t)") for i in items]
    if form.validate_on_submit():
        user_id = current_user.id
        error = record(form.item_id.data, form.txn_type.data, form.quantity.data, form.note.data, user_id)
        flash(error or "Stock updated", "danger" if error else "success")
        return redirect(url_for("inventory.index"))
    stocks = Inventory.query.all()
    products, rooms = defaultdict(int), defaultdict(int)
    for s in stocks:
        products[s.item.product] += s.quantity
        rooms[s.item.booking.room.name] += s.quantity
    low = [(p.name, q) for p, q in products.items() if p.low_stock_threshold and q <= p.low_stock_threshold]
    history = Movement.query.order_by(Movement.id.desc()).limit(100).all()
    return render_template("inventory.html", form=form, stocks=[s for s in stocks if s.quantity > 0], products={p.name: q for p, q in products.items()}, rooms=rooms, low=low, history=history)
