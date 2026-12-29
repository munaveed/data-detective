from datetime import date

import pytest

from detective.checks import find_alerts
from detective.simulator import ERRORS, FIXES, add_error, apply_fix, reset_day

DAY = date(2018, 5, 8)


def snapshot(conn, schema):
    """Every order and payment row, in a fixed order."""
    return (conn.execute(f"SELECT * FROM {schema}.orders ORDER BY order_id").fetchall(),
            conn.execute(f"SELECT * FROM {schema}.payments "
                         "ORDER BY order_id, payment_sequential").fetchall())


def test_clean_day_has_no_alert(conn):
    assert find_alerts(conn, DAY, DAY) == []


@pytest.mark.parametrize("name, too_high", [
    ("loaded_twice", True), ("half_missing", False),
    ("cents_not_reais", True), ("status_renamed", False)])
def test_error_raises_alert_on_that_day_only(conn, name, too_high):
    before = find_alerts(conn)
    assert add_error(conn, name, DAY) > 0
    new = [a for a in find_alerts(conn) if a not in before]
    assert [a.day for a in new] == [DAY]
    assert (new[0].ratio > 1) == too_high


@pytest.mark.parametrize("repair", [apply_fix, lambda conn, name, day: reset_day(conn, day)],
                         ids=["fix", "reset"])
@pytest.mark.parametrize("name", ERRORS)
def test_repair_restores_the_original_data(conn, name, repair):
    add_error(conn, name, DAY)
    assert snapshot(conn, "store") != snapshot(conn, "public")
    repair(conn, name, DAY)
    assert snapshot(conn, "store") == snapshot(conn, "public")


def test_original_data_never_changes(conn):
    before = snapshot(conn, "public")
    for name in ERRORS:
        add_error(conn, name, DAY)
    assert snapshot(conn, "public") == before


def test_every_error_has_a_fix():
    assert ERRORS.keys() == FIXES.keys()
