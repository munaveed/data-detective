"""Notice days when the money does not match the number of orders.

Total sales jump around in real life (Black Friday, holidays). Sales per order
is much steadier, so that is what we compare. The alert describes only the
symptom. Finding the cause is the AI detective's job.
"""
from dataclasses import dataclass
from datetime import date, timedelta
from statistics import median

from .db import read_sql

WEEKS = 8      # compare with the same weekday in the last 8 weeks
LOW = 0.65     # alert below 65% of normal
HIGH = 1.50    # alert above 150% of normal

# Before and after these dates the Olist data is too thin to judge.
FIRST_DAY = date(2017, 3, 5)
LAST_DAY = date(2018, 8, 21)


@dataclass
class Alert:
    day: date
    sales: float
    orders: int
    sales_per_order: float
    normal_per_order: float

    @property
    def ratio(self):
        return self.sales_per_order / self.normal_per_order

    @property
    def message(self):
        return (f"Sales per order on {self.day} are {self.ratio:.0%} of normal "
                f"(R$ {self.sales_per_order:,.2f} vs about R$ {self.normal_per_order:,.2f}).")


def daily_sales(conn, first, last):
    """Return {day: (orders, payments, sales)} from first to last, both included."""
    with conn.cursor() as cur:
        cur.execute(read_sql("daily_sales.sql"),
                    {"start": first, "end": last + timedelta(days=1)})
        return {day: (orders, payments, float(sales)) for day, orders, payments, sales in cur}


def find_alerts(conn, first=FIRST_DAY, last=LAST_DAY):
    days = daily_sales(conn, first - timedelta(weeks=WEEKS), last)
    per_order = {d: sales / orders for d, (orders, _, sales) in days.items()}
    alerts = []
    day = first
    while day <= last:
        past = [per_order[d] for w in range(1, WEEKS + 1)
                if (d := day - timedelta(weeks=w)) in per_order]
        if day in per_order and len(past) >= WEEKS // 2:
            normal = median(past)
            if normal and not LOW <= per_order[day] / normal <= HIGH:
                orders, _, sales = days[day]
                alerts.append(Alert(day, sales, orders, per_order[day], normal))
        day += timedelta(days=1)
    return alerts
