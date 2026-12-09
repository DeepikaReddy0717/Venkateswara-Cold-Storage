from decimal import Decimal

from app.routes.billing import charge_units


def test_charge_units():
    assert charge_units("per_tonne_month", Decimal(10), 0)[0] == 10
    assert charge_units("per_tonne_month", Decimal(10), 31)[0] == 20
    assert charge_units("per_tonne_day", Decimal(10), 3)[0] == 30
