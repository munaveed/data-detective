"""Copy the Olist orders and payments CSV files into the Neon database.

Safe to run more than once: it empties both tables first, then fills them.
If anything goes wrong, nothing is changed.
"""
import csv
import re
import sys
from pathlib import Path

import psycopg

HERE = Path(__file__).parent

# table name -> (csv file, columns to copy)
FILES = {
    "orders": (
        "olist_orders_dataset.csv",
        ["order_id", "customer_id", "order_status",
         "order_purchase_timestamp", "order_delivered_customer_date"],
    ),
    "payments": (
        "olist_order_payments_dataset.csv",
        ["order_id", "payment_sequential", "payment_type",
         "payment_installments", "payment_value"],
    ),
}


def read_database_url():
    """Get the secret database address from .env, or ask for it the first time."""
    env_file = HERE / ".env"
    saved = env_file.read_text(encoding="utf-8-sig") if env_file.exists() else ""
    found = re.search(r"postgres(?:ql)?://[^\s'\"]+", saved)
    if found:
        return found.group()

    pasted = input("Paste your Neon connection string here, then press Enter:\n> ")
    found = re.search(r"postgres(?:ql)?://[^\s'\"]+", pasted)
    if not found:
        sys.exit("That doesn't look right. It should contain postgresql://")
    if "***" in found.group():
        sys.exit("The password is hidden (****). Copy it with Neon's copy button.")
    env_file.write_text(f"DATABASE_URL={found.group()}\n", encoding="utf-8")
    return found.group()


def find_csv(filename):
    """Look for the file anywhere inside the project folder."""
    matches = sorted(HERE.rglob(filename))
    if not matches:
        sys.exit(f"Could not find {filename}. Put it in the 'data' folder.")
    return matches[0]


def load_table(cur, table, path, columns):
    """Copy the chosen columns of one CSV file into one table."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = csv.DictReader(f)
        with cur.copy(f"COPY {table} ({', '.join(columns)}) FROM STDIN") as copy:
            for row in rows:
                # An empty cell becomes NULL (no value)
                copy.write_row([row[c] or None for c in columns])
    cur.execute(f"SELECT count(*) FROM {table}")
    print(f"{table}: {cur.fetchone()[0]:,} rows")


def main():
    url = read_database_url()
    paths = {table: find_csv(name) for table, (name, _) in FILES.items()}
    print("Copying your data into Neon. This can take a minute...")
    try:
        with psycopg.connect(url) as conn, conn.cursor() as cur:
            cur.execute("TRUNCATE orders, payments")
            for table, (_, columns) in FILES.items():
                load_table(cur, table, paths[table], columns)
    except psycopg.OperationalError as error:
        sys.exit(f"Could not connect to Neon: {error}\n"
                 "If the address is wrong, delete the .env file and try again.")
    print("Done!")


if __name__ == "__main__":
    main()
