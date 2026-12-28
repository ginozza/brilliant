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
                "Convert and verify currency before importing. COP only."
            )
        category = row.get("category", "").strip() or next(
            (label for term, label in rules if term in memo.casefold()), "Uncategorized"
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
                    f"Row {index} identifier already belongs to another transaction."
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
        raise ValueError("Horizon must be between 0 and 120 months.")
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
            "assumption": "Observed cash flow repeats without adjustments, interest, or opening balance.",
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
                "Compare effective annual rates for the same product type and term.",
                "Sum installments, insurance, fees, and charges. Separate principal from interest.",
                "Verify the current certification for the date and product type at Superintendencia Financiera.",
                "Convert the effective annual rate (EAR) to a monthly rate with (1 + decimal EAR)^(1/12) - 1.",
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
    command(group, "credit", "Educational guide on Colombian credit", handle)
    command(group, "import", "Import COP CSV", handle, "csv")
    command(
        group,
        "rule",
        "Assign category by match on future imports",
        handle,
        "term",
        "category",
    )
    command(
        group, "entries", "Inspect transactions for a YYYY-MM month", handle, "month"
    )
    command(
        group, "categorize", "Fix category by local ID", handle, "id", "category"
    )
    command(
        group,
        "budget",
        "Set spending limit YYYY-MM",
        handle,
        "month",
        "category",
        "amount",
    )
    command(
        group,
        "goal",
        "Record target and current savings",
        handle,
        "name",
        "target",
        "current",
    )
    command(
        group,
        "debt",
        "Record initial principal and remaining balance",
        handle,
        "name",
        "target",
        "current",
    )
    command(
        group,
        "report",
        "View monthly cash flow and optional projection",
        handle,
        "month",
        ("--months", {"type": int, "default": 0}),
        ("--html", {"help": "Save private dashboard to a new .html file"}),
    )
