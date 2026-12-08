from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, StringField
from wtforms.validators import DataRequired, EqualTo, Length, Optional, Regexp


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
