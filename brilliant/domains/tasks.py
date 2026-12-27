"""Local planning, study logs, progress and RFC 5545 export."""

from argparse import Namespace
from datetime import datetime, timedelta
from pathlib import Path
from uuid import uuid4

from .common import changed, command, database, now, required, timestamp

SCHEMA = """
CREATE TABLE IF NOT EXISTS goals(name TEXT PRIMARY KEY, target INTEGER, plan TEXT);
CREATE TABLE IF NOT EXISTS tasks(
 id INTEGER PRIMARY KEY,uid TEXT UNIQUE,title TEXT,due TEXT,minutes INTEGER,
 goal TEXT REFERENCES goals(name),completed TEXT);
CREATE TABLE IF NOT EXISTS sessions(
 id INTEGER PRIMARY KEY,goal TEXT REFERENCES goals(name),minutes INTEGER,ended TEXT,learning TEXT);
"""


def duration(value: int) -> int:
    if not 1 <= value <= 1440:
        raise ValueError("La duración en minutos debe estar entre 1 y 1440.")
    return value


def add(
    db, title: str, due: str | None, minutes: int = 30, goal: str | None = None
) -> int:
    return db.execute(
        "INSERT INTO tasks(uid,title,due,minutes,goal) VALUES(?,?,?,?,?)",
        (
            str(uuid4()),
            required(title),
            timestamp(due) if due else None,
            duration(minutes),
            goal,
        ),
    ).lastrowid


def fold(line: str) -> str:
    result = []
    segment = ""
    for char in line:
        if len((segment + char).encode("utf-8")) > 75:
            result.append(segment)
            segment = " "
        segment += char
    return "\r\n".join([*result, segment])


def export(db, path: Path) -> dict:
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Brilliant//Planner//ES"]
    count = 0
    for row in db.execute(
        "SELECT * FROM tasks WHERE due IS NOT NULL AND completed IS NULL ORDER BY due"
    ):
        summary = (
            row["title"]
            .replace("\\", "\\\\")
            .replace("\r", "")
            .replace("\n", "\\n")
            .replace(",", "\\,")
            .replace(";", "\\;")
        )
        lines.extend(
            [
                "BEGIN:VEVENT",
                "UID:" + row["uid"] + "@brilliant.local",
                "DTSTAMP:" + datetime.fromisoformat(now()).strftime("%Y%m%dT%H%M%SZ"),
                "DTSTART:"
                + datetime.fromisoformat(row["due"]).strftime("%Y%m%dT%H%M%SZ"),
                f"DURATION:PT{row['minutes']}M",
                "SUMMARY:" + summary,
                "END:VEVENT",
            ]
        )
        count += 1
    with path.open("xb") as f:
        f.write(
            ("\r\n".join(map(fold, [*lines, "END:VCALENDAR"])) + "\r\n").encode("utf-8")
        )
    return {"path": str(path), "events": count}


def agenda(db, start: str, days: int) -> dict:
    if not 1 <= days <= 366:
        raise ValueError("Elige de 1 a 366 días.")
    lower = datetime.fromisoformat(timestamp(start))
    upper = lower + timedelta(days=days)
    items = []
    busy_until = lower
    busy_id = None
    for row in db.execute(
        "SELECT id,title,due,minutes,goal FROM tasks WHERE completed IS NULL AND due>=? AND due<? ORDER BY due,id",
        ((lower - timedelta(days=1)).isoformat(), upper.isoformat()),
    ):
        begin = datetime.fromisoformat(row["due"])
        end = begin + timedelta(minutes=row["minutes"])
        if end <= lower:
            continue
        items.append(
            {
                **dict(row),
                "ends": end.isoformat(),
                "overlaps_with": busy_id if begin < busy_until else None,
            }
        )
        if end > busy_until:
            busy_until, busy_id = end, row["id"]
    return {"from": lower.isoformat(), "until": upper.isoformat(), "blocks": items}


def project_summary(args: Namespace, db) -> dict:
    from ..core import read

    project = read(args.home)["projects"].get(args.space)
    if not project:
        raise ValueError("Usa tasks --space NOMBRE project con un proyecto registrado.")
    total, completed = db.execute(
        "SELECT count(*),count(completed) FROM tasks"
    ).fetchone()
    pending = [
        dict(r)
        for r in db.execute(
            "SELECT id,title,due FROM tasks WHERE completed IS NULL ORDER BY due IS NULL,due,id LIMIT 5"
        )
    ]
    return {
        "project": args.space,
        "status": project["status"],
        "profiles": project["profiles"],
        "available_workflows": project["flows"],
        "total": total,
        "completed": completed,
        "completion_percent": round(completed * 100 / total, 2) if total else None,
        "next": pending,
    }


def handle(args: Namespace) -> dict | list:
    op = args.operation
    with database(args, "planner", SCHEMA) as db:
        if op == "agenda":
            return agenda(db, args.start or now(), args.days)
        if op == "project":
            return project_summary(args, db)
        if op == "add":
            return {"id": add(db, args.title, args.at, args.minutes, args.goal)}
        if op == "done":
            changed(
                db.execute(
                    "UPDATE tasks SET completed=? WHERE id=? AND completed IS NULL",
                    (now(), args.id),
                )
            )
        elif op == "move":
            changed(
                db.execute(
                    "UPDATE tasks SET due=? WHERE id=? AND completed IS NULL",
                    (timestamp(args.at), args.id),
                )
            )
        elif op == "goal":
            if args.minutes < 1:
                raise ValueError("Define un objetivo positivo en minutos.")
            db.execute(
                "INSERT INTO goals VALUES(?,?,?) ON CONFLICT(name) DO UPDATE SET target=excluded.target,plan=excluded.plan",
                (required(args.name), args.minutes, required(args.plan)),
            )
        elif op == "study":
            db.execute(
                "INSERT INTO sessions(goal,minutes,ended,learning) VALUES(?,?,?,?)",
                (args.goal, duration(args.minutes), now(), required(args.learning)),
            )
        elif op == "calendar":
            return export(db, Path(args.path))
        elif op == "list":
            return [
                dict(r)
                for r in db.execute(
                    "SELECT * FROM tasks WHERE completed IS NULL ORDER BY due IS NULL,due,id"
                )
            ]
        elif op == "weekly":
            end = now()
            start = (datetime.fromisoformat(end) - timedelta(days=7)).isoformat()
            sessions = [
                dict(r)
                for r in db.execute(
                    "SELECT * FROM sessions WHERE ended BETWEEN ? AND ?", (start, end)
                )
            ]
            goals = [
                dict(r)
                for r in db.execute("""
                SELECT g.*,coalesce(sum(s.minutes),0) AS spent FROM goals g
                LEFT JOIN sessions s ON g.name=s.goal GROUP BY g.name""")
            ]
            return {
                "since": start,
                "until": end,
                "study_minutes": sum(s["minutes"] for s in sessions),
                "sessions": sessions,
                "goals_all_time": [
                    {**g, "percent": round(g["spent"] * 100 / g["target"], 2)}
                    for g in goals
                ],
                "completed": [
                    r[0]
                    for r in db.execute(
                        "SELECT title FROM tasks WHERE completed BETWEEN ? AND ?",
                        (start, end),
                    )
                ],
                "overdue": [
                    r[0]
                    for r in db.execute(
                        "SELECT title FROM tasks WHERE completed IS NULL AND due<?",
                        (end,),
                    )
                ],
            }
    return {"saved": op}


def register(group):
    command(
        group,
        "agenda",
        "Ver bloques y solapamientos en UTC",
        handle,
        "--start",
        ("--days", {"type": int, "default": 7}),
    )
    command(
        group,
        "project",
        "Consultar progreso y flujos del proyecto del mismo nombre",
        handle,
    )
    command(
        group,
        "add",
        "Añadir tarea con bloque horario opcional",
        handle,
        "title",
        "--at",
        "--goal",
        ("--minutes", {"type": int, "default": 30}),
    )
    command(group, "move", "Reprogramar una tarea", handle, "id", "at")
    command(group, "done", "Cerrar una tarea", handle, "id")
    command(group, "list", "Listar pendientes", handle)
    command(
        group, "calendar", "Crear archivo ICS de bloques pendientes", handle, "path"
    )
    command(
        group,
        "goal",
        "Definir plan de estudio y meta en minutos",
        handle,
        "name",
        ("minutes", {"type": int}),
        "plan",
    )
    command(
        group,
        "study",
        "Registrar minutos y aprendizaje",
        handle,
        "goal",
        ("minutes", {"type": int}),
        "learning",
    )
    command(
        group, "weekly", "Revisar los últimos siete días y avance acumulado", handle
    )
