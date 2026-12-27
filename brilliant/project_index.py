"""Local E5 retrieval. A workspace never supplies another workspace's index."""

from __future__ import annotations

import hashlib
import io
import json
import os
import re
import sqlite3
import subprocess
import sys
import time
from contextlib import closing
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from filelock import FileLock, Timeout
from pathspec import GitIgnoreSpec

from .core import atomic, check, linked
from .retrieval import words
from .semantic import REV, encode

CACHE = Path.home() / ".cache" / "brilliant" / "projects"
MARKERS = (
    ".brilliant-root",
    ".git",
    ".hg",
    "pyproject.toml",
    "package.json",
    "Cargo.toml",
    "go.mod",
    "pom.xml",
    "build.gradle",
    "composer.json",
)
SKIP = set(
    "node_modules vendor target dist build out env venv __pycache__ private secrets credentials coverage cache generated backups logs".split()
)
EXT = set(
    "py js jsx ts tsx mjs cjs vue svelte java go rs c cc cpp cs h hpp swift rb php kt kts scala sql sh ps1 lua r dart css scss html md mdx txt rst adoc tex org pdf docx".split()
)
SENSITIVE = re.compile(
    r"(?i)(?:password|passwd|api[_-]?key|secret|token|clave|contraseña)\s*[:=]\s*['\"]?\S{6,}|-----BEGIN [^-\n]*PRIVATE KEY|(?:sk-|ghp_|github_pat_|AKIA)[\w-]{12,}|Bearer\s+[a-zA-Z0-9._-]{12,}"
)
LIMIT = 512 * 1024


def root_for(cwd):
    if not cwd or not Path(cwd).is_absolute():
        return None
    p = Path(cwd).resolve(strict=True)
    if not p.is_dir():
        return None
    for parent in [p, *p.parents]:
        if (
            parent == parent.parent
            or parent == Path.home()
            or parent.name.startswith(".")
            or parent.name.lower() in SKIP
        ):
            return None
        if (parent / ".brilliant-off").exists():
            return None
        if any((parent / k).exists() for k in MARKERS):
            return parent
    return None


def folder(root):
    root = Path(root).resolve(strict=True)
    check(root_for(root) == root, "Se requiere una raíz de proyecto habilitada")
    identity = json.dumps(
        [os.path.normcase(str(root)), root.stat().st_dev, root.stat().st_ino, REV, "v1"]
    )
    dest = CACHE / hashlib.sha256(identity.encode()).hexdigest()
    dest.mkdir(parents=True, mode=0o700, exist_ok=True)
    check(not linked(dest), "Índice redirigido")
    return dest


def disk_files(root):
    root = root.resolve(strict=True)

    def walk(directory, specs):
        specs = list(specs)
        for name in (".gitignore", ".brilliantignore"):
            p = directory / name
            if p.exists():
                if linked(p) or not p.is_file() or p.stat().st_size > LIMIT:
                    return
                specs.append(
                    (
                        directory,
                        GitIgnoreSpec.from_lines(
                            p.read_text("utf-8-sig", errors="replace").splitlines()
                        ),
                    )
                )
        for f in sorted(directory.iterdir()):
            name = f.name.lower()
            if (
                name.startswith(".")
                or name in SKIP
                or linked(f)
                or not f.resolve().is_relative_to(root)
            ):
                continue
            isdir = f.is_dir()
            if any(
                spec.match_file(f.relative_to(base).as_posix() + ("/" if isdir else ""))
                for base, spec in specs
            ):
                continue
            if isdir:
                if not any((f / k).exists() for k in (*MARKERS, ".brilliant-off")):
                    yield from walk(f, specs)
                continue
            if f.suffix.lower()[1:] not in EXT or not f.is_file():
                continue
            if re.search(
                r"(?i)(?:secret|password|credential|id_rsa|\.min\.|\.pem|\.key|\.env|financial|bank.statement|transaction|nomina)",
                name,
            ):
                continue
            size = 5 * 1024 * 1024 if f.suffix.lower() in {".pdf", ".docx"} else LIMIT
            st = f.stat()
            if st.st_nlink != 1 or st.st_size > size:
                continue
            with f.open("rb") as stream:
                raw = stream.read(size + 1)
            if len(raw) <= size:
                yield (
                    f.relative_to(root).as_posix(),
                    raw,
                    hashlib.sha256(raw).hexdigest(),
                )

    yield from walk(root, [])


def sections(name, raw):
    if name.lower().endswith(".pdf"):
        from pypdf import PdfReader

        pdf = PdfReader(io.BytesIO(raw), strict=True)
        if pdf.is_encrypted:
            return
        for i, page in enumerate(pdf.pages, 1):
            if i > 100:
                break
            yield f"p{i}", (page.extract_text() or "")[:30000]
    elif name.lower().endswith(".docx"):
        with ZipFile(io.BytesIO(raw)) as archive:
            if archive.getinfo("word/document.xml").file_size > 8_000_000:
                return
            xml = archive.read("word/document.xml")
            if b"<!DOCTYPE" in xml.upper():
                return
            tree = ElementTree.fromstring(xml)
            yield (
                "par",
                "\n".join(
                    "".join(p.itertext()) for p in tree.iter() if p.tag.endswith("}p")
                ),
            )
    elif b"\x00" not in raw:
        yield "L", raw.decode("utf-8-sig")


def chunks(name, raw):
    for prefix, body in sections(name, raw):
        if SENSITIVE.search(body):
            continue
        start = 0
        line = 1
        while start < len(body):
            end = min(start + 450, len(body))
            if end < len(body):
                cut = body.rfind("\n", start + 210, end)
                if cut != -1:
                    end = cut + 1
            part = body[start:end]
            n = part.count("\n")
            if part.strip():
                label = (
                    prefix
                    if prefix.startswith("p") and prefix != "par"
                    else f"{prefix}{line}-{line + n - int(part.endswith(chr(10)))}"
                )
                yield label, part.strip()
            line += n
            start = end


def database(dest):
    path = dest / "vectors.sqlite"
    if path.exists():
        check(not linked(path), "Base redirigida")
    db = sqlite3.connect(path, timeout=4)
    db.execute("PRAGMA journal_mode=WAL")
    db.execute("PRAGMA secure_delete=ON")
    db.executescript("""
    CREATE TABLE IF NOT EXISTS files(name TEXT PRIMARY KEY,digest TEXT,status TEXT);
    CREATE TABLE IF NOT EXISTS parts(name TEXT,idx INTEGER,loc TEXT,vec BLOB,PRIMARY KEY(name,idx));
    """)
    return db


def refresh(root, *, deadline=None):
    root = root.resolve(strict=True)
    dest = folder(root)
    with (
        FileLock(str(dest / "writer.lock"), timeout=30 if deadline is None else 0),
        closing(database(dest)) as db,
    ):
        known = dict(db.execute("SELECT name,digest FROM files WHERE status!='error'"))
        paths = {r[0] for r in db.execute("SELECT name FROM files")}
        seen = set()
        changed = 0
        for name, raw, digest in disk_files(root):
            # A partial first-turn pass must never prune unseen files.
            if deadline is not None and time.monotonic() >= deadline:
                return None
            seen.add(name)
            if known.get(name) == digest:
                continue
            changed += 1
            try:
                pieces = list(chunks(name, raw))
                status = "ok" if pieces else "excluded"
            except Exception:
                pieces = []
                status = "error"
            rows = []
            for base in range(0, len(pieces), 8):
                if deadline is not None and time.monotonic() >= deadline:
                    return None
                batch = pieces[base : base + 8]
                vectors = encode(
                    [
                        "passage: " + Path(name).name[:70] + "\n" + part
                        for _, part in batch
                    ]
                )
                rows.extend(
                    (name, base + i, loc, v.tobytes())
                    for i, ((loc, _), v) in enumerate(zip(batch, vectors))
                )
            with db:
                db.execute("DELETE FROM parts WHERE name=?", (name,))
                db.executemany("INSERT INTO parts VALUES(?,?,?,?)", rows)
                db.execute(
                    "INSERT OR REPLACE INTO files VALUES(?,?,?)", (name, digest, status)
                )
        with db:
            for name in paths - seen:
                db.execute("DELETE FROM parts WHERE name=?", (name,))
                db.execute("DELETE FROM files WHERE name=?", (name,))
        stats = {
            "changed": changed,
            "removed": len(paths - seen),
            "chunks": db.execute("SELECT count(*) FROM parts").fetchone()[0],
            "files": dict(
                db.execute("SELECT status,count(*) FROM files GROUP BY status")
            ),
        }
        atomic(dest / "status.json", json.dumps(dict(stats, time=time.time())))
        return stats


def search(root, query, *, sync=True, limit=4, excerpt=True):
    import numpy as np

    root = root.resolve(strict=True)

    if sync:
        refresh(root)
    dest = folder(root)
    if not (dest / "vectors.sqlite").exists():
        return []
    vector = encode(["query: " + query[:1200]])[0]
    terms = set(words(query))
    candidates = []
    with closing(database(dest)) as db:
        for name, raw, digest in disk_files(root):
            rows = db.execute(
                "SELECT idx,loc,vec FROM parts JOIN files USING(name) WHERE name=? AND digest=?",
                (name, digest),
            )
            for i, loc, blob in rows:
                score = float(np.frombuffer(blob, dtype="float32") @ vector)
                score += min(0.04, 0.015 * len(terms.intersection(words(name))))
                if score >= 0.78:
                    candidates.append((score, name, i, loc, digest))
    # Rerank a small shortlist with literal matches, without storing a text index.
    ranked = []
    decoded = {}
    for score, name, i, loc, digest in sorted(candidates, reverse=True)[:36]:
        if name not in decoded:
            path = root / name
            if (
                not path.is_file()
                or linked(path)
                or not path.resolve().is_relative_to(root)
            ):
                continue
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() != digest:
                continue
            decoded[name] = list(chunks(name, raw))
        part = decoded[name][i][1]
        boost = min(0.065, 0.018 * len(terms.intersection(words(part))))
        ranked.append((score + boost, name, i, loc, digest))
    result = []
    used = set()
    for score, name, i, loc, digest in sorted(ranked, reverse=True):
        if name in used:
            continue
        path = root / name
        if (
            not path.is_file()
            or linked(path)
            or not path.resolve().is_relative_to(root)
        ):
            continue
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            continue
        record = {"path": name, "location": loc, "score": round(score, 3)}
        if excerpt:
            record["excerpt"] = decoded[name][i][1][:400]
        result.append(record)
        used.add(name)
        if len(result) >= limit:
            break
    return result


def activate(root):
    """One background worker per active project, bounded by an idle lease."""
    root = root.resolve(strict=True)
    dest = folder(root)
    (dest / "active").touch()
    try:
        with FileLock(str(dest / "watch.lock"), timeout=0):
            pass
    except Timeout:
        return
    flags = (
        {"creationflags": subprocess.CREATE_NO_WINDOW}
        if os.name == "nt"
        else {"start_new_session": True}
    )
    subprocess.Popen(
        [sys.executable, "-I", "-m", "brilliant.project_index", str(root)],
        cwd=dest,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        **flags,
    )


def watch(root):
    root = root.resolve(strict=True)
    dest = folder(root)
    try:
        with FileLock(str(dest / "watch.lock"), timeout=0):
            while (
                time.time() - (dest / "active").stat().st_mtime < 900
                and root_for(root) == root
            ):
                try:
                    refresh(root)
                except Exception as exc:
                    atomic(
                        dest / "status.json", json.dumps({"error": type(exc).__name__})
                    )
                time.sleep(10)
    except Timeout:
        return


if __name__ == "__main__":
    watch(Path(sys.argv[1]))
