import csv
from datetime import date
from io import BytesIO, StringIO

from flask import Blueprint, abort, render_template, request, send_file
from flask_login import login_required
from fpdf import FPDF

from ..models import Booking, Customer, Inventory, Invoice, Payment, Reading, Room

bp = Blueprint("reports", __name__, url_prefix="/reports")

TITLES = {"customers": "Customers", "bookings": "Bookings", "inventory": "Current inventory", "capacity": "Capacity utilisation", "revenue": "Payments received", "pending": "Pending payments", "temperature": "Temperature history"}


def build(kind, start, end):
    def within(day):
        return (not start or day >= start) and (not end or day <= end)

    if kind == "customers":
        return ["Name", "Phone", "Registered"], [[c.name, c.phone, c.registration_date] for c in Customer.query if within(c.registration_date)]
    if kind == "bookings":
        return ["ID", "Customer", "Room", "Start", "Status"], [[b.id, b.customer.name, b.room.name, b.start_date, b.status] for b in Booking.query if within(b.start_date)]
    if kind == "inventory":
        return ["Product", "Customer", "Room", "Tonnes"], [[s.item.product.name, s.item.booking.customer.name, s.item.booking.room.name, s.quantity] for s in Inventory.query if s.quantity > 0]
    if kind == "capacity":
        rows = []
        for r in Room.query:
            used = sum(i.quantity for b in Booking.query.filter(Booking.room_id == r.id, Booking.status.in_(["confirmed", "checked_in"])) for i in b.items)
            rows.append([r.name, r.total_capacity, used, r.total_capacity - used])
        return ["Room", "Total t", "Occupied t", "Available t"], rows
    if kind == "revenue":
        rows = [[p.payment_date, p.invoice_id, p.method, p.amount] for p in Payment.query.order_by(Payment.payment_date) if within(p.payment_date)]
        return ["Date", "Invoice ID", "Method", "Amount"], rows + [["Total", "", "", sum(r[3] for r in rows)]]
    if kind == "pending":
        return ["Invoice", "Customer", "Date", "Balance"], [[i.invoice_no, i.booking.customer.name, i.issue_date, i.balance] for i in Invoice.query if i.balance > 0 and within(i.issue_date)]
    return ["Time", "Room", "Celsius", "Status"], [[t.recorded_at.strftime("%Y-%m-%d %H:%M"), t.room.name, t.temperature, t.status] for t in Reading.query.order_by(Reading.id) if within(t.recorded_at.date())]


def clean(value):
    text = str(value)
    return "'" + text if isinstance(value, str) and text.startswith(("=", "+", "-", "@")) else text


@bp.get("/")
@login_required
def index():
    kind = request.args.get("kind", "customers")
    if kind not in TITLES:
        abort(404)
    start = request.args.get("start", type=date.fromisoformat)
    end = request.args.get("end", type=date.fromisoformat)
    headers, rows = build(kind, start, end)
    output = request.args.get("format")
    if output == "csv":
        buffer = StringIO()
        csv.writer(buffer).writerows([headers] + [[clean(v) for v in row] for row in rows])
        return send_file(BytesIO(buffer.getvalue().encode("utf-8-sig")), mimetype="text/csv", as_attachment=True, download_name=f"{kind}.csv")
    if output == "pdf":
        doc = FPDF(orientation="L")
        doc.add_page()
        doc.set_font("Helvetica", size=10)
        doc.cell(0, 8, TITLES[kind], new_x="LMARGIN", new_y="NEXT")
        with doc.table() as table:
            for values in [headers] + rows:
                line = table.row()
                for value in values:
                    line.cell(str(value).encode("latin-1", "replace").decode("latin-1"))
        return send_file(BytesIO(bytes(doc.output())), mimetype="application/pdf", as_attachment=True, download_name=f"{kind}.pdf")
    return render_template("reports.html", titles=TITLES, kind=kind, start=start, end=end, headers=headers, rows=rows)
