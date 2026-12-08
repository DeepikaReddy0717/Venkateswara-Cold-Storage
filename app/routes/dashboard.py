from datetime import date

from flask import Blueprint, render_template
from flask_login import login_required

from ..models import Customer

bp = Blueprint("dashboard", __name__)


@bp.get("/")
@login_required
def index():
    stats = {
        "Total customers": Customer.query.filter_by(is_demo=False).count(),
        "Registered this month": Customer.query.filter(Customer.is_demo.is_(False), Customer.registration_date >= date.today().replace(day=1)).count(),
        "Demo records": Customer.query.filter_by(is_demo=True).count(),
    }
    recent = Customer.query.order_by(Customer.id.desc()).limit(5).all()
    return render_template("dashboard.html", stats=stats, recent=recent)
