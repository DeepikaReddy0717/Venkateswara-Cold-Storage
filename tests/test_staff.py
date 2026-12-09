from app import create_app
from app.extensions import db
from app.models import User


def make():
    app = create_app({"TESTING": True, "SECRET_KEY": "test", "SQLALCHEMY_DATABASE_URI": "sqlite://", "SQLALCHEMY_ENGINE_OPTIONS": {}, "WTF_CSRF_ENABLED": False, "SESSION_COOKIE_SECURE": False})
    with app.app_context():
        db.create_all()
        for name, role in (("admin", "admin"), ("ravi", "staff")):
            user = User(username=name, full_name=name, role=role)
            user.set_password("password123")
            db.session.add(user)
        db.session.commit()
    return app


def test_staff_page_is_admin_only_and_new_user_can_sign_in():
    app = make()
    staff = app.test_client()
    staff.post("/login", data={"username": "ravi", "password": "password123"})
    assert staff.get("/staff/").status_code == 403
    admin = app.test_client()
    admin.post("/login", data={"username": "admin", "password": "password123"})
    admin.post("/staff/new", data={"username": "Sita", "full_name": "Sita", "role": "staff", "password": "sitapass123"})
    sita = app.test_client()
    sita.post("/login", data={"username": "sita", "password": "sitapass123"})
    assert sita.get("/customers/").status_code == 200
    with app.app_context():
        sita_id = User.query.filter_by(username="sita").one().id
    admin.post(f"/staff/{sita_id}/toggle")
    assert sita.get("/customers/").status_code == 302
