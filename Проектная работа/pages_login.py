# -*- coding: utf-8 -*-
"""
pages_login.py — /login, /register, /logout.
"""

import re

from fastapi import APIRouter, Form, Request
from fastapi.responses import RedirectResponse
from psycopg2 import errors

from auth import check_password, current_user, end_session, hash_password, start_session
from database import db_one
from views import auth_page

router = APIRouter()

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


@router.get("/login")
def login_form(request: Request):
    if current_user(request):
        return RedirectResponse("/", status_code=303)
    return auth_page("login")


@router.post("/login")
def login_submit(email: str = Form(""), password: str = Form("")):
    email = email.strip().lower()
    user = db_one("SELECT id, password_hash FROM users WHERE email = %s", (email,))
    if not user or not check_password(password, user["password_hash"]):
        return auth_page("login", "Неверный email или пароль.", email, status=401)
    return start_session(user["id"])


@router.get("/register")
def register_form(request: Request):
    if current_user(request):
        return RedirectResponse("/", status_code=303)
    return auth_page("register")


@router.post("/register")
def register_submit(email: str = Form(""), password: str = Form(""), password2: str = Form("")):
    email = email.strip().lower()
    if not EMAIL_RE.match(email) or len(email) > 254:
        return auth_page("register", "Введите правильный email.", email, status=400)
    if len(password) < 6:
        return auth_page("register", "Пароль должен быть не короче 6 символов.", email, status=400)
    if len(password) > 128:
        return auth_page("register", "Пароль слишком длинный (максимум 128 символов).", email, status=400)
    if password != password2:
        return auth_page("register", "Пароли не совпадают.", email, status=400)
    if db_one("SELECT id FROM users WHERE email = %s", (email,)):
        return auth_page("register", "Этот email уже зарегистрирован. Попробуйте войти.", email, status=400)
    try:
        user = db_one(
            "INSERT INTO users (email, password_hash) VALUES (%s, %s) RETURNING id",
            (email, hash_password(password)),
        )
    except errors.UniqueViolation:
        return auth_page("register", "Этот email уже зарегистрирован. Попробуйте войти.", email, status=400)
    return start_session(user["id"])


@router.post("/logout")
def logout(request: Request):
    return end_session(request)
