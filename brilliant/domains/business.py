"""Founder notebook, deal stages and explicit unit-economics scenarios."""

from argparse import Namespace
from decimal import Decimal

from .common import command, cop, database, money, require_approval, required

SCHEMA = """
CREATE TABLE IF NOT EXISTS plan(section TEXT PRIMARY KEY, body TEXT);
CREATE TABLE IF NOT EXISTS evidence(id INTEGER PRIMARY KEY,source TEXT, observation TEXT, signal TEXT);
CREATE TABLE IF NOT EXISTS pipeline(deal TEXT PRIMARY KEY, stage TEXT, value INTEGER);
"""
SECTIONS = (
    "problem",
    "customer",
    "alternatives",
    "offer",
    "channels",
    "experiment",
    "requirements",
    "milestones",
    "launch",
    "risks",
    "metrics",
    "decision",
)
STAGES = ("lead", "qualified", "proposal", "won", "lost")


def model(args: Namespace) -> dict:
    price, variable, fixed = map(money, (args.price, args.variable, args.fixed))
    units = args.units
    if not 0 <= units <= 1_000_000_000:
        raise ValueError("El volumen debe estar entre cero y mil millones.")
    contribution = price - variable
    revenue = price * units
    profit = units * contribution - fixed
    breakeven = (fixed + contribution - 1) // contribution if contribution > 0 else None
    return {
        "currency": "COP",
        "assumptions": {
            "unit_price": cop(price),
            "unit_variable_cost": cop(variable),
            "fixed_cost": cop(fixed),
            "units": units,
        },
        "scenario_before_tax": {
            "revenue": cop(revenue),
            "profit": cop(profit),
            "contribution_per_unit": cop(contribution),
            "break_even_units": breakeven,
            "margin_percent": str(round(100 * Decimal(profit) / revenue, 2))
            if revenue
            else None,
        },
    }


def handle(args: Namespace) -> dict:
    op = args.operation
    if op in {"deal", "review"}:
        require_approval(args)
    with database(args, "business", SCHEMA) as db:
        if op == "plan":
            db.execute(
                "INSERT OR REPLACE INTO plan VALUES(?,?)",
                (args.section, required(args.text)),
            )
        elif op == "evidence":
            db.execute(
                "INSERT INTO evidence(source,observation,signal) VALUES(?,?,?)",
                (required(args.source), required(args.observation), args.signal),
            )
        elif op == "deal":
            db.execute(
                "INSERT OR REPLACE INTO pipeline VALUES(?,?,?)",
                (required(args.name), args.stage, money(args.amount)),
            )
        elif op == "review":
            plan = dict(db.execute("SELECT * FROM plan"))
            evidence = [dict(r) for r in db.execute("SELECT * FROM evidence")]
            deals = [dict(r) for r in db.execute("SELECT * FROM pipeline")]
            won = sum(r["stage"] == "won" for r in deals)
            closed = won + sum(r["stage"] == "lost" for r in deals)
            return {
                "hypotheses_and_plans": {k: plan.get(k) for k in SECTIONS},
                "missing": [k for k in SECTIONS if k not in plan],
                "user_observations": evidence,
                "demand_signals": {
                    s: sum(e["signal"] == s for e in evidence)
                    for s in ("supports", "contradicts", "unclear")
                },
                "opportunities_cop": [{**r, "value": cop(r["value"])} for r in deals],
                "stage_totals_cop": {
                    k: cop(sum(d["value"] for d in deals if d["stage"] == k))
                    for k in STAGES
                },
                "closed_win_rate": round(won / closed, 4) if closed else None,
            }
    return {"saved": op}


def register(group):
    command(
        group,
        "model",
        "Proyectar rentabilidad en COP",
        model,
        "price",
        "variable",
        "fixed",
        ("units", {"type": int}),
    )
    command(
        group,
        "plan",
        "Editar una sección del plan",
        handle,
        ("section", {"choices": SECTIONS}),
        "text",
    )
    command(
        group,
        "evidence",
        "Registrar evidencia atribuida de mercado",
        handle,
        "source",
        "observation",
        ("signal", {"choices": ["supports", "contradicts", "unclear"]}),
    )
    command(
        group,
        "deal",
        "Crear o actualizar una oportunidad comercial en COP",
        handle,
        "name",
        ("stage", {"choices": STAGES}),
        "amount",
    )
    command(
        group, "review", "Revisar plan, demanda y oportunidades comerciales", handle
    )
