"""Declarative task triggers and opt-in integrations. Never execute arbitrary commands."""

import json
import os
from argparse import Namespace
from datetime import datetime, timedelta
from pathlib import Path

from . import tasks
from .common import (
    changed,
    command,
    database,
    now,
    read_small,
    require_approval,
    required,
    rows,
    timestamp,
)
from .http import request

SCHEMA = (
    tasks.SCHEMA
    + """
CREATE TABLE IF NOT EXISTS rules(
 id INTEGER PRIMARY KEY, label TEXT, due TEXT, period INTEGER, event TEXT, active INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS runs(
 id INTEGER PRIMARY KEY, trigger INTEGER REFERENCES rules(id), instant TEXT, task INTEGER REFERENCES tasks(id));
CREATE TABLE IF NOT EXISTS events(name TEXT, external_id TEXT, UNIQUE(name,external_id));
"""
)


def webhook(args: Namespace) -> dict:
    require_approval(args)
    variable = "BRILLIANT_" + args.provider.upper() + "_WEBHOOK"
    url = os.getenv(variable)
    if not url:
        raise ValueError(f"Sin conexión. Define {variable} en el entorno.")
    body = read_small(Path(args.file), 250_000)
    if not isinstance(json.loads(body), dict):
        raise TypeError("El mensaje debe ser un objeto JSON.")
    try:
        _, status = request(url, body, local=True)
    except (ValueError, OverflowError, OSError):
        raise ValueError(
            "No se confirmó la entrega. Verifica el historial del proveedor antes de reintentar."
        ) from None
    return {"accepted_http": int(status), "provider": args.provider}


def browser(args: Namespace) -> dict:
    require_approval(args)
    try:
        from playwright.sync_api import Error, sync_playwright
    except ImportError:
        raise ValueError(
            "Instala playwright y ejecuta python -m playwright install chromium."
        ) from None
    html = read_small(Path(args.file), 1_000_000).decode("utf-8-sig")
    try:
        with sync_playwright() as p:
            instance = p.chromium.launch(headless=True, chromium_sandbox=True)
            page = instance.new_page(
                java_script_enabled=False, offline=True, service_workers="block"
            )
            page.route("**/*", lambda route: route.abort())
            page.set_default_timeout(5000)
            page.set_content(html)
            matches = page.locator("css=" + args.selector)
            count = matches.count()
            return {
                "count": count,
                "title": page.title(),
                "text": [
                    matches.nth(index).inner_text()[:500]
                    for index in range(min(count, 20))
                ],
            }
    except Error:
        raise ValueError(
            "Revisa el selector CSS y la instalación de Chromium con sandbox."
        ) from None


def handle(args: Namespace) -> dict:
    op = args.operation
    with database(args, "planner", SCHEMA) as db:
        if op == "schedule":
            if not 0 <= args.repeat_days <= 3650:
                raise ValueError("La repetición debe estar entre 0 y 3650 días.")
            row = db.execute(
                "INSERT INTO rules(label,due,period) VALUES(?,?,?)",
                (required(args.title), timestamp(args.at), args.repeat_days),
            )
            return {"id": row.lastrowid}
        if op == "on":
            row = db.execute(
                "INSERT INTO rules(label,event) VALUES(?,?)",
                (required(args.title), required(args.event)),
            )
            return {"id": row.lastrowid}
        if op == "stop":
            changed(
                db.execute(
                    "UPDATE rules SET active=0 WHERE id=? AND active=1", (args.id,)
                )
            )
            return {"stopped": args.id}
        if op == "status":
            return {
                "rules": [
                    dict(row) for row in db.execute("SELECT * FROM rules ORDER BY id")
                ],
                "recent": [
                    dict(row)
                    for row in db.execute(
                        "SELECT * FROM runs ORDER BY id DESC LIMIT 100"
                    )
                ],
            }
        if op == "csv":
            records = rows(read_small(Path(args.file)), {"title"})
            return {
                "tasks": [tasks.add(db, row["title"], row.get("at")) for row in records]
            }
        stamp = now()
        if op == "emit":
            result = db.execute(
                "INSERT OR IGNORE INTO events VALUES(?,?)",
                (required(args.event), required(args.key)),
            )
            if not result.rowcount:
                return {"tasks": [], "duplicate": True}
            rules = db.execute(
                "SELECT * FROM rules WHERE active=1 AND event=?", (args.event.strip(),)
            ).fetchall()
        else:
            rules = db.execute(
                "SELECT * FROM rules WHERE active=1 AND due<=?", (stamp,)
            ).fetchall()
        created = []
        for rule in rules:
            task = tasks.add(db, rule["label"], None)
            created.append(task)
            db.execute(
                "INSERT INTO runs(trigger,instant,task) VALUES(?,?,?)",
                (rule["id"], stamp, task),
            )
            if rule["period"]:
                period = timedelta(days=rule["period"])
                prev = datetime.fromisoformat(rule["due"])
                advance = (datetime.fromisoformat(stamp) - prev) // period + 1
                db.execute(
                    "UPDATE rules SET due=? WHERE id=?",
                    ((prev + advance * period).isoformat(), rule["id"]),
                )
            elif rule["due"]:
                db.execute("UPDATE rules SET active=0 WHERE id=?", (rule["id"],))
        return {"tasks": created}


def register(group):
    command(
        group,
        "schedule",
        "Programar creación de tarea",
        handle,
        "at",
        "title",
        ("--repeat-days", {"type": int, "default": 0}),
    )
    command(group, "tick", "Procesar reglas vencidas", handle)
    command(group, "on", "Crear una tarea por evento", handle, "event", "title")
    command(group, "emit", "Procesar evento con clave única", handle, "event", "key")
    command(group, "stop", "Desactivar regla", handle, "id")
    command(group, "status", "Ver reglas y ejecuciones recientes", handle)
    command(
        group,
        "csv",
        "Importar tareas de CSV con columna title y at opcional",
        handle,
        "file",
    )
    command(
        group,
        "webhook",
        "Enviar objeto JSON con aprobación",
        webhook,
        ("provider", {"choices": ["n8n", "activepieces", "api"]}),
        "file",
    )
    command(
        group,
        "browser",
        "Extraer contenido de HTML local con Chromium aislado",
        browser,
        "file",
        "selector",
    )
