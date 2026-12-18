# -*- coding: utf-8 -*-
"""
database.py — СВЯЗЬ С POSTGRESQL.
"""

import psycopg2
from psycopg2.extras import RealDictCursor

from config import DB_CONFIG
from schema import SCHEMA


def get_conn():
    """Открывает новое соединение с базой construction_db."""
    return psycopg2.connect(**DB_CONFIG)


def db_all(sql, params=None):
    conn = get_conn()
    try:
        with conn:  
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(sql, params)
                return cur.fetchall() if cur.description else []
    finally:
        conn.close()


def db_one(sql, params=None):
    rows = db_all(sql, params)
    return rows[0] if rows else None


def init_db():
    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(SCHEMA)
                cur.execute(
                    "SELECT table_name FROM information_schema.tables "
                    "WHERE table_schema = 'public' ORDER BY table_name;"
                )
                tables = [row[0] for row in cur.fetchall()]
    finally:
        conn.close()
    print("Таблицы в базе:", tables)
