from types import SimpleNamespace

from app.routes.temperature import status_for


def test_status():
    room = SimpleNamespace(min_temp=4, max_temp=8, warning_margin=1)
    assert [status_for(v, room) for v in (6, 7.5, 9)] == ["normal", "warning", "critical"]
