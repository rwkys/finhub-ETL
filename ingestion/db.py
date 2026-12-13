"""Database connection helper."""

import os

import psycopg
from dotenv import load_dotenv


class DatabaseConfigError(Exception):
    """Raised when database settings are missing from the environment."""


def get_connection() -> psycopg.Connection:
    """Open a connection to PostgreSQL using settings from .env."""
    load_dotenv()
    settings = {
        "host": os.getenv("POSTGRES_HOST"),
        "port": os.getenv("POSTGRES_PORT"),
        "dbname": os.getenv("POSTGRES_DB"),
        "user": os.getenv("POSTGRES_USER"),
        "password": os.getenv("POSTGRES_PASSWORD"),
    }

    missing = [name for name, value in settings.items() if not value]
    if missing:
        raise DatabaseConfigError(f"Missing database settings: {missing}")

    return psycopg.connect(**settings)


if __name__ == "__main__":
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT current_user, current_database()")
            print(cur.fetchone())