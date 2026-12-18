# -*- coding: utf-8 -*-
"""
backup.py — РЕЗЕРВНОЕ КОПИРОВАНИЕ БАЗЫ ДАННЫХ В JSON.
"""

import json
from datetime import datetime

from fastapi import APIRouter, Request
from fastapi.responses import Response

from auth import current_user, redirect_login
from database import db_all

router = APIRouter()

# Все рабочие таблицы из schema.py (без sessions)
BACKUP_TABLES = [
    "users",
    "company",
    "projects",
    "teams",
    "workers",
    "attendance",
    "purchases",
    "rentals",
    "funding",
]


@router.get("/backup")
def download_backup(request: Request):
    user = current_user(request)
    if not user:
        return redirect_login()

    data = {
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "tables": {},
    }

    for table in BACKUP_TABLES:
        data["tables"][table] = db_all(f"SELECT * FROM {table} ORDER BY id;")

    payload = json.dumps(data, ensure_ascii=False, indent=2, default=str)
    filename = f"construction_backup_{datetime.now().strftime('%Y-%m-%d_%H-%M')}.json"

    return Response(
        content=payload,
        media_type="application/json; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
