"""Private COP ledger. No payment providers or outgoing requests."""

import hashlib
import sqlite3
from argparse import Namespace
from datetime import date
from pathlib import Path

from .common import (
    changed,
    command,
    cop,
    database,
    money,
    read_small,
    require_approval,
    required,
    rows,
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS ledger(
 id INTEGER PRIMARY KEY, ref TEXT UNIQUE, day TEXT, memo TEXT, amount INTEGER, category TEXT);
CREATE TABLE IF NOT EXISTS budgets(month TEXT, category TEXT, amount INTEGER, UNIQUE(month,category));
CREATE TABLE IF NOT EXISTS rules(term TEXT PRIMARY KEY, category TEXT);
CREATE TABLE IF NOT EXISTS targets(kind TEXT,name TEXT,target INTEGER,current INTEGER,UNIQUE(kind,name));
"""


def month_key(value: str) -> str:
    return date.fromisoformat(value + "-01").isoformat()[:7]


def ingest(db: sqlite3.Connection, path: Path) -> dict:
    data = read_small(path)
    fingerprint = hashlib.sha256(data).hexdigest()
    rules = db.execute(
        "SELECT * FROM rules ORDER BY length(term) DESC, term"
    ).fetchall()
    records = rows(data, {"date", "description", "amount"})
    added = 0
    for index, row in enumerate(records, 1):
        day = date.fromisoformat(row["date"]).isoformat()
        memo = required(row["description"])
        amount = money(row["amount"], signed=True)
        if row.get("currency", "COP").strip().upper() != "COP":
            raise ValueError(
                "Convierte y verifica la moneda antes de importar. Solo COP."
            )
        category = row.get("category", "").strip() or next(
            (label for term, label in rules if term in memo.casefold()), "Sin categoría"
        )
        ref = (
            "id:" + required(row["id"])
            if "id" in row
            else f"file:{fingerprint}:{index}"
        )
        previous = db.execute(
            "SELECT day,memo,amount FROM ledger WHERE ref=?", (ref,)
        ).fetchone()
        if previous is not None:
            if tuple(previous) != (day, memo, amount):
                raise ValueError(
                    f"El identificador de la fila {index} ya tiene otro movimiento."
                )
            continue
        db.execute(
            "INSERT INTO ledger(ref,day,memo,amount,category) VALUES(?,?,?,?,?)",
            (ref, day, memo, amount, category),
        )
        added += 1
    return {
        "inserted": added,
        "duplicates": len(records) - added,
        "sha256": fingerprint,
        "deduplication": "id" if "id" in records[0] else "exact file and row only",
    }


def report(db: sqlite3.Connection, month: str, months: int) -> dict:
    if not 0 <= months <= 120:
        raise ValueError("El horizonte debe estar entre 0 y 120 meses.")
    budget = dict(
        db.execute("SELECT category,amount FROM budgets WHERE month=?", (month,))
    )
    totals = {category: [0, 0] for category in budget}
    count = 0
    for category, amount in db.execute(
        "SELECT category,amount FROM ledger WHERE substr(day,1,7)=?", (month,)
    ):
        totals.setdefault(category, [0, 0])[int(amount < 0)] += abs(amount)
        count += 1
    income = sum(v[0] for v in totals.values())
    expense = sum(v[1] for v in totals.values())
    result = {
        "currency": "COP",
        "month": month,
        "recorded": {
            "transactions": count,
            "income": cop(income),
            "expenses": cop(expense),
            "cash_flow": cop(income - expense),
            "categories": {
                category: {
                    "income": cop(inc),
                    "expenses": cop(out),
                    "budget": cop(budget[category]) if category in budget else None,
                    "available": cop(budget[category] - out)
                    if category in budget
                    else None,
                }
                for category, (inc, out) in sorted(totals.items())
            },
        },
        "current_snapshots": [
            {
                "kind": kind,
                "name": name,
                "target": cop(target),
                "current": cop(current),
                "remaining": cop(
                    current if kind == "debt" else max(0, target - current)
                ),
            }
            for kind, name, target, current in db.execute(
                "SELECT * FROM targets ORDER BY kind,name"
            )
        ],
    }
    if months and count:
        result["scenario"] = {
            "assumption": "Se repite el flujo observado sin ajustes, intereses ni saldo inicial.",
            "months": months,
            "cumulative_cash_flow": cop((income - expense) * months),
        }
    return result


def handle(args: Namespace) -> dict | list:
    op = args.operation
    if op == "credit":
        return {
            "currency": "COP",
            "checklist": [
                "Compara tasas efectivas anuales para la misma modalidad y plazo.",
                "Suma cuotas, seguros, comisiones y gastos. Distingue capital e intereses.",
                "Verifica la certificación vigente para la fecha y modalidad en la Superintendencia Financiera.",
                "Para convertir EA a tasa mensual usa (1 + EA decimal)^(1/12) - 1.",
            ],
            "source": "https://www.superfinanciera.gov.co/",
            "rates_included": False,
        }
    require_approval(args)
    with database(args, "finance", SCHEMA) as db:
        if op == "import":
            return ingest(db, Path(args.csv))
        if op == "rule":
            db.execute(
                "INSERT OR REPLACE INTO rules VALUES(?,?)",
                (required(args.term).casefold(), required(args.category)),
            )
        elif op == "categorize":
            changed(
                db.execute(
                    "UPDATE ledger SET category=? WHERE id=?",
                    (required(args.category), args.id),
                )
            )
        elif op == "budget":
            db.execute(
                "INSERT OR REPLACE INTO budgets VALUES(?,?,?)",
                (month_key(args.month), required(args.category), money(args.amount)),
            )
        elif op in {"goal", "debt"}:
            db.execute(
                "INSERT OR REPLACE INTO targets VALUES(?,?,?,?)",
                (op, required(args.name), money(args.target), money(args.current)),
            )
        elif op == "entries":
            return [
                {**dict(r), "amount": cop(r["amount"])}
                for r in db.execute(
                    "SELECT id,day,memo,amount,category FROM ledger WHERE substr(day,1,7)=? ORDER BY day,id",
                    (month_key(args.month),),
                )
            ]
        else:
            result = report(db, month_key(args.month), args.months)
            if args.html:
                from .dashboard import save_report

                save_report(Path(args.html), result)
                result["file"] = args.html
            return result
    return {"saved": op}


def register(group):
    command(group, "credit", "Guía educativa sobre crédito colombiano", handle)
    command(group, "import", "Importar CSV en COP", handle, "csv")
    command(
        group,
        "rule",
        "Asignar categoría por coincidencia en próximas importaciones",
        handle,
        "term",
        "category",
    )
    command(
        group, "entries", "Inspeccionar movimientos de un mes YYYY-MM", handle, "month"
    )
    command(
        group, "categorize", "Corregir categoría por ID local", handle, "id", "category"
    )
    command(
        group,
        "budget",
        "Fijar tope de gastos YYYY-MM",
        handle,
        "month",
        "category",
        "amount",
    )
    command(
        group,
        "goal",
        "Registrar meta y ahorro actual",
        handle,
        "name",
        "target",
        "current",
    )
    command(
        group,
        "debt",
        "Registrar capital inicial y saldo pendiente",
        handle,
        "name",
        "target",
        "current",
    )
    command(
        group,
        "report",
        "Ver flujo mensual y proyección opcional",
        handle,
        "month",
        ("--months", {"type": int, "default": 0}),
        ("--html", {"help": "Guardar tablero privado en archivo .html nuevo"}),
    )
