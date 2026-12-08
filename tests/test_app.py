from app import create_app
from app.extensions import db
from app.models import Customer, User


def test_login_and_add_customer():
    app = create_app({"TESTING": True, "SECRET_KEY": "test", "SQLALCHEMY_DATABASE_URI": "sqlite://", "SQLALCHEMY_ENGINE_OPTIONS": {}, "WTF_CSRF_ENABLED": False, "SESSION_COOKIE_SECURE": False})
    with app.app_context():
        db.create_all()
        user = User(username="admin", full_name="Admin", role="admin")
        user.set_password("password123")
        db.session.add(user)
        db.session.commit()
    client = app.test_client()
    assert client.get("/customers/").status_code == 302
    client.post("/login", data={"username": "admin", "password": "password123"})
    client.post("/customers/new", data={"name": "Test", "phone": "9000000000"})
    with app.app_context():
        assert Customer.query.count() == 1
    assert client.get("/").status_code == 200
