# -*- coding: utf-8 -*-
"""
tables.py — ОПИСАНИЕ РАЗДЕЛОВ САЙТА.
"""

STATUS_PROJECT = ["Планируется", "В работе", "Приостановлен", "Завершён"]
STATUS_TEAM = ["Активна", "На перерыве", "Расформирована"]
STATUS_WORKER = ["Работает", "В отпуске", "На больничном", "Уволен"]
STATUS_ATTENDANCE = ["Пришёл", "Опоздал", "Не пришёл", "Больничный", "Отпуск"]
ROLES = ["Прораб", "Каменщик", "Плотник", "Бетонщик", "Арматурщик", "Электрик", "Сантехник",
         "Сварщик", "Штукатур", "Маляр", "Кровельщик", "Крановщик", "Разнорабочий"]
UNITS = ["шт.", "кг", "т", "м", "м²", "м³", "л", "мешок", "упаковка"]


def F(name, label, kind="text", required=False, options=None, ref=None, default=None):
    """Одно поле таблицы.
    kind: text, textarea, number, date, time,
          select (выбор из списка), ref (выбор записи из другой таблицы)."""
    return {"name": name, "label": label, "kind": kind, "required": required,
            "options": options, "ref": ref, "default": default}


TABLES = {
    "company": {
        "title": "Компании",
        "hint": "Название компании и кто её финансирует.",
        "fields": [
            F("name", "Название компании", required=True),
            F("financer", "Кто финансирует"),
            F("description", "Описание", "textarea"),
        ],
    },
    "projects": {
        "title": "Объекты",
        "hint": "Адрес, сроки и статус каждого строительного объекта.",
        "fields": [
            F("company_id", "Компания", "ref", ref=("company", "name")),
            F("name", "Название объекта", required=True),
            F("address", "Адрес"),
            F("description", "Описание", "textarea"),
            F("start_date", "Дата начала", "date"),
            F("end_date", "Дата окончания", "date"),
            F("status", "Статус", "select", True, options=STATUS_PROJECT),
        ],
        "date_pairs": [("start_date", "end_date")],
    },
    "teams": {
        "title": "Команды",
        "hint": "Бригады и их статус.",
        "fields": [
            F("name", "Название команды", required=True),
            F("status", "Статус", "select", True, options=STATUS_TEAM),
        ],
    },
    "workers": {
        "title": "Рабочие",
        "hint": "Рабочие, их роль (прораб, каменщик...), телефон, команда и статус.",
        "fields": [
            F("team_id", "Команда", "ref", ref=("teams", "name")),
            F("full_name", "ФИО", required=True),
            F("role", "Роль", required=True, options=ROLES),
            F("phone", "Телефон"),
            F("status", "Статус", "select", True, options=STATUS_WORKER),
        ],
    },
    "attendance": {
        "title": "Посещаемость",
        "hint": "Кто и когда пришёл на объект.",
        "fields": [
            F("worker_id", "Рабочий", "ref", True, ref=("workers", "full_name")),
            F("work_date", "Дата", "date", True, default="today"),
            F("arrival", "Приход", "time"),
            F("departure", "Уход", "time"),
            F("status", "Статус", "select", True, options=STATUS_ATTENDANCE),
            F("note", "Заметка"),
        ],
        "order": "t.work_date DESC, t.id DESC",
    },
    "purchases": {
        "title": "Покупки",
        "hint": "Купленные материалы и товары. На каждую покупку сохраняется чек.",
        "fields": [
            F("project_id", "Объект", "ref", ref=("projects", "name")),
            F("item_name", "Товар", required=True),
            F("quantity", "Количество", "number", True, default="1"),
            F("unit", "Единица", options=UNITS, default="шт."),
            F("unit_price", "Цена за единицу", "number", True, default="0"),
            F("supplier", "Поставщик"),
            F("purchase_date", "Дата покупки", "date", True, default="today"),
            F("receipt_number", "Номер чека (если пусто — создастся сам)"),
            F("receipt_note", "Примечание к чеку", "textarea"),
        ],
        "extra": [{"key": "total", "label": "Сумма", "sql": "t.quantity * t.unit_price", "kind": "number"}],
        "sum": ("total", "Итого по покупкам"),
        "receipt": {"prefix": "ПОК", "total": "total", "title": "Чек покупки"},
    },
    "rentals": {
        "title": "Аренда",
        "hint": "Аренда техники и оборудования и сколько она стоит. На каждую аренду сохраняется чек.",
        "fields": [
            F("project_id", "Объект", "ref", ref=("projects", "name")),
            F("equipment_name", "Техника / оборудование", required=True),
            F("lessor", "Арендодатель"),
            F("rent_from", "Аренда с", "date"),
            F("rent_to", "Аренда по", "date"),
            F("price", "Стоимость аренды", "number", True, default="0"),
            F("receipt_number", "Номер чека (если пусто — создастся сам)"),
            F("receipt_note", "Примечание к чеку", "textarea"),
        ],
        "extra": [{
            "key": "days", "label": "Дней",
            "sql": "CASE WHEN t.rent_from IS NOT NULL AND t.rent_to IS NOT NULL "
                   "THEN t.rent_to - t.rent_from + 1 END",
            "kind": "int",
        }],
        "date_pairs": [("rent_from", "rent_to")],
        "sum": ("price", "Итого по аренде"),
        "receipt": {"prefix": "АР", "total": "price", "title": "Чек аренды"},
    },
    "funding": {
        "title": "Финансирование",
        "hint": "Деньги, которые получила компания: кто дал и на что.",
        "fields": [
            F("company_id", "Компания", "ref", ref=("company", "name")),
            F("source_name", "Кто финансирует (источник)", required=True),
            F("amount", "Сумма", "number", True, default="0"),
            F("funding_date", "Дата", "date", True, default="today"),
            F("purpose", "На что (цель)"),
        ],
        "sum": ("amount", "Итого финансирования"),
    },
}

# Сообщения после действий (?msg=added в адресе)
MESSAGES = {
    "added": "Запись добавлена ✔",
    "updated": "Изменения сохранены ✔",
    "deleted": "Запись удалена ✔",
}
