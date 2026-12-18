# -*- coding: utf-8 -*-
"""
main.py — ГЛАВНЫЙ ФАЙЛ.

Как устроен проект (все файлы лежат в одной папке):
  main.py          —   запуск сайта (этот файл)
  config.py        —   настройки: пароль/порт базы, порт сайта
  schema.py        —   SQL-таблицы
  database.py      —   связь с PostgreSQL (pgAdmin 4).
  auth.py          —   пароли, вход, сессии
  tables.py        —   описание разделов (поля, статусы, чеки)
  crud.py          —   добавить / прочитать / изменить / удалить + проверка данных
  helpers.py       —   мелкие помощники для вывода
  styles.py        —   оформление (CSS)
  views.py         —   HTML-страницы
  pages_login.py   —   адреса: /login, /register, /logout
  pages_main.py    —   адреса: главная, разделы, чеки
  backup.py        —   РЕЗЕРВНОЕ КОПИРОВАНИЕ БАЗЫ ДАННЫХ В JSON.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

import backup
import pages_login
import pages_main
from config import HOST, PORT
from database import init_db


@asynccontextmanager
async def lifespan(app):
    try:
        init_db()
    except Exception as e:
        print("НЕ УДАЛОСЬ ПОДКЛЮЧИТЬСЯ К БАЗЕ ДАННЫХ:", e)
        print("Проверьте: запущен ли PostgreSQL, создана ли база construction_db, "
              "верны ли пароль и порт в config.py.")
        raise
    yield


app = FastAPI(title="Строительство объектов", lifespan=lifespan)
app.include_router(pages_login.router)
app.include_router(pages_main.router)
app.include_router(backup.router)



if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host=HOST, port=PORT)
