from flask_wtf import FlaskForm
from wtforms import BooleanField, DateField, DecimalField, PasswordField, SelectField, StringField
from wtforms.validators import DataRequired, EqualTo, InputRequired, Length, NumberRange, Optional, Regexp


class LoginForm(FlaskForm):
    username = StringField("Username", [DataRequired(), Length(max=50)])
    password = PasswordField("Password", [DataRequired()])


class PasswordForm(FlaskForm):
    current = PasswordField("Current password", [DataRequired()])
    new = PasswordField("New password", [DataRequired(), Length(min=8)])
    confirm = PasswordField("Confirm new password", [EqualTo("new", "Passwords must match")])


class CustomerForm(FlaskForm):
    name = StringField("Name", [DataRequired(), Length(max=120)])
    phone = StringField("Phone", [DataRequired(), Regexp(r"^\+?\d{10,14}$", message="Enter 10 to 14 digits")])
    email = StringField("Email", [Optional(), Length(max=120), Regexp(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", message="Invalid email")])
    address = StringField("Address", [Length(max=255)])
    is_demo = BooleanField("Demo record")


class CategoryForm(FlaskForm):
    name = StringField("Category name", [DataRequired(), Length(max=60)])


class ProductForm(FlaskForm):
    name = StringField("Product name", [DataRequired(), Length(max=100)])
    category_id = SelectField("Category", coerce=int)
    description = StringField("Description", [Length(max=1000)])
    storage_requirements = StringField("Storage requirements", [Length(max=255)])
    min_temp = DecimalField("Minimum temperature (°C)", [Optional(), NumberRange(-80, 60)])
    max_temp = DecimalField("Maximum temperature (°C)", [Optional(), NumberRange(-80, 60)])
    low_stock_threshold = DecimalField("Low stock level (tonnes)", [InputRequired(), NumberRange(0, 1000000)])
    is_demo = BooleanField("Demo record")


class RoomForm(FlaskForm):
    name = StringField("Room name", [DataRequired(), Length(max=80)])
    storage_type = StringField("Storage type", [DataRequired(), Length(max=60)])
    total_capacity = DecimalField("Total capacity (tonnes)", [InputRequired(), NumberRange(0.01, 1000000)])
    min_temp = DecimalField("Minimum temperature (°C)", [InputRequired(), NumberRange(-80, 60)])
    max_temp = DecimalField("Maximum temperature (°C)", [InputRequired(), NumberRange(-80, 60)])
    warning_margin = DecimalField("Warning margin (°C)", [InputRequired(), NumberRange(0, 20)])
    status = SelectField("Status", choices=["active", "maintenance", "inactive"])
    is_demo = BooleanField("Demo record")


class PricingForm(FlaskForm):
    name = StringField("Rule name", [DataRequired(), Length(max=80)])
    basis = SelectField("Charged", choices=[("per_tonne_day", "Per tonne per day"), ("per_tonne_month", "Per tonne per month"), ("fixed", "Fixed amount")])
    rate = DecimalField("Rate (₹)", [InputRequired(), NumberRange(0, 10000000)])
    is_active = BooleanField("Active", default=True)


class BookingForm(FlaskForm):
    customer_id = SelectField("Customer", coerce=int)
    product_id = SelectField("Product", coerce=int)
    room_id = SelectField("Storage room", coerce=int)
    quantity = DecimalField("Quantity (tonnes)", [InputRequired(), NumberRange(0.01, 1000000)])
    pricing_rule_id = SelectField("Pricing rule", coerce=int)
    start_date = DateField("Start date", [InputRequired()])
    expected_end_date = DateField("Expected end date", [InputRequired()])


class StockForm(FlaskForm):
    item_id = SelectField("Checked-in booking", coerce=int)
    txn_type = SelectField("Movement", choices=[("in", "Stock in"), ("out", "Stock out")])
    quantity = DecimalField("Quantity (tonnes)", [InputRequired(), NumberRange(0.01, 1000000)])
    note = StringField("Note", [Length(max=255)])


class ReadingForm(FlaskForm):
    room_id = SelectField("Storage room", coerce=int)
    temperature = DecimalField("Temperature (°C)", [InputRequired(), NumberRange(-80, 60)])


class PaymentForm(FlaskForm):
    amount = DecimalField("Amount (₹)", [InputRequired(), NumberRange(0.01, 100000000)])
    payment_date = DateField("Payment date", [InputRequired()])
    method = SelectField("Method", choices=[("cash", "Cash"), ("upi", "UPI"), ("bank_transfer", "Bank transfer"), ("cheque", "Cheque")])
    reference = StringField("Reference", [Length(max=80)])


class StaffForm(FlaskForm):
    username = StringField("Username (used to sign in)", [DataRequired(), Regexp(r"^[A-Za-z0-9._-]{3,30}$", message="3 to 30 letters, numbers, dot, dash or underscore")])
    full_name = StringField("Full name", [DataRequired(), Length(max=100)])
    role = SelectField("Role", choices=[("staff", "Staff"), ("admin", "Admin")])
    password = PasswordField("Password", [DataRequired(), Length(min=8, max=100)])


class StaffEditForm(FlaskForm):
    full_name = StringField("Full name", [DataRequired(), Length(max=100)])
    role = SelectField("Role", choices=[("staff", "Staff"), ("admin", "Admin")])
    password = PasswordField("New password (leave empty to keep the current one)", [Optional(), Length(min=8, max=100)])
