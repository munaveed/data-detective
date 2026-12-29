"""Connect to the database using the address in .env or the environment."""
import os
import re
from pathlib import Path

import psycopg

ROOT = Path(__file__).resolve().parent.parent


def database_url():
    url = os.environ.get("DATABASE_URL")
    env_file = ROOT / ".env"
    if not url and env_file.exists():
        found = re.search(r"^DATABASE_URL=(\S+)", env_file.read_text(encoding="utf-8-sig"), re.M)
        url = found and found.group(1)
    if not url:
        raise RuntimeError("DATABASE_URL is missing. Run load_data.bat first.")
    return url


def connect():
    return psycopg.connect(database_url())


def read_sql(name):
    return (ROOT / "sql" / name).read_text(encoding="utf-8")
