from datetime import date, datetime

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db


class User(UserMixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(10), nullable=False, default="staff")
    is_active = db.Column(db.Boolean, nullable=False, default=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Customer(db.Model):
    __tablename__ = "customers"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    phone = db.Column(db.String(15), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True)
    address = db.Column(db.String(255))
    registration_date = db.Column(db.Date, nullable=False, default=date.today)
    is_demo = db.Column(db.Boolean, nullable=False, default=False)
    created_at = db.Column(db.DateTime, default=datetime.now)


class Category(db.Model):
    __tablename__ = "product_categories"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(60), unique=True, nullable=False)


class Product(db.Model):
    __tablename__ = "products"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey("product_categories.id"), nullable=False)
    category = db.relationship(Category)
    description = db.Column(db.Text)
    storage_requirements = db.Column(db.String(255))
    min_temp = db.Column(db.Numeric(5, 2))
    max_temp = db.Column(db.Numeric(5, 2))
    low_stock_threshold = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    is_demo = db.Column(db.Boolean, nullable=False, default=False)


class Room(db.Model):
    __tablename__ = "storage_rooms"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    storage_type = db.Column(db.String(60), nullable=False)
    total_capacity = db.Column(db.Numeric(10, 2), nullable=False)
    min_temp = db.Column(db.Numeric(5, 2), nullable=False)
    max_temp = db.Column(db.Numeric(5, 2), nullable=False)
    warning_margin = db.Column(db.Numeric(4, 2), nullable=False, default=1)
    status = db.Column(db.String(20), nullable=False, default="active")
    is_demo = db.Column(db.Boolean, nullable=False, default=False)


class PricingRule(db.Model):
    __tablename__ = "pricing_rules"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)
    basis = db.Column(db.String(20), nullable=False)
    rate = db.Column(db.Numeric(10, 2), nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)


class Booking(db.Model):
    __tablename__ = "bookings"
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey("customers.id"), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey("storage_rooms.id"), nullable=False)
    pricing_rule_id = db.Column(db.Integer, db.ForeignKey("pricing_rules.id"), nullable=False)
    agreed_rate = db.Column(db.Numeric(10, 2), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    expected_end_date = db.Column(db.Date, nullable=False)
    checked_in_at = db.Column(db.DateTime)
    checked_out_at = db.Column(db.DateTime)
    status = db.Column(db.String(20), nullable=False, default="pending")
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    customer = db.relationship(Customer)
    room = db.relationship(Room)
    items = db.relationship("BookingItem")


class BookingItem(db.Model):
    __tablename__ = "booking_items"
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey("bookings.id"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    quantity = db.Column(db.Numeric(10, 2), nullable=False)
    product = db.relationship(Product)


class Inventory(db.Model):
    __tablename__ = "inventory"
    id = db.Column(db.Integer, primary_key=True)
    booking_item_id = db.Column(db.Integer, db.ForeignKey("booking_items.id"), unique=True, nullable=False)
    quantity = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    item = db.relationship(BookingItem)


class Movement(db.Model):
    __tablename__ = "inventory_transactions"
    id = db.Column(db.Integer, primary_key=True)
    inventory_id = db.Column(db.Integer, db.ForeignKey("inventory.id"), nullable=False)
    txn_type = db.Column(db.String(3), nullable=False)
    quantity = db.Column(db.Numeric(10, 2), nullable=False)
    note = db.Column(db.String(255))
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.now)
    inventory = db.relationship(Inventory)
    user = db.relationship(User)


BookingItem.booking = db.relationship(Booking, viewonly=True)


class Reading(db.Model):
    __tablename__ = "temperature_records"
    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey("storage_rooms.id"), nullable=False)
    temperature = db.Column(db.Numeric(5, 2), nullable=False)
    status = db.Column(db.String(10), nullable=False)
    source = db.Column(db.String(10), nullable=False, default="manual")
    recorded_at = db.Column(db.DateTime, nullable=False, default=datetime.now)
    recorded_by = db.Column(db.Integer, db.ForeignKey("users.id"))
    room = db.relationship(Room)
    user = db.relationship(User)


class Alert(db.Model):
    __tablename__ = "alerts"
    id = db.Column(db.Integer, primary_key=True)
    alert_type = db.Column(db.String(20), nullable=False)
    severity = db.Column(db.String(10), nullable=False)
    message = db.Column(db.String(255), nullable=False)
    temperature_record_id = db.Column(db.Integer, db.ForeignKey("temperature_records.id"))
    is_resolved = db.Column(db.Boolean, nullable=False, default=False)
    reading = db.relationship(Reading)


class Invoice(db.Model):
    __tablename__ = "invoices"
    id = db.Column(db.Integer, primary_key=True)
    invoice_no = db.Column(db.String(30), unique=True, nullable=False)
    booking_id = db.Column(db.Integer, db.ForeignKey("bookings.id"), nullable=False)
    issue_date = db.Column(db.Date, nullable=False, default=date.today)
    total_amount = db.Column(db.Numeric(12, 2), nullable=False)
    booking = db.relationship(Booking)
    items = db.relationship("InvoiceItem")
    payments = db.relationship("Payment")

    @property
    def paid(self):
        return sum(p.amount for p in self.payments)

    @property
    def balance(self):
        return self.total_amount - self.paid

    @property
    def status(self):
        return "paid" if self.balance <= 0 else "partially paid" if self.paid else "pending"


class InvoiceItem(db.Model):
    __tablename__ = "invoice_items"
    id = db.Column(db.Integer, primary_key=True)
    invoice_id = db.Column(db.Integer, db.ForeignKey("invoices.id"), nullable=False)
    description = db.Column(db.String(255), nullable=False)
    quantity = db.Column(db.Numeric(10, 2), nullable=False)
    unit_price = db.Column(db.Numeric(10, 2), nullable=False)
    amount = db.Column(db.Numeric(12, 2), nullable=False)


class Payment(db.Model):
    __tablename__ = "payments"
    id = db.Column(db.Integer, primary_key=True)
    invoice_id = db.Column(db.Integer, db.ForeignKey("invoices.id"), nullable=False)
    amount = db.Column(db.Numeric(12, 2), nullable=False)
    payment_date = db.Column(db.Date, nullable=False)
    method = db.Column(db.String(20), nullable=False)
    reference = db.Column(db.String(80))
    recorded_by = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
