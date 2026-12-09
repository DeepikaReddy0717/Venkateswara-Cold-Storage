from collections import Counter
from datetime import date

from flask import Blueprint, render_template
from flask_login import login_required

from ..models import Alert, Booking, Customer, Inventory, Invoice, Payment, Product, Room

bp = Blueprint("dashboard", __name__)


@bp.get("/")
@login_required
def index():
    bookings = Booking.query.all()
    stocks = Inventory.query.all()
    payments = Payment.query.all()
    capacity = sum(r.total_capacity for r in Room.query)
    reserved = sum(i.quantity for b in bookings if b.status in ("confirmed", "checked_in") for i in b.items)
    month = f"{date.today():%Y-%m}"
    revenue, monthly, spread = Counter(), Counter(), Counter()
    for p in payments:
        revenue[f"{p.payment_date:%Y-%m}"] += float(p.amount)
    for b in bookings:
        if b.status != "cancelled":
            monthly[f"{b.start_date:%Y-%m}"] += 1
    for s in stocks:
        spread[s.item.product.name] += float(s.quantity)
    stats = {
        "Customers": Customer.query.count(),
        "Products": Product.query.count(),
        "Total bookings": len(bookings),
        "Active bookings": sum(b.status in ("confirmed", "checked_in") for b in bookings),
        "Inventory (t)": sum(s.quantity for s in stocks),
        "Total capacity (t)": capacity,
        "Occupied capacity (t)": reserved,
        "Available capacity (t)": capacity - reserved,
        "Revenue received this month (₹)": revenue[month],
        "Pending payments (₹)": sum(i.balance for i in Invoice.query),
        "Open temperature alerts": Alert.query.filter_by(alert_type="temperature", is_resolved=False).count(),
    }

    def series(title, kind, data):
        keys = sorted(data)
        return {"title": title, "type": kind, "labels": keys, "values": [data[k] for k in keys]}

    charts = [
        series("Monthly bookings", "bar", monthly),
        series("Inventory by product (t)", "bar", spread),
        {"title": "Capacity (t)", "type": "doughnut", "labels": ["Occupied", "Available"], "values": [float(reserved), float(capacity - reserved)]},
        series("Revenue received (₹)", "line", revenue),
    ]
    recent = Customer.query.order_by(Customer.id.desc()).limit(5).all()
    return render_template("dashboard.html", stats=stats, charts=charts, recent=recent, demo=Customer.query.filter_by(is_demo=True).count())
