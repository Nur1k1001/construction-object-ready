# -*- coding: utf-8 -*-
"""
views.py — HTML-СТРАНИЦА.
"""

from datetime import date
from decimal import Decimal

from fastapi.responses import HTMLResponse

from crud import ref_options
from helpers import badge_class, esc, fmt, value_text
from styles import CSS
from tables import MESSAGES, TABLES


# Общий каркас страницы (шапка + меню)

def layout(title, body, user=None, active=""):
    logo = '<span class="logo">🏗 Строительство объектов</span>'
    if user:
        links = ['<a href="/" class="%s">Главная</a>' % ("on" if active == "home" else "")]
        for key, cfg in TABLES.items():
            links.append('<a href="/t/%s" class="%s">%s</a>' % (key, "on" if active == key else "", esc(cfg["title"])))
        header = (
            '<header class="noprint">' + logo + "<nav>" + "".join(links) + "</nav>"
            '<div class="user">' + esc(user["email"]) +
            ' <a href="/backup" class="btn small light">Бэкап</a>' # БЭКАП
            '<form method="post" action="/logout"><button class="btn small light">Выйти</button></form></div></header>'
        )
    else:
        header = '<header class="noprint">' + logo + "</header>"
    return (
        "<!doctype html><html lang='ru'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width, initial-scale=1'>"
        "<title>" + esc(title) + "</title><style>" + CSS + "</style></head><body>"
        + header + "<main>" + body + "</main></body></html>"
    )


def page_response(title, body, user=None, active="", status=200):
    return HTMLResponse(layout(title, body, user, active), status_code=status)


# Вход и регистрация

def auth_page(mode, error="", email="", status=200):
    is_login = mode == "login"
    err = '<div class="alert error">' + esc(error) + "</div>" if error else ""
    if is_login:
        form = (
            "<h1>Вход</h1><p class='muted'>Войдите, чтобы работать с объектами.</p>" + err +
            '<form method="post" action="/login">'
            '<label>Email<input type="email" name="email" value="' + esc(email) + '" required autofocus></label>'
            '<label>Пароль<input type="password" name="password" required></label>'
            '<button class="btn">Войти</button></form>'
            '<p class="muted">Нет аккаунта? <a href="/register">Зарегистрироваться</a></p>'
        )
    else:
        form = (
            "<h1>Регистрация</h1><p class='muted'>Создайте аккаунт — это займёт полминуты.</p>" + err +
            '<form method="post" action="/register">'
            '<label>Email<input type="email" name="email" value="' + esc(email) + '" required autofocus></label>'
            '<label>Пароль (минимум 6 символов)<input type="password" name="password" minlength="6" required></label>'
            '<label>Повторите пароль<input type="password" name="password2" minlength="6" required></label>'
            '<button class="btn">Создать аккаунт</button></form>'
            '<p class="muted">Уже есть аккаунт? <a href="/login">Войти</a></p>'
        )
    title = "Вход" if is_login else "Регистрация"
    return page_response(title, '<div class="card auth">' + form + "</div>", status=status)


# Формы добавления / изменения

def initial_value(f, value):
    """Что показать в поле по умолчанию."""
    if value is not None:
        return value
    if f["kind"] == "date" and f["default"] == "today":
        return date.today().isoformat()
    if f["kind"] == "select":
        return f["default"] or f["options"][0]
    return f["default"] or ""


def render_field(f, value):
    value = initial_value(f, value)
    name, kind = f["name"], f["kind"]
    req = " required" if f["required"] else ""
    label = esc(f["label"]) + (" *" if f["required"] else "")
    hint = ""
    if kind == "textarea":
        control = '<textarea name="%s" rows="3">%s</textarea>' % (name, esc(value))
    elif kind == "select":
        options = list(f["options"])
        if value and value not in options:
            options.insert(0, value)
        opts = "".join(
            '<option value="%s"%s>%s</option>' % (esc(o), " selected" if o == value else "", esc(o)) for o in options
        )
        control = '<select name="%s">%s</select>' % (name, opts)
    elif kind == "ref":
        rows = ref_options(f)
        opts = "" if f["required"] else '<option value="">— не выбрано —</option>'
        opts += "".join(
            '<option value="%s"%s>%s</option>'
            % (r["id"], " selected" if str(r["id"]) == str(value) else "", esc(r["label"]))
            for r in rows
        )
        control = '<select name="%s"%s>%s</select>' % (name, req, opts)
        if not rows:
            hint = '<small class="muted">Сначала добавьте запись в разделе «%s».</small>' % esc(TABLES[f["ref"][0]]["title"])
    elif kind == "number":
        control = '<input type="number" name="%s" step="any" min="0" value="%s"%s>' % (name, esc(value), req)
    elif kind in ("date", "time"):
        control = '<input type="%s" name="%s" value="%s"%s>' % (kind, name, esc(value), req)
    else:
        list_attr, datalist = "", ""
        if f["options"]:
            list_attr = ' list="dl_%s"' % name
            datalist = '<datalist id="dl_%s">%s</datalist>' % (
                name, "".join('<option value="%s">' % esc(o) for o in f["options"]))
        control = '<input type="text" name="%s" value="%s"%s%s>%s' % (name, esc(value), req, list_attr, datalist)
    return "<label>" + label + control + hint + "</label>"


def render_form(key, action, values, button, cancel_url=""):
    fields = "".join(render_field(f, values.get(f["name"])) for f in TABLES[key]["fields"])
    cancel = '<a class="btn light" href="' + cancel_url + '">Отмена</a>' if cancel_url else ""
    return (
        '<form method="post" action="' + action + '" class="grid">' + fields +
        '<div class="actions"><button class="btn">' + esc(button) + "</button>" + cancel + "</div></form>"
    )


# Список записей раздела

def cell(f, row):
    text = value_text(f, row)
    if f["kind"] == "select":
        return '<span class="badge %s">%s</span>' % (badge_class(text), esc(text))
    if f["kind"] in ("text", "textarea") and len(text) > 40:
        return '<span title="%s">%s</span>' % (esc(text), esc(text[:40] + "…"))
    return esc(text)


def list_page(user, key, rows, error="", values=None, msg="", status=200):
    cfg = TABLES[key]

    notice = ""
    if msg in MESSAGES:
        notice = '<div class="alert ok">' + MESSAGES[msg] + "</div>"
    if error:
        notice = '<div class="alert error">' + esc(error) + "</div>"

    head = "".join("<th>%s</th>" % esc(f["label"].split(" (")[0]) for f in cfg["fields"])
    head += "".join("<th>%s</th>" % esc(e["label"]) for e in cfg.get("extra", []))
    head += "<th></th>"

    body_rows = []
    for r in rows:
        tds = "".join("<td>%s</td>" % cell(f, r) for f in cfg["fields"])
        for e in cfg.get("extra", []):
            tds += "<td>%s</td>" % esc(fmt(e["kind"], r[e["key"]]))
        buttons = ""
        if cfg.get("receipt"):
            buttons += '<a class="btn small light" href="/t/%s/%d/receipt">Чек</a> ' % (key, r["id"])
        buttons += '<a class="btn small light" href="/t/%s/%d/edit">Изменить</a> ' % (key, r["id"])
        buttons += (
            '<form method="post" action="/t/%s/%d/delete" onsubmit="return confirm(\'Удалить запись?\')">'
            '<button class="btn small danger">Удалить</button></form>' % (key, r["id"])
        )
        body_rows.append('<tr>%s<td class="row-actions">%s</td></tr>' % (tds, buttons))

    if rows:
        table = '<div class="table-wrap"><table><tr>' + head + "</tr>" + "".join(body_rows) + "</table></div>"
    else:
        table = '<p class="muted">Пока записей нет. Добавьте первую в форме выше.</p>'

    total_html = ""
    if cfg.get("sum") and rows:
        sum_key, sum_label = cfg["sum"]
        total = sum((r[sum_key] or 0 for r in rows), Decimal(0))
        total_html = '<p class="total">%s: <b>%s</b></p>' % (esc(sum_label), esc(fmt("number", total)))

    body = (
        '<div class="page-head"><h1>' + esc(cfg["title"]) + '</h1><p class="muted">' + esc(cfg["hint"]) + "</p></div>"
        + notice
        + '<div class="card"><h2>Добавить</h2>' + render_form(key, "/t/%s/add" % key, values or {}, "Добавить") + "</div>"
        + '<div class="card"><h2>Список (' + str(len(rows)) + ")</h2>" + table + total_html + "</div>"
    )
    return page_response(cfg["title"], body, user, key, status)


def edit_page(user, key, rid, values, error=""):
    cfg = TABLES[key]
    notice = '<div class="alert error">' + esc(error) + "</div>" if error else ""
    body = (
        '<div class="page-head"><h1>Изменить запись</h1><p class="muted">Раздел: ' + esc(cfg["title"]) + "</p></div>"
        + notice
        + '<div class="card">'
        + render_form(key, "/t/%s/%d/edit" % (key, rid), values, "Сохранить", "/t/" + key)
        + "</div>"
    )
    return page_response("Изменить", body, user, key, 400 if error else 200)


# Главная страница

def home_page(user, totals, projects):
    balance = totals["funding"] - totals["purchases"] - totals["rentals"]

    def stat(label, value, css=""):
        return '<div class="stat %s"><span>%s</span><b>%s</b></div>' % (css, esc(label), esc(value))

    stats = (
        '<div class="stats">'
        + stat("Получено финансирования", fmt("number", totals["funding"]))
        + stat("Потрачено на покупки", fmt("number", totals["purchases"]))
        + stat("Потрачено на аренду", fmt("number", totals["rentals"]))
        + stat("Остаток денег", fmt("number", balance), "bad" if balance < 0 else "")
        + stat("Объектов", totals["projects"])
        + stat("Команд", totals["teams"])
        + stat("Рабочих", totals["workers"])
        + "</div>"
    )

    if projects:
        rows = "".join(
            '<tr><td>%s</td><td><span class="badge %s">%s</span></td><td>%s</td><td>%s</td><td><b>%s</b></td></tr>'
            % (
                esc(p["name"]), badge_class(p["status"]), esc(p["status"]),
                esc(fmt("number", p["purchases_sum"])), esc(fmt("number", p["rentals_sum"])),
                esc(fmt("number", p["purchases_sum"] + p["rentals_sum"])),
            )
            for p in projects
        )
        per_project = (
            '<div class="table-wrap"><table><tr><th>Объект</th><th>Статус</th><th>Покупки</th><th>Аренда</th>'
            "<th>Всего расходов</th></tr>" + rows + "</table></div>"
        )
    else:
        per_project = '<p class="muted">Объектов пока нет. Добавьте первый в разделе «Объекты».</p>'

    links = "".join(
        '<a href="/t/%s"><b>%s</b><span>%s</span></a>' % (k, esc(c["title"]), esc(c["hint"])) for k, c in TABLES.items()
    )
    body = (
        '<div class="page-head"><h1>Строительство объектов</h1>'
        '<p class="muted">Учёт строительства: объекты, команды, рабочие, покупки, аренда техники и деньги на стройку.</p></div>'
        + stats
        + '<div class="card"><h2>Расходы по объектам</h2>' + per_project + "</div>"
        + "<h2>Разделы</h2>" + '<div class="links">' + links + "</div>"
    )
    return page_response("Главная", body, user, "home")


# Чек (покупки и аренда)

def receipt_page(user, key, rid, row):
    cfg = TABLES[key]
    rc = cfg["receipt"]
    number = row.get("receipt_number") or "%s-%05d" % (rc["prefix"], rid)

    lines = []
    for f in cfg["fields"]:
        if f["name"] in ("receipt_number", rc["total"]):
            continue
        lines.append((f["label"].split(" (")[0], value_text(f, row)))
    for e in cfg.get("extra", []):
        if e["key"] != rc["total"]:
            lines.append((e["label"], fmt(e["kind"], row[e["key"]])))
    rows = "".join('<tr><td>%s</td><td class="r">%s</td></tr>' % (esc(a), esc(b)) for a, b in lines)

    body = (
        '<div class="receipt"><h1>' + esc(rc["title"]) + " № " + esc(number) + "</h1>"
        '<p class="center muted">Строительство объектов</p>'
        "<table>" + rows + "</table>"
        '<div class="receipt-total"><span>ИТОГО</span><b>' + esc(fmt("number", row[rc["total"]])) + "</b></div></div>"
        '<p class="noprint" style="text-align:center">'
        '<button class="btn" onclick="window.print()">Печать</button> '
        '<a class="btn light" href="/t/' + key + '">Назад к списку</a></p>'
    )
    return page_response("Чек " + number, body, user, key)
