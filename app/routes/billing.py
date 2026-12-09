from decimal import Decimal
from io import BytesIO

from flask import Blueprint, flash, redirect, render_template, send_file, url_for
from flask_login import current_user, login_required
from fpdf import FPDF

from ..extensions import db
from ..forms import PaymentForm
from ..models import Booking, Invoice, InvoiceItem, Payment, PricingRule

bp = Blueprint("billing", __name__, url_prefix="/billing")


def charge_units(basis, tonnes, days):
    days = max(days, 1)
    if basis == "fixed":
        return Decimal(1), "Fixed storage charge"
    if basis == "per_tonne_day":
        return tonnes * days, f"{tonnes} t for {days} day(s)"
    months = (days + 29) // 30
    return tonnes * months, f"{tonnes} t for {months} month(s)"


@bp.get("/")
@login_required
def index():
    invoices = Invoice.query.order_by(Invoice.id.desc()).all()
    billed = {i.booking_id for i in invoices}
    unbilled = [b for b in Booking.query.filter_by(status="checked_out") if b.id not in billed]
    return render_template("billing.html", invoices=invoices, unbilled=unbilled)


@bp.post("/generate/<int:booking_id>")
@login_required
def generate(booking_id):
    booking = Booking.query.filter_by(id=booking_id).with_for_update().first_or_404()
    existing = Invoice.query.filter_by(booking_id=booking.id).first()
    if existing:
        return redirect(url_for("billing.view", invoice_id=existing.id))
    if booking.status != "checked_out":
        flash("Check out the booking before billing", "danger")
        return redirect(url_for("billing.index"))
    rule = db.session.get(PricingRule, booking.pricing_rule_id)
    tonnes = sum(i.quantity for i in booking.items)
    units, text = charge_units(rule.basis, tonnes, (booking.checked_out_at.date() - booking.checked_in_at.date()).days)
    amount = (units * booking.agreed_rate).quantize(Decimal("0.01"))
    invoice = Invoice(invoice_no=f"INV-{booking.id:05d}", booking_id=booking.id, total_amount=amount)
    invoice.items.append(InvoiceItem(description=text, quantity=units, unit_price=booking.agreed_rate, amount=amount))
    db.session.add(invoice)
    db.session.commit()
    return redirect(url_for("billing.view", invoice_id=invoice.id))


@bp.route("/<int:invoice_id>", methods=["GET", "POST"])
@login_required
def view(invoice_id):
    form = PaymentForm()
    if form.validate_on_submit():
        invoice = Invoice.query.filter_by(id=invoice_id).with_for_update().first_or_404()
        paid = sum(p.amount for p in Payment.query.filter_by(invoice_id=invoice_id).with_for_update())
        if form.amount.data > invoice.total_amount - paid:
            db.session.rollback()
            flash("Payment is more than the balance", "danger")
        else:
            db.session.add(Payment(invoice_id=invoice_id, amount=form.amount.data, payment_date=form.payment_date.data, method=form.method.data, reference=form.reference.data, recorded_by=current_user.id))
            db.session.commit()
            flash("Payment recorded", "success")
        return redirect(url_for("billing.view", invoice_id=invoice_id))
    return render_template("invoice.html", invoice=db.get_or_404(Invoice, invoice_id), form=form)


@bp.get("/<int:invoice_id>/pdf")
@login_required
def pdf(invoice_id):
    invoice = db.get_or_404(Invoice, invoice_id)
    customer = invoice.booking.customer
    lines = ["M/s. Venkateswara Earth Movers, Dachepalli", f"Invoice {invoice.invoice_no}   Date {invoice.issue_date:%d-%m-%Y}", f"Customer: {customer.name}, {customer.phone}"]
    lines += [f"{i.description} @ Rs. {i.unit_price} = Rs. {i.amount}" for i in invoice.items]
    lines += [f"Total: Rs. {invoice.total_amount}", f"Paid: Rs. {invoice.paid}", f"Balance: Rs. {invoice.balance}", "GST not included."]
    if customer.is_demo:
        lines.insert(0, "DEMO INVOICE - NOT A REAL BILL")
    doc = FPDF()
    doc.add_page()
    doc.set_font("Helvetica", size=12)
    for line in lines:
        doc.cell(0, 9, line.encode("latin-1", "replace").decode("latin-1"), new_x="LMARGIN", new_y="NEXT")
    return send_file(BytesIO(bytes(doc.output())), mimetype="application/pdf", as_attachment=True, download_name=f"{invoice.invoice_no}.pdf")
