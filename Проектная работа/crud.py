# -*- coding: utf-8 -*-
"""
crud.py — читать, проверять, добавлять, менять, удалять.
"""

from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from database import db_all, db_one
from tables import TABLES


def _check(key):
    """Название таблицы попадает в SQL, поэтому пускаем только разделы из TABLES."""
    if key not in TABLES:
        raise ValueError("Неизвестный раздел: %r" % key)
    return TABLES[key]


# ---------- чтение ----------
def select_sql(key, where=""):
    """Собирает SELECT: сама таблица + названия из связанных таблиц + вычисляемые колонки."""
    cfg = _check(key)
    cols = ["t.*"]
    joins = []
    for i, f in enumerate(cfg["fields"]):
        if f["kind"] == "ref":
            tbl, col = f["ref"]
            joins.append("LEFT JOIN %s r%d ON r%d.id = t.%s" % (tbl, i, i, f["name"]))
            cols.append("r%d.%s AS %s__label" % (i, col, f["name"]))
    for e in cfg.get("extra", []):
        cols.append("%s AS %s" % (e["sql"], e["key"]))
    sql = "SELECT %s FROM %s t %s" % (", ".join(cols), key, " ".join(joins))
    if where:
        sql += " WHERE " + where
    return sql + " ORDER BY " + cfg.get("order", "t.id DESC")


def fetch_rows(key):
    """Все записи раздела (для списка)."""
    return db_all(select_sql(key))


def fetch_full(key, rid):
    """Одна запись с названиями связей и суммами (для чека)."""
    return db_one(select_sql(key, "t.id = %s"), (rid,))


def fetch_raw(key, rid):
    """Одна запись как в таблице (для формы редактирования)."""
    _check(key)
    return db_one("SELECT * FROM %s WHERE id = %%s" % key, (rid,))


def ref_options(f):
    """Варианты для выпадающего списка (например, список компаний)."""
    tbl, col = f["ref"]
    return db_all("SELECT id, %s AS label FROM %s ORDER BY label" % (col, tbl))


# ---------- проверка введённых данных ----------
def raw_from_form(key, form):
    """Берёт из формы только нужные поля и убирает лишние пробелы."""
    return {f["name"]: str(form.get(f["name"]) or "").strip() for f in _check(key)["fields"]}


def parse_values(key, raw):
    """Проверяет данные из формы. Возвращает (данные, None) или (None, текст ошибки)."""
    cfg = _check(key)
    data = {}
    for f in cfg["fields"]:
        name, kind, label = f["name"], f["kind"], f["label"]
        s = raw.get(name, "")
        if s == "":
            if f["required"]:
                return None, "Заполните поле «%s»." % label.split(" (")[0]
            data[name] = None
            continue
        try:
            if kind == "number":
                n = Decimal(s.replace(",", ".").replace(" ", ""))
                if n < 0 or n >= Decimal(10) ** 10:
                    raise ValueError("number out of range")
                data[name] = n
            elif kind == "date":
                data[name] = date.fromisoformat(s)
            elif kind == "time":
                try:
                    data[name] = datetime.strptime(s, "%H:%M").time()
                except ValueError:
                    data[name] = datetime.strptime(s, "%H:%M:%S").time()
            elif kind == "ref":
                data[name] = int(s)
            else:
                data[name] = s[:2000]
        except (ValueError, InvalidOperation, ArithmeticError):
            return None, "Неверное значение в поле «%s»." % label.split(" (")[0]
    for first, second in cfg.get("date_pairs", []):
        if data.get(first) and data.get(second) and data[second] < data[first]:
            return None, "Конечная дата не может быть раньше начальной."
    return data, None


# ---------- запись ----------
def insert_row(key, data):
    cfg = _check(key)
    cols = [f["name"] for f in cfg["fields"]]
    sql = "INSERT INTO %s (%s) VALUES (%s) RETURNING id" % (key, ", ".join(cols), ", ".join(["%s"] * len(cols)))
    row = db_one(sql, [data[c] for c in cols])
    receipt = cfg.get("receipt")
    if receipt and not data.get("receipt_number"):
        number = "%s-%05d" % (receipt["prefix"], row["id"])  # номер чека создаётся автоматически
        db_all("UPDATE %s SET receipt_number = %%s WHERE id = %%s" % key, (number, row["id"]))


def update_row(key, rid, data):
    cols = [f["name"] for f in _check(key)["fields"]]
    sets = ", ".join("%s = %%s" % c for c in cols)
    db_all("UPDATE %s SET %s WHERE id = %%s" % (key, sets), [data[c] for c in cols] + [rid])


def delete_row(key, rid):
    _check(key)
    db_all("DELETE FROM %s WHERE id = %%s" % key, (rid,))


# ---------- данные для главной страницы ----------
def dashboard_totals():
    return db_one(
        "SELECT "
        "(SELECT COALESCE(SUM(amount), 0) FROM funding) AS funding, "
        "(SELECT COALESCE(SUM(quantity * unit_price), 0) FROM purchases) AS purchases, "
        "(SELECT COALESCE(SUM(price), 0) FROM rentals) AS rentals, "
        "(SELECT COUNT(*) FROM projects) AS projects, "
        "(SELECT COUNT(*) FROM teams) AS teams, "
        "(SELECT COUNT(*) FROM workers) AS workers"
    )


def dashboard_projects():
    return db_all(
        "SELECT p.id, p.name, p.status, "
        "COALESCE((SELECT SUM(quantity * unit_price) FROM purchases WHERE project_id = p.id), 0) AS purchases_sum, "
        "COALESCE((SELECT SUM(price) FROM rentals WHERE project_id = p.id), 0) AS rentals_sum "
        "FROM projects p ORDER BY p.id DESC"
    )
