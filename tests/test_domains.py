import argparse
import json
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from brilliant import domains
from brilliant.domains.http import request


@pytest.fixture()
def run(tmp_path):
    parser = argparse.ArgumentParser()
    parser.add_argument("--approve", action="store_true")
    domains.register(parser.add_subparsers(required=True))

    def invoke(*args):
        options = parser.parse_args([str(a) for a in args])
        options.home = tmp_path
        result = options.handler(options)
        json.dumps(result, allow_nan=False)
        return result

    return invoke


def test_ledger(run, tmp_path):
    with pytest.raises(PermissionError):
        run("finance", "report", "2026-12")
    f = tmp_path / "ledger.csv"
    f.write_text(
        "id,date,amount,description\n1,2026-12-01,12.34,work\n2,2026-12-03,-1.02,rice\n"
    )

    def fin(*args):
        return run("--approve", "finance", *args)

    fin("rule", "RICE", "food")
    fin("budget", "2026-12", "food", "5")
    fin("debt", "D", "12", "3.40")
    fin("goal", "G", "5", "1.21")
    assert fin("import", f)["inserted"] == 2
    assert fin("import", f)["duplicates"] == 2
    result = fin("report", "2026-12", "--months", "3")
    assert result["recorded"]["cash_flow"] == "11.32"
    assert result["recorded"]["categories"]["food"]["available"] == "3.98"
    assert [r["remaining"] for r in result["current_snapshots"]] == ["3.40", "3.79"]
    assert result["scenario"]["cumulative_cash_flow"] == "33.96"
    fin("categorize", 2, "groceries")
    assert fin("entries", "2026-12")[1]["category"] == "groceries"
    assert fin("--space", "alt", "entries", "2026-12") == []
    f.write_text(
        "id,date,amount,description\n3,2026-12-01,12.34,work\n2,2026-12-03,-1.00,rice\n"
    )
    with pytest.raises(ValueError):
        fin("import", f)
    assert len(fin("entries", "2026-12")) == 2


@pytest.mark.parametrize("amount", ["nan", "1.002", "1e3", "2,500", "-1", "Infinity"])
def test_bad_money(run, amount):
    with pytest.raises(ValueError):
        run("--approve", "finance", "budget", "2026-12", "food", amount)


def test_business(run):
    model = run("business", "model", "10", "4", "50", 10)["scenario_before_tax"]
    assert model["break_even_units"] == 9 and model["profit"] == "10.00"
    assert (
        run("business", "model", "1", "2", "4", 1)["scenario_before_tax"][
            "break_even_units"
        ]
        is None
    )
    run("business", "evidence", "interview", "observation", "unclear")
    run("--approve", "business", "deal", "A", "lead", "20")
    run("--approve", "business", "deal", "A", "won", "25")
    run("business", "plan", "problem", "description")
    review = run("--approve", "business", "review")
    assert review["closed_win_rate"] == 1
    assert review["stage_totals_cop"]["lead"] == "0.00"
    assert review["demand_signals"]["unclear"] == 1
    assert "problem" not in review["missing"]


def test_notebook(run, tmp_path):
    file = tmp_path / "doc.html"
    file.write_text("<h1>Hello</h1><script>evil()</script>")
    source = run("research", "import", file, "Doc")["id"]
    assert "evil" not in run("research", "find", "hello")[0]["excerpt"]
    with pytest.raises(ValueError):
        run("research", "note", source, "verified", "p1", "observation")
    run("research", "assess", source, "criteria")
    run("research", "note", source, "verified", "p1", "observation")
    run("research", "note", source, "interpretation", "p1", "inference")
    csv = tmp_path / "data.csv"
    csv.write_text("value\n2\n1\n4\n8\n")
    assert run("research", "stats", csv, "value")["computed"]["median"] == "3"
    other = run("research", "import", csv, "Data")["id"]
    run("research", "link", source, other, "supports")
    assert len(run("research", "graph")["edges"]) == 1
    out = tmp_path / "report.txt"
    assert (
        run("research", "review", "--out", out)["interpretation"][0]["body"]
        == "inference"
    )
    assert "observation [1, p1]" in out.read_text(encoding="utf-8")
    with pytest.raises(FileExistsError):
        run("research", "review", "--out", out)


def test_pdf(run, tmp_path):
    file = tmp_path / "doc.pdf"
    writer = PdfWriter()
    page = writer.add_blank_page(width=300, height=300)
    stream = DecodedStreamObject()
    stream.set_data(b"BT /F1 10 Tf 20 130 Td (Reference) Tj ET")
    page[NameObject("/Contents")] = writer._add_object(stream)
    font = DictionaryObject(
        {
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
        }
    )
    page[NameObject("/Resources")] = DictionaryObject(
        {NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})}
    )
    writer.write(file)
    run("research", "import", file, "paper")
    assert "[p. 1] Reference" in run("research", "find", "reference")[0]["excerpt"]


def test_calendar(run, tmp_path):
    run("tasks", "goal", "G", 100, "read")
    run("tasks", "study", "G", 25, "results")
    key = run(
        "tasks",
        "add",
        "é," * 50 + "\nEND:VEVENT",
        "--at",
        "2026-01-01T12:00-05:00",
        "--goal",
        "G",
    )["id"]
    out = tmp_path / "calendar.ics"
    run("tasks", "calendar", out)
    blocks = out.read_bytes().split(b"\r\n")
    assert all(len(line) <= 75 for line in blocks)
    assert blocks.count(b"END:VEVENT") == 1
    assert b"DTSTART:20260101T170000Z" in blocks
    run("tasks", "done", key)
    assert run("tasks", "weekly")["goals_all_time"][0]["percent"] == 25
    assert not run("tasks", "list")
    with pytest.raises(ValueError):
        run("tasks", "add", "oops", "--at", "2026-01-01T12:00")


def test_triggers(run):
    run("automation", "schedule", "2020-01-01T00:00Z", "A", "--repeat-days", "3")
    run("automation", "schedule", "2020-01-01T00:00Z", "B")
    assert len(run("automation", "tick")["tasks"]) == 2
    assert run("automation", "tick")["tasks"] == []
    rule = run("automation", "on", "inbox", "C")
    run("automation", "emit", "inbox", "ticket")
    assert run("automation", "emit", "inbox", "ticket")["duplicate"]
    run("automation", "stop", rule["id"])
    assert run("automation", "emit", "inbox", "ticket2")["tasks"] == []
    assert len(run("automation", "status")["recent"]) == len(run("tasks", "list")) == 3


@pytest.mark.parametrize(
    "url",
    [
        "https://127.0.0.1/",
        "https://[::1]/",
        "https://169.254.169.254/",
        "file:///x",
        "https://user:pw@example.org/",
    ],
)
def test_network_boundary(url):
    with pytest.raises(ValueError):
        request(url)


def test_gate(run, monkeypatch, tmp_path):
    with pytest.raises(ValueError):
        run("tasks", "--space", "../root", "list")
    with pytest.raises(PermissionError):
        run("automation", "webhook", "n8n", "missing")
    monkeypatch.delenv("BRILLIANT_N8N_WEBHOOK", raising=False)
    with pytest.raises(ValueError, match="BRILLIANT_N8N_WEBHOOK"):
        run("--approve", "automation", "webhook", "n8n", "missing")
    body = tmp_path / "body.json"
    body.write_text('{"test":true}')
    received = []

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            received.append(
                json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            )
            self.send_response(202)
            self.end_headers()

    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        monkeypatch.setenv(
            "BRILLIANT_N8N_WEBHOOK", f"http://127.0.0.1:{server.server_port}/hook"
        )
        worker = threading.Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            assert (
                run("--approve", "automation", "webhook", "n8n", body)["accepted_http"]
                == 202
            )
        finally:
            server.shutdown()
            worker.join(timeout=3)
    assert received == [{"test": True}]


@pytest.mark.parametrize(
    "command",
    [
        ["finance", "entries", "2026-12"],
        ["finance", "import", "ledger.csv"],
        ["finance", "goal", "travel", "1000", "0"],
        ["finance", "report", "2026-12", "--html", "out.html"],
        ["business", "deal", "account", "won", "42"],
        ["business", "review"],
        ["automation", "browser", "example.html", "h1"],
        ["automation", "webhook", "activepieces", "secret.json"],
        ["research", "web", "https://example.org/", "Site"],
        ["research", "papers", "private query"],
    ],
)
def test_sensitive_requires_explicit_approval(command, run, tmp_path):
    with pytest.raises(PermissionError):
        run(*command)
    assert not (tmp_path / "domains").exists()


def test_static_dashboard(run, tmp_path):
    out = tmp_path / "private.html"
    run(
        "--approve",
        "finance",
        "budget",
        "2026-12",
        "<script>alert(0)</script>",
        "500.00",
    )
    run("--approve", "finance", "goal", "<img>", "500.00", "2")
    run("--approve", "finance", "report", "2026-12", "--html", out)
    body = out.read_text(encoding="utf-8")
    assert '<html lang="en">' in body
    assert "Cash flow · 2026-12" in body and "Current balances" in body
    assert (
        "default-src 'none'" in body and "<script>" not in body and "<img>" not in body
    )
    assert "&lt;script&gt;" in body and "500,00" in body
    with pytest.raises(FileExistsError):
        run("--approve", "finance", "report", "2026-12", "--html", out)


def test_productivity_integration(run, tmp_path):
    from brilliant.core import empty, save

    state = empty()
    state["projects"]["workshop"] = {
        "status": "active",
        "profiles": ["productivity"],
        "flows": ["plan"],
    }
    save(tmp_path, state)

    def local(*args):
        return run("tasks", "--space", "workshop", *args)

    local("add", "prep", "--at", "2026-12-02T23:45Z")
    local("add", "review", "--at", "2026-12-03T00:10Z")
    local("add", "release", "--at", "2026-12-03T00:40Z")
    plan = local("agenda", "--start", "2026-12-03T00:00Z", "--days", 1)
    assert [r["overlaps_with"] for r in plan["blocks"]] == [None, 1, None]
    local("done", "1")
    report = local("project")
    assert report["completion_percent"] == 33.33
    assert report["next"][0]["title"] == "review"
    assert report["available_workflows"] == ["plan"]


def test_encrypted_domain_migration(monkeypatch, tmp_path):
    import secrets
    from contextlib import redirect_stdout
    from io import StringIO

    from brilliant.cli import main

    monkeypatch.setenv("BRILLIANT_PASSPHRASE", secrets.token_hex(32))
    home = tmp_path / "original"
    target = tmp_path / "migrated"
    archive = tmp_path / "snapshot.brl"

    def call(folder, *args):
        out = StringIO()
        with redirect_stdout(out):
            status = main(
                ["--home", str(folder), "--json", "--approve", *map(str, args)]
            )
        assert status == 0, out.getvalue()
        return json.loads(out.getvalue())

    call(home, "init", "--level", "minimal")
    call(home, "finance", "budget", "2026-12", "food", "55")
    call(home, "tasks", "add", "Review")
    call(home, "business", "deal", "A", "proposal", "599")
    call(home, "research", "cite", "doc", "title", "reference")
    call(home, "backup", "create", archive)
    call(target, "backup", "restore", archive)
    for args in [
        ("tasks", "list"),
        ("business", "review"),
        ("research", "review"),
        ("finance", "report", "2026-12"),
    ]:
        assert call(home, *args) == call(target, *args)
