import os
from contextlib import contextmanager

import psycopg2


DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "postgres"),
}

DB_NAME = os.getenv("DB_NAME", "private_clinic_db")


@contextmanager
def connect(dbname=DB_NAME):
    connection = psycopg2.connect(dbname=dbname, **DB_CONFIG)
    try:
        yield connection
    finally:
        connection.close()
