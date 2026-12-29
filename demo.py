"""See the alarm work: python demo.py"""
from datetime import date

from detective.checks import find_alerts
from detective.db import connect, read_sql
from detective.simulator import ERRORS, add_error, reset_day

DAY = date(2018, 5, 8)


def show(title, alerts):
    print(f"\n{title}")
    for alert in alerts:
        print("  ALERT:", alert.message)
    if not alerts:
        print("  All normal, no alert.")


with connect() as conn:
    if not conn.execute("SELECT to_regclass('store.orders')").fetchone()[0]:
        print("First run: making the working copy...")
        conn.execute(read_sql("setup.sql"))
    reset_day(conn, DAY)
    show("Clean data", find_alerts(conn, DAY, DAY))
    for name in ERRORS:
        add_error(conn, name, DAY)
        show(f"Test mistake: {name}", find_alerts(conn, DAY, DAY))
        reset_day(conn, DAY)
print("\nThe working copy is clean again.")
