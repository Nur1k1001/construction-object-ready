# -*- coding: utf-8 -*-
"""
helpers.py — МЕЛКИЕ ПОМОЩНИКИ для вывода значений на страницу.
"""


import html


def esc(value):
    """Защита: превращает опасные символы (<, >, ") в безопасный текст."""
    return html.escape("" if value is None else str(value))


def fmt(kind, v):
    """Красивый вывод значения: даты как 31.12.2026, деньги как 1 200.00."""
    if v is None or v == "":
        return "—"
    if kind == "date":
        return v.strftime("%d.%m.%Y")
    if kind == "time":
        return v.strftime("%H:%M")
    if kind == "number":
        return "{:,.2f}".format(v).replace(",", "\u00a0")
    return str(v)


def badge_class(value):
    """Цвет «значка» статуса: зелёный / жёлтый / красный / синий."""
    if value in ("В работе", "Активна", "Работает", "Пришёл"):
        return "ok"
    if value in ("Планируется", "На перерыве", "В отпуске", "Опоздал", "Отпуск"):
        return "warn"
    if value in ("Приостановлен", "Расформирована", "Уволен", "Не пришёл", "На больничном", "Больничный"):
        return "bad"
    return "done"


def value_text(f, row):
    """Значение поля как обычный текст (для таблицы и чека)."""
    v = row.get(f["name"])
    if f["kind"] == "ref":
        v = row.get(f["name"] + "__label")
    if v is None or v == "":
        return "—"
    if f["kind"] in ("date", "time", "number"):
        return fmt(f["kind"], v)
    return str(v)


def to_input(f, v):
    """Значение из базы -> строка для поля формы редактирования."""
    if v is None:
        return ""
    if f["kind"] == "date":
        return v.isoformat()
    if f["kind"] == "time":
        return v.strftime("%H:%M")
    if f["kind"] == "number":
        return format(v, "f")
    return str(v)
