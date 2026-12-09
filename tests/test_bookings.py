from datetime import date

from app import create_app
from app.extensions import db
from app.models import Booking, BookingItem, Customer, Category, PricingRule, Product, Room, User


def test_overbooking_is_blocked():
    app = create_app({"TESTING": True, "SECRET_KEY": "test", "SQLALCHEMY_DATABASE_URI": "sqlite://", "SQLALCHEMY_ENGINE_OPTIONS": {}, "WTF_CSRF_ENABLED": False, "SESSION_COOKIE_SECURE": False})
    with app.app_context():
        db.create_all()
        user = User(username="admin", full_name="Admin", role="admin")
        user.set_password("password123")
        customer = Customer(name="Test", phone="9000000000")
        product = Product(name="Chilli", category=Category(name="Spices"))
        room = Room(name="A", storage_type="Cold", total_capacity=10, min_temp=4, max_temp=8)
        rule = PricingRule(name="Daily", basis="per_tonne_day", rate=10)
        db.session.add_all([user, customer, product, room, rule])
        db.session.flush()
        for _ in range(2):
            booking = Booking(customer=customer, room=room, pricing_rule_id=rule.id, agreed_rate=10, start_date=date.today(), expected_end_date=date.today(), created_by=user.id)
            booking.items.append(BookingItem(product=product, quantity=6))
            db.session.add(booking)
        db.session.commit()
    client = app.test_client()
    client.post("/login", data={"username": "admin", "password": "password123"})
    client.post("/bookings/1/confirm")
    client.post("/bookings/2/confirm")
    with app.app_context():
        assert [b.status for b in Booking.query.order_by(Booking.id)] == ["confirmed", "pending"]
