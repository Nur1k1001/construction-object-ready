# -*- coding: utf-8 -*-
"""
pages_main.py — главная, разделы (список / добавить / изменить / удалить) и чеки.
"""

import psycopg2
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import RedirectResponse

import crud
import views
from auth import current_user, redirect_login
from helpers import to_input
from tables import TABLES

router = APIRouter()


def get_cfg(key):
    """Если такого раздела нет — показываем 404."""
    cfg = TABLES.get(key)
    if cfg is None:
        raise HTTPException(status_code=404, detail="Раздел не найден")
    return cfg


# ---------- главная ----------
@router.get("/")
def home(request: Request):
    user = current_user(request)
    if not user:
        return redirect_login()
    return views.home_page(user, crud.dashboard_totals(), crud.dashboard_projects())


# ---------- список раздела ----------
@router.get("/t/{key}")
def section_list(request: Request, key: str):
    user = current_user(request)
    if not user:
        return redirect_login()
    get_cfg(key)
    return views.list_page(user, key, crud.fetch_rows(key), msg=request.query_params.get("msg", ""))


# ---------- добавить ----------
@router.post("/t/{key}/add")
async def section_add(request: Request, key: str):
    user = current_user(request)
    if not user:
        return redirect_login()
    get_cfg(key)
    raw = crud.raw_from_form(key, await request.form())
    data, error = crud.parse_values(key, raw)
    if not error:
        try:
            crud.insert_row(key, data)
        except psycopg2.Error:
            error = "Не удалось сохранить. Проверьте выбранные значения."
    if error:
        return views.list_page(user, key, crud.fetch_rows(key), error=error, values=raw, status=400)
    return RedirectResponse("/t/%s?msg=added" % key, status_code=303)


# ---------- изменить ----------
@router.get("/t/{key}/{rid}/edit")
def section_edit_form(request: Request, key: str, rid: int):
    user = current_user(request)
    if not user:
        return redirect_login()
    cfg = get_cfg(key)
    row = crud.fetch_raw(key, rid)
    if not row:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    values = {f["name"]: to_input(f, row[f["name"]]) for f in cfg["fields"]}
    return views.edit_page(user, key, rid, values)


@router.post("/t/{key}/{rid}/edit")
async def section_edit_submit(request: Request, key: str, rid: int):
    user = current_user(request)
    if not user:
        return redirect_login()
    get_cfg(key)
    raw = crud.raw_from_form(key, await request.form())
    data, error = crud.parse_values(key, raw)
    if not error:
        try:
            crud.update_row(key, rid, data)
        except psycopg2.Error:
            error = "Не удалось сохранить. Проверьте выбранные значения."
    if error:
        return views.edit_page(user, key, rid, raw, error)
    return RedirectResponse("/t/%s?msg=updated" % key, status_code=303)


# ---------- удалить ----------
@router.post("/t/{key}/{rid}/delete")
def section_delete(request: Request, key: str, rid: int):
    user = current_user(request)
    if not user:
        return redirect_login()
    get_cfg(key)
    crud.delete_row(key, rid)
    return RedirectResponse("/t/%s?msg=deleted" % key, status_code=303)


# ---------- чек (покупки и аренда) ----------
@router.get("/t/{key}/{rid}/receipt")
def section_receipt(request: Request, key: str, rid: int):
    user = current_user(request)
    if not user:
        return redirect_login()
    cfg = get_cfg(key)
    if not cfg.get("receipt"):
        raise HTTPException(status_code=404, detail="Для этого раздела чеков нет")
    row = crud.fetch_full(key, rid)
    if not row:
        raise HTTPException(status_code=404, detail="Запись не найдена")
    return views.receipt_page(user, key, rid, row)
