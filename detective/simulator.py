"""Add one known mistake to one day of the working copy, repair it, or reset it.

Only the store schema is changed. The original tables are never touched.
"""
DAY_ORDERS = """(SELECT order_id FROM {schema}.orders
                 WHERE order_purchase_timestamp >= %(day)s::date
                   AND order_purchase_timestamp <  %(day)s::date + 1)"""
STORE = DAY_ORDERS.format(schema="store")
ORIGINAL = DAY_ORDERS.format(schema="public")

ERRORS = {
    "loaded_twice":
        f"INSERT INTO store.payments SELECT * FROM store.payments WHERE order_id IN {STORE}",
    "half_missing":
        f"""DELETE FROM store.payments WHERE order_id IN (
                SELECT order_id FROM (
                    SELECT order_id, row_number() OVER (ORDER BY order_id) AS n
                    FROM {STORE} AS day_orders) AS numbered
                WHERE n % 2 = 0)""".replace("% 2", "%% 2"),
    "cents_not_reais":
        f"UPDATE store.payments SET payment_value = payment_value * 100 WHERE order_id IN {STORE}",
    "status_renamed":
        f"""UPDATE store.orders SET order_status = 'DELIVERED'
            WHERE order_status = 'delivered' AND order_id IN {STORE}""",
}

FIXES = {
    "loaded_twice":
        f"""DELETE FROM store.payments WHERE ctid IN (
                SELECT ctid FROM (
                    SELECT ctid, row_number() OVER (
                        PARTITION BY order_id, payment_sequential) AS copy_number
                    FROM store.payments WHERE order_id IN {STORE}) AS copies
                WHERE copy_number > 1)""",
    "half_missing":
        f"""INSERT INTO store.payments
            SELECT * FROM public.payments AS original
            WHERE order_id IN {ORIGINAL} AND NOT EXISTS (
                SELECT 1 FROM store.payments AS kept
                WHERE kept.order_id = original.order_id
                  AND kept.payment_sequential = original.payment_sequential)""",
    "cents_not_reais":
        f"UPDATE store.payments SET payment_value = payment_value / 100 WHERE order_id IN {STORE}",
    "status_renamed":
        f"""UPDATE store.orders SET order_status = 'delivered'
            WHERE order_status = 'DELIVERED' AND order_id IN {STORE}""",
}


def add_error(conn, name, day):
    """Add one known mistake. Returns how many rows changed."""
    return conn.execute(ERRORS[name], {"day": day}).rowcount


def apply_fix(conn, name, day):
    """Run the repair written for one kind of mistake. Returns rows changed."""
    return conn.execute(FIXES[name], {"day": day}).rowcount


def reset_day(conn, day):
    """Put one day back exactly as it is in the original data."""
    params = {"day": day}
    conn.execute(f"DELETE FROM store.payments WHERE order_id IN {ORIGINAL}", params)
    conn.execute(f"DELETE FROM store.orders WHERE order_id IN {ORIGINAL}", params)
    conn.execute(f"INSERT INTO store.orders SELECT * FROM public.orders WHERE order_id IN {ORIGINAL}", params)
    conn.execute(f"INSERT INTO store.payments SELECT * FROM public.payments WHERE order_id IN {ORIGINAL}", params)
