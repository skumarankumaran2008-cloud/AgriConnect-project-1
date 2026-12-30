"""Small helper functions for talking to MySQL."""
import os

import pymysql
from flask import g


def connect():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "farmer_job_portal"),
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
    )


def get_db():
    """One connection per web request."""
    if "db" not in g:
        g.db = connect()
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query(sql, params=(), one=False):
    """Run a SELECT. Always pass user input through params (prevents SQL injection)."""
    with get_db().cursor() as cursor:
        cursor.execute(sql, params)
        return cursor.fetchone() if one else cursor.fetchall()


def execute(sql, params=()):
    """Run INSERT / UPDATE / DELETE, save it, and return the number of rows changed."""
    db = get_db()
    with db.cursor() as cursor:
        cursor.execute(sql, params)
        count = cursor.rowcount
    db.commit()
    return count
