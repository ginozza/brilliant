"""Source-indexed notebook and reproducible literature review export."""

import hashlib
import io
import json
import re
import sqlite3
from argparse import Namespace
from decimal import Decimal
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode, urlsplit

from .common import (
    changed,
    command,
    database,
    now,
    read_small,
    require_approval,
    required,
    rows,
)
from .http import request

SCHEMA = """
CREATE TABLE IF NOT EXISTS sources(
 id INTEGER PRIMARY KEY,title TEXT,origin TEXT,accessed TEXT,digest TEXT,content TEXT,
 assessment TEXT, UNIQUE(origin,digest));
CREATE TABLE IF NOT EXISTS notes(
 id INTEGER PRIMARY KEY,source INTEGER REFERENCES sources(id),kind TEXT,body TEXT,locator TEXT);
CREATE TABLE IF NOT EXISTS edges(
 src INTEGER REFERENCES sources(id),dest INTEGER REFERENCES sources(id),relation TEXT,
 UNIQUE(src,dest,relation));
"""


class Plain(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.ignore = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "noscript", "svg"}:
            self.ignore += 1

    def handle_endtag(self, tag):
        if tag in {"script", "style", "noscript", "svg"}:
            self.ignore = max(0, self.ignore - 1)

    def handle_data(self, data):
        if not self.ignore:
            self.parts.append(data)


def extract(data: bytes, kind: str) -> str:
    if data.startswith(b"%PDF") or kind == "application/pdf":
        try:
            from pypdf import PdfReader
            from pypdf.errors import PyPdfError
        except ImportError:
            raise ValueError("Instala pypdf mediante uv sync.") from None

        try:
            pdf = PdfReader(io.BytesIO(data))
            if len(pdf.pages) > 300:
                raise ValueError("Divide el PDF en bloques de 300 páginas.")
            result = []
            length = 0
            for number, page in enumerate(pdf.pages, 1):
                body = page.extract_text() or ""
                length += len(body)
                if length > 2_000_000:
                    raise ValueError("Divide el documento en archivos menores.")
                if body.strip():
                    result.append(f"[p. {number}] " + body)
            if not result:
                raise ValueError(
                    "PDF sin texto extraíble. Aplica OCR antes de importar."
                )
            return "\n".join(result)
        except (PyPdfError, RuntimeError, OSError, KeyError, IndexError, TypeError):
            raise ValueError(
                "No se pudo leer el PDF. Revisa cifrado e integridad."
            ) from None
    text = data.decode("utf-8-sig")
    if kind == "text/html":
        parser = Plain()
        parser.feed(text)
        text = " ".join(" ".join(parser.parts).split())
    return required(text)


def papers(args: Namespace) -> dict:
    require_approval(args)
    params = {
        "query.bibliographic": required(args.query),
        "rows": 5,
        "select": "title,DOI,published,author,URL",
    }
    data, _ = request("https://api.crossref.org/works?" + urlencode(params))
    results = []
    for record in json.loads(data)["message"]["items"]:
        results.append(
            {
                "title": next(iter(record.get("title", [])), "Sin título"),
                "doi": record.get("DOI"),
                "url": record.get("URL"),
                "authors": [
                    a.get("family", a.get("name")) for a in record.get("author", [])
                ],
                "published": record.get("published", {}).get("date-parts"),
            }
        )
    return {"source": "Crossref", "accessed": now(), "metadata_only": results}


def ingest(db: sqlite3.Connection, args: Namespace) -> dict:
    if args.operation == "cite":
        origin = required(args.origin)
        data = required(args.abstract).encode("utf-8")
        kind = "text/plain"
    elif args.operation == "web":
        if urlsplit(args.url).query:
            raise ValueError("Usa un enlace permanente sin parámetros ni credenciales.")
        origin = args.url
        data, kind = request(origin)
        if kind not in {"text/html", "text/plain", "text/markdown"}:
            raise ValueError(
                "Para PDF descarga y revisa el documento antes de importarlo."
            )
    else:
        path = Path(args.file)
        data = read_small(path)
        origin = args.origin or path.name
        kind = {".html": "text/html", ".pdf": "application/pdf"}.get(
            path.suffix.lower(), "text/plain"
        )
    if "://" in origin:
        parsed = urlsplit(origin)
        if parsed.username is not None or parsed.query or parsed.fragment:
            raise ValueError(
                "Usa una referencia sin credenciales, parámetros ni fragmentos."
            )
    digest = hashlib.sha256(data).hexdigest()
    body = extract(data, kind)
    if len(body) > 2_000_000:
        raise ValueError("El documento supera los dos millones de caracteres.")
    db.execute(
        "INSERT OR IGNORE INTO sources(title,origin,accessed,digest,content) VALUES(?,?,?,?,?)",
        (required(args.title), origin, now(), digest, body),
    )
    key = db.execute(
        "SELECT id FROM sources WHERE origin=? AND digest=?", (origin, digest)
    ).fetchone()[0]
    return {
        "id": key,
        "sha256": digest,
        "characters": len(body),
        "words": len(body.split()),
        "origin": origin,
    }


def stats(args: Namespace) -> dict:
    data = read_small(Path(args.file))
    values = []
    for row in rows(data, {required(args.column)}):
        raw = row[args.column].strip()
        if not re.fullmatch(r"-?\d{1,14}(?:\.\d{1,8})?", raw):
            raise ValueError(
                "Se requiere una columna numérica completa con punto decimal."
            )
        values.append(Decimal(raw))
    values.sort()
    size = len(values)
    return {
        "source": Path(args.file).name,
        "sha256": hashlib.sha256(data).hexdigest(),
        "column": args.column,
        "computed": {
            "n": size,
            "min": str(values[0]),
            "max": str(values[-1]),
            "mean": str(sum(values) / size),
            "median": str((values[(size - 1) // 2] + values[size // 2]) / 2),
        },
    }


def review(db: sqlite3.Connection, args: Namespace) -> dict:
    sources = [
        dict(r)
        for r in db.execute(
            "SELECT id,title,origin,accessed,digest,assessment FROM sources ORDER BY id"
        )
    ]
    report = {"references": sources}
    sections = [
        ("verified", "Hechos verificados por el usuario"),
        ("interpretation", "Interpretaciones"),
        ("question", "Preguntas pendientes"),
    ]
    lines = ["Revisión de literatura · " + args.space, now()]
    for kind, title in sections:
        lines += ["", title]
        notes = [
            dict(r)
            for r in db.execute(
                "SELECT source,body,locator FROM notes WHERE kind=? ORDER BY id",
                (kind,),
            )
        ]
        report[kind] = notes
        for note in notes:
            lines.append(f"{note['body']} [{note['source']}, {note['locator']}]")
    lines += ["", "Referencias"]
    for r in sources:
        lines.append(
            f"[{r['id']}] {r['title']} · {r['origin']} · {r['accessed']} · SHA256 {r['digest']}"
        )
        lines.append("Evaluación del usuario · " + (r["assessment"] or "pendiente"))
    if args.out:
        with Path(args.out).open("x", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        report["file"] = args.out
    return report


def handle(args: Namespace) -> dict | list:
    op = args.operation
    if op == "web":
        require_approval(args)
    with database(args, "research", SCHEMA) as db:
        if op in {"import", "web", "cite"}:
            return ingest(db, args)
        if op == "assess":
            changed(
                db.execute(
                    "UPDATE sources SET assessment=? WHERE id=?",
                    (required(args.assessment), args.source),
                )
            )
        elif op == "note":
            if args.kind == "verified":
                record = db.execute(
                    "SELECT assessment FROM sources WHERE id=?", (args.source,)
                ).fetchone()
                if not record or not record[0]:
                    raise ValueError(
                        "Evalúa la fuente con assess antes de etiquetar un hecho como verificado."
                    )
            db.execute(
                "INSERT INTO notes(source,kind,body,locator) VALUES(?,?,?,?)",
                (args.source, args.kind, required(args.text), required(args.locator)),
            )
        elif op == "link":
            db.execute(
                "INSERT INTO edges VALUES(?,?,?)",
                (args.source, args.other, required(args.relation)),
            )
        elif op == "graph":
            return {
                "nodes": [dict(r) for r in db.execute("SELECT id,title FROM sources")],
                "edges": [dict(r) for r in db.execute("SELECT * FROM edges")],
            }
        elif op == "find":
            query = re.compile(re.escape(required(args.query)), re.IGNORECASE)
            matches = []
            for r in db.execute("SELECT id,title,content,origin FROM sources"):
                body = r["title"] + "\n" + r["content"]
                match = query.search(body)
                if match:
                    matches.append(
                        {
                            "id": r["id"],
                            "origin": r["origin"],
                            "excerpt": body[
                                max(0, match.start() - 120) : match.end() + 120
                            ],
                        }
                    )
                if len(matches) >= 20:
                    break
            return matches
        else:
            return review(db, args)
    return {"saved": op}


def register(group):
    command(
        group,
        "cite",
        "Registrar cita bibliográfica y resumen propio",
        handle,
        "origin",
        "title",
        "abstract",
    )
    command(group, "papers", "Buscar metadatos en Crossref", papers, "query")
    command(
        group,
        "web",
        "Guardar texto de una página HTTPS pública",
        handle,
        "url",
        "title",
    )
    command(
        group,
        "import",
        "Indexar PDF, HTML o texto UTF-8",
        handle,
        "file",
        "title",
        "--origin",
    )
    command(group, "find", "Buscar fragmentos de fuentes locales", handle, "query")
    command(
        group,
        "assess",
        "Evaluar autoridad, método y limitaciones",
        handle,
        "source",
        "assessment",
    )
    command(
        group,
        "note",
        "Añadir nota con localizador",
        handle,
        "source",
        ("kind", {"choices": ["verified", "interpretation", "question"]}),
        "locator",
        "text",
    )
    command(
        group, "link", "Conectar dos fuentes", handle, "source", "other", "relation"
    )
    command(group, "graph", "Exportar nodos y relaciones", handle)
    command(
        group,
        "stats",
        "Calcular descriptivos de una columna CSV",
        stats,
        "file",
        "column",
    )
    command(
        group, "review", "Crear informe y referencias en texto plano", handle, "--out"
    )
