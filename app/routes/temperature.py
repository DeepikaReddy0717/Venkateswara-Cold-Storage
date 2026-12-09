from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from ..extensions import db
from ..forms import ReadingForm
from ..models import Alert, Reading, Room

bp = Blueprint("temperature", __name__, url_prefix="/temperature")


def status_for(value, room):
    if value < room.min_temp or value > room.max_temp:
        return "critical"
    if value < room.min_temp + room.warning_margin or value > room.max_temp - room.warning_margin:
        return "warning"
    return "normal"


@bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    rooms = Room.query.order_by(Room.name).all()
    form = ReadingForm(room_id=request.args.get("room", type=int))
    form.room_id.choices = [(r.id, f"{r.name} ({r.min_temp} to {r.max_temp} °C)") for r in rooms]
    if form.validate_on_submit():
        room = db.session.get(Room, form.room_id.data)
        status = status_for(form.temperature.data, room)
        reading = Reading(room=room, temperature=form.temperature.data, status=status, recorded_by=current_user.id)
        db.session.add(reading)
        if status != "normal":
            db.session.add(Alert(alert_type="temperature", severity=status, message=f"{room.name}: {form.temperature.data} °C", reading=reading))
        db.session.commit()
        flash(f"Reading saved: {status}", "success" if status == "normal" else "warning")
        return redirect(url_for("temperature.index", room=room.id))
    selected = request.args.get("room", type=int) or (rooms[0].id if rooms else None)
    history = Reading.query.filter_by(room_id=selected).order_by(Reading.id.desc()).limit(50).all()
    latest = [(r, Reading.query.filter_by(room_id=r.id).order_by(Reading.id.desc()).first()) for r in rooms]
    chart = {"labels": [h.recorded_at.strftime("%d-%m %H:%M") for h in reversed(history)], "values": [float(h.temperature) for h in reversed(history)]}
    alerts = Alert.query.filter_by(alert_type="temperature", is_resolved=False).order_by(Alert.id.desc()).all()
    return render_template("temperature.html", form=form, latest=latest, history=history, chart=chart, alerts=alerts)


@bp.post("/alerts/<int:alert_id>/resolve")
@login_required
def resolve(alert_id):
    db.get_or_404(Alert, alert_id).is_resolved = True
    db.session.commit()
    return redirect(url_for("temperature.index"))
