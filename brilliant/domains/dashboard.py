"""Self-contained financial dashboard without scripts or external dependencies."""

import os
from decimal import Decimal
from html import escape
from pathlib import Path

STYLE = """
*{box-sizing:border-box}
body{background:#faf9f6;color:#182c27;font:1rem/1.5 system-ui,sans-serif;margin:0 auto;padding:5vw;max-width:1120px;font-variant-numeric:tabular-nums}
header,aside{display:flex;justify-content:space-between;gap:1rem;align-items:baseline;flex-wrap:wrap}
header{border-top:4px solid #182c27;padding:1rem 0;letter-spacing:.1em;font-size:.81rem}
h1{font:normal clamp(2rem,6vw,3.8rem)/1.1 Georgia,serif;letter-spacing:-.03em;margin:1.4rem 0 .4rem}
h2{font-size:1.1rem;margin:2.5rem 0 .75rem}
p{margin:.4rem 0 1.4rem;color:#4b5d58}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(230px,100%),1fr));border:1px solid #c9d1cb;background:#c9d1cb;gap:1px}
article{padding:1rem;background:white;overflow-wrap:anywhere}
article:last-child{background:#143e35;color:#fff}
strong{display:block;font-size:1.45rem;margin-top:.3rem;letter-spacing:-.02em}
div{overflow:auto}
table{width:100%;border-collapse:collapse;text-align:right}
th,td{padding:.75rem;border-bottom:1px solid #ccd5cf;white-space:nowrap}
th{font-weight:550}
th:first-child{text-align:left;padding-left:0}
thead{background:#e8eee9}
thead th:first-child{padding-left:.5rem}
progress{display:block;width:100%;height:.6rem;accent-color:#287255}
.over{color:#99351e;font-weight:bold}
aside{border-left:3px solid #bca16c;padding:.6rem 1rem;background:#f2efe6;margin-top:2rem}
aside p{margin:.2rem 0}
footer{border-top:1px solid #ccd5cf;margin-top:3rem;padding:1rem 0;font-size:.85rem}
@media print{body{padding:0}tr,aside{break-inside:avoid}div{overflow:visible}article:last-child{background:white;color:black}}
"""


def fmt(value: str | None) -> str:
    if value is None:
        return "—"
    return f"{Decimal(value):,.2f}".translate(str.maketrans(",.", ".,"))


def save_report(path: Path, data: dict) -> None:
    if path.suffix.lower() != ".html":
        raise ValueError("Choose a new .html file for the dashboard.")
    record = data["recorded"]
    title = "Cash flow · " + escape(data["month"])
    parts = [
        f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>
<style>{STYLE}</style></head><body><header><b>BRILLIANT</b><span>PERSONAL FINANCE · COP</span></header>
<main><h1>{title}</h1><p>{record["transactions"]} recorded transactions · Colombian pesos</p>"""
    ]
    if not record["transactions"]:
        parts.append("<p>No transactions imported for this month.</p>")
    parts.append("<section aria-label='Recorded cash flow'>")
    for label, key in (
        ("Income", "income"),
        ("Expenses", "expenses"),
        ("Net flow", "cash_flow"),
    ):
        parts.append(f"<article>{label}<strong>{fmt(record[key])}</strong></article>")
    parts.append("</section>")
    if record["categories"]:
        parts.append("""<h2>Monthly budget</h2><div><table aria-label="Monthly budget"><thead>
<tr><th>Category</th><th>Income</th><th>Expenses</th><th>Limit</th><th>Available</th></tr></thead><tbody>""")
        for name, row in sorted(
            record["categories"].items(),
            key=lambda item: Decimal(item[1]["expenses"]),
            reverse=True,
        ):
            spent = Decimal(row["expenses"])
            limit = Decimal(row["budget"] or 0)
            bar = ""
            if limit > 0:
                pct = min(100, spent * 100 / limit)
                bar = f'<progress aria-label="Budget usage" max="100" value="{pct}"></progress>'
            over = ' class="over"' if row["budget"] and spent > limit else ""
            parts.append(f"""<tr><th scope="row">{escape(name)}</th><td>{fmt(row["income"])}</td>
<td>{fmt(row["expenses"])}</td><td>{fmt(row["budget"])}{bar}</td><td{over}>{fmt(row["available"])}</td></tr>""")
        parts.append(
            "</tbody></table></div><p>— No limit set. A negative available balance means spending exceeded the limit.</p>"
        )
    if data["current_snapshots"]:
        parts.append("""<h2>Current balances</h2><p>These balances were entered manually and are independent of the selected month.</p>
<div><table aria-label="Current balances"><thead><tr><th>Name</th><th>Type</th><th>Goal or initial principal</th><th>Current balance</th><th>Remaining</th></tr></thead><tbody>""")
        for row in data["current_snapshots"]:
            label = "Debt" if row["kind"] == "debt" else "Savings"
            parts.append(f"""<tr><th scope="row">{escape(row["name"])}</th><td>{label}</td>
<td>{fmt(row["target"])}</td><td>{fmt(row["current"])}</td><td>{fmt(row["remaining"])}</td></tr>""")
        parts.append("</tbody></table></div>")
    if scenario := data.get("scenario"):
        parts.append(f"""<aside><div>Projected cumulative cash flow · {scenario["months"]} months
<p>{escape(scenario["assumption"])}</p></div><strong>{fmt(scenario["cumulative_cash_flow"])}</strong></aside>""")
    parts.append(
        "</main><footer>Private report · Local data · Confirm that the records cover the full period before interpreting the results.</footer></body></html>"
    )
    with path.open("x", encoding="utf-8") as f:
        if os.name != "nt":
            os.fchmod(f.fileno(), 0o600)
        f.write("\n".join(parts))
