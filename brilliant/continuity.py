"""Bounded, project-local handoffs. No transcript discovery or remote calls."""

import hashlib
import json
import os
import re
import sqlite3
import subprocess
import time
import unicodedata
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path

from .core import check, linked, safe_note
from .retrieval import words

BASE = Path.home() / ".brilliant" / "continuity"
LIMIT = 100
TTL = 30 * 86400
RESUME = re.compile(
    r"^(?:(?:please|por favor|ok|si|yes|bien|listo)[, ]+)?"
    r"(?:continue|resume|carry on|keep going|pick up|where (?:were we|did we leave off)|"
    r"continua(?:r|mos)?|sigue|sigamos|seguimos|prosigue|retoma(?:r|mos)?|reanuda(?:r|mos)?|"
    r"en que (?:ibamos|quedamos)|donde (?:quedamos|lo dejamos))\b(.*)$"
)
HANDOFF_INTENT = re.compile(
    r"(?:\b(?:trabaja|continua|retoma|sigue|termina|completa|work|pick up|finish|complete|continue|resume)\b"
    r".*\b(?:lo ultimo|ultimo trabajo|ultima tarea|estaba haciendo|estabamos haciendo|dejo|left off|was doing|was working|were doing|last task|previous work|otro agente|otro cliente|another agent|another client|codex|claude|antigravity|copilot)\b)"
    r"|(?:\b(?:que|what)\b.*\b(?:codex|claude|antigravity|copilot|otro agente|otro cliente|another agent|another client)\b.*\b(?:haciendo|trabajo|pendiente|doing|working|left off)\b)"
)
TARGET_CLIENT = re.compile(r"\b(codex|claude|antigravity|copilot)\b")
ACK = re.compile(
    r"(?:thanks|thank you|gracias|muchas gracias|ok|vale|perfecto|listo|entendido|genial|bien)"
)
FILLER = set(
    (
        "de el la los las en con desde donde eso esto mismo anterior al punto ultimo "
        "continuacion nos sigue quedo seguimos ibamos ultima dejaste quedamos dejamos "
        "tarea proyecto trabajo chat conversacion sesion por favor ahora aqui lo que "
        "estaba haciendo trabajando pendiente ayer hasta proceso dejo quede quedaste "
        "estabamos estabas cuota limite termino continue work working task last previous "
        "latest project session conversation please where left off from we you on the "
        "with it this that codex claude antigravity copilot code stopped yesterday app quota "
        "trabaja termina completa finish complete agente agent asistente assistant "
        "started empezo anterior"
    ).split()
)
PRIVATE = re.compile(
    r"(?i)(?:bearer\s+|(?:api[-_ ]?key|password|passwd|token|secret|contraseña|clave|authorization|cookie)\s*(?:[=:]|is\s|es\s)|"
    r"-----BEGIN |github_pat_|AKIA[A-Z0-9]{16}|https?://[^/\s]+@|[\w.-]+@[\w.-]+\.\w+|[A-Za-z0-9_+/=-]{40,})"
)


def excerpt(text, size):
    if not isinstance(text, str) or len(text) > 16_000 or PRIVATE.search(text):
        return ""
    try:
        safe_note(text)
    except ValueError:
        return ""
    clean = " ".join(
        re.sub(r"\x60\x60\x60.*?(?:\x60\x60\x60|$)", "", text, flags=re.S).split()
    )
    if len(clean) <= size:
        return clean
    return clean[: size // 2 - 3] + " … " + clean[-(size // 2) :]


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def session(client, data):
    value = (
        data.get("session_id")
        or data.get("sessionId")
        or data.get("conversationId")
        or data.get("thread_id")
    )
    turn = data.get("turn_id") or data.get("turnId") or ""
    return digest(json.dumps([client, value, turn])) if value else None


def enabled(root):
    return (
        os.getenv("BRILLIANT_MEMORY", "").lower() not in {"0", "off", "false"}
        and not (root / ".brilliant-memory-off").exists()
        and not (root / ".brilliant-off").exists()
    )


def child(data):
    return any(
        data.get(k)
        for k in ("agent_id", "parentAgentId", "isSubagent", "subagent_type")
    ) or (
        data.get("rootConversationId")
        and data["rootConversationId"] != data.get("conversationId")
    )


@contextmanager
def store(root):
    path = Path(root).resolve(strict=True)
    st = path.stat()
    key = digest(json.dumps([os.path.normcase(str(path)), st.st_dev, st.st_ino]))
    BASE.mkdir(mode=0o700, parents=True, exist_ok=True)
    file = BASE / (key + ".sqlite")
    check(
        not linked(BASE)
        and not file.is_symlink()
        and not (file.exists() and linked(file)),
        "Redirected memory",
    )
    db = sqlite3.connect(file, timeout=2)
    db.row_factory = sqlite3.Row
    try:
        db.execute("PRAGMA secure_delete=ON")
        db.execute("""CREATE TABLE IF NOT EXISTS turns(
            id INTEGER PRIMARY KEY, created REAL, client TEXT, sid TEXT, goal TEXT,
            progress TEXT, completed INTEGER, resumed INTEGER, vector BLOB, actions TEXT DEFAULT '')""")
        cols = {r[1] for r in db.execute("PRAGMA table_info(turns)")}
        if "actions" not in cols:
            db.execute("ALTER TABLE turns ADD COLUMN actions TEXT DEFAULT ''")
        with db:
            db.execute("DELETE FROM turns WHERE created < ?", (time.time() - TTL,))
        yield db
    finally:
        db.close()


def record(db, client, sid, goal, progress="", resumed=False, done=False, actions=""):
    db.execute(
        "INSERT INTO turns(created,client,sid,goal,progress,completed,resumed,actions) VALUES(?,?,?,?,?,?,?,?)",
        (time.time(), client, sid, goal, progress, done, resumed, actions),
    )
    db.execute(
        "DELETE FROM turns WHERE id NOT IN (SELECT id FROM turns ORDER BY id DESC LIMIT ?)",
        (LIMIT,),
    )


def snapshot(row):
    if not row:
        return {}
    data = {
        "time": datetime.fromtimestamp(row["created"], timezone.utc).isoformat(
            timespec="seconds"
        ),
        "source": row["client"],
        "goal": row["goal"],
        "last_note": row["progress"],
        "reply_captured": bool(row["completed"]),
    }
    actions = row["actions"] if "actions" in row.keys() else ""
    if actions:
        data["actions"] = actions
    if not row["completed"]:
        data["interrupted"] = True
    return data


def git_summary(root: Path) -> str:
    if not (root / ".git").exists():
        return ""
    try:
        proc = subprocess.run(
            ["git", "-C", str(root), "status", "-sb"],
            capture_output=True,
            text=True,
            encoding="utf8",
            timeout=1.5,
            check=False,
        )
        if proc.returncode != 0 or not proc.stdout.strip():
            return ""
        lines = [line.strip() for line in proc.stdout.splitlines()[:8] if line.strip()]
        text = " | ".join(lines)
        return text[:300]
    except (OSError, subprocess.SubprocessError):
        return ""


def rank(db, query, client=None):
    """Search at most 100 excerpts. Cache local E5 passages on the first topical lookup."""
    if client:
        rows = db.execute(
            "SELECT * FROM turns WHERE client=? ORDER BY id DESC", (client,)
        ).fetchall()
    else:
        rows = db.execute("SELECT * FROM turns ORDER BY id DESC").fetchall()
    terms = set(words(query)) - FILLER
    if not rows or not terms:
        return []
    texts = [
        r["goal"] + " " + r["progress"] + " " + (r["actions"] or "") for r in rows
    ]
    scores = [0.0] * len(rows)
    try:
        import numpy as np

        from .semantic import encode

        vectors = [r["vector"] for r in rows]
        missing = [i for i, v in enumerate(vectors) if not v]
        q = encode(["query: " + query])[0]
        for pos in range(0, len(missing), 8):
            ids = missing[pos : pos + 8]
            batch = encode(["passage: " + texts[i] for i in ids])
            with db:
                for i, v in zip(ids, batch, strict=True):
                    vectors[i] = v.tobytes()
                    db.execute(
                        "UPDATE turns SET vector=? WHERE id=? AND created=? AND progress=?",
                        (
                            vectors[i],
                            rows[i]["id"],
                            rows[i]["created"],
                            rows[i]["progress"],
                        ),
                    )
        scores = [float(np.frombuffer(v, dtype="float32") @ q) for v in vectors]
    except (ImportError, OSError, ValueError, RuntimeError):
        pass
    ranked = []
    seen = set()
    for row, text, score in zip(rows, texts, scores, strict=True):
        if text in seen:
            continue
        seen.add(text)
        overlap = len(terms.intersection(words(text))) / len(terms)
        if overlap or (len(terms) > 1 and score >= 0.86):
            ranked.append((overlap + score, row))
    return [r for _, r in sorted(ranked, key=lambda x: -x[0])[:3]]


def begin(root, client, data, prompt):
    """Commit the goal before model execution, even if there is never a Stop."""
    if not enabled(root) or child(data) or "[brilliant:child]" in prompt.lower():
        return ""
    sid = session(client, data)
    goal = excerpt(prompt, 400)
    plain = "".join(
        c
        for c in unicodedata.normalize("NFD", goal.lower())
        if not unicodedata.combining(c)
    )
    normalized = plain.strip(" ¿¡.!?")
    resume = RESUME.match(normalized)
    nl_handoff = False
    if not resume and re.search(
        r"\b(quota|rate limit|cuota|tarifa|limite|creditos)\b", normalized
    ):
        # A provider interruption can be described before the resume request.
        for part in re.split(r"[,;.!?]+|\by ahora\b", normalized):
            resume = RESUME.match(part.strip())
            if resume:
                break
    if not resume and HANDOFF_INTENT.search(normalized):
        nl_handoff = True
    target_match = TARGET_CLIENT.search(normalized) if (resume or nl_handoff) else None
    target = target_match.group(1) if target_match else None
    with store(root) as db:
        # Retire unfinished requests in this session before accepting another reply.
        with db:
            db.execute("UPDATE turns SET sid=NULL WHERE sid=? AND completed=0", (sid,))
        if not goal or ACK.fullmatch(normalized):
            return ""
        if not resume and not nl_handoff:
            with db:
                record(db, client, sid, goal)
            return ""
        raw_topic = resume[1] if resume else normalized
        topic = " ".join(
            w for w in words(raw_topic) if w not in FILLER and w != target
        )
        if topic:
            results = rank(db, topic, client=target)
            previous = results[0] if results else None
            if not previous and nl_handoff and target:
                previous = db.execute(
                    "SELECT * FROM turns WHERE client=? ORDER BY id DESC LIMIT 1",
                    (target,),
                ).fetchone()
        elif target:
            previous = db.execute(
                "SELECT * FROM turns WHERE client=? ORDER BY id DESC LIMIT 1",
                (target,),
            ).fetchone()
        else:
            previous = db.execute(
                "SELECT * FROM turns ORDER BY id DESC LIMIT 1"
            ).fetchone()
        if not previous:
            return ""
        with db:
            record(
                db,
                client,
                sid,
                previous["goal"],
                previous["progress"],
                resumed=True,
                actions=previous["actions"] or "",
            )
        data_out = snapshot(previous)
        if not previous["completed"]:
            git_state = git_summary(Path(root))
            if git_state:
                data_out["git_status"] = git_state
        return json.dumps(data_out, ensure_ascii=False)


def record_action(root, client, data, summary):
    sid = session(client, data)
    if not enabled(root) or child(data) or not sid:
        return False
    clean = excerpt(summary, 160)
    if not clean:
        return False
    with store(root) as db, db:
        row = db.execute(
            "SELECT id, actions FROM turns WHERE client=? AND sid=? AND completed=0 ORDER BY id DESC LIMIT 1",
            (client, sid),
        ).fetchone()
        if not row:
            return False
        items = [x for x in (row["actions"] or "").split(" | ") if x]
        if items and items[-1] == clean:
            return True
        items.append(clean)
        joined = " | ".join(items[-8:])
        if len(joined) > 500:
            joined = joined[-500:]
            if " | " in joined:
                joined = joined.split(" | ", 1)[1]
        db.execute(
            "UPDATE turns SET actions=?, vector=NULL WHERE id=?",
            (joined, row["id"]),
        )
        return True


def record_progress(root, client, data, message, *, done=False):
    sid = session(client, data)
    if not enabled(root) or child(data) or not sid:
        return False
    progress = excerpt(message, 600)
    if not progress:
        return False
    with store(root) as db, db:
        result = db.execute(
            "UPDATE turns SET progress=?,completed=?,vector=NULL WHERE client=? AND sid=? AND completed=0",
            (progress, int(done), client, sid),
        )
        return result.rowcount == 1


def complete(root, client, data, message):
    return record_progress(root, client, data, message, done=True)


def command(root, action, query=None):
    if action != "clear" and not enabled(root):
        return {"enabled": False}
    with store(root) as db, db:
        if action == "clear":
            return {"cleared": db.execute("DELETE FROM turns").rowcount}
        latest = db.execute("SELECT * FROM turns ORDER BY id DESC LIMIT 1").fetchone()
        if action == "latest":
            return snapshot(latest)
        if action == "search":
            check(query and query.strip(), "Provide a topic")
            return [snapshot(row) for row in rank(db, query)]
        if action == "save":
            note = excerpt(query, 600)
            check(note, "Provide a non-sensitive progress note")
            record(
                db,
                "manual",
                None,
                note[:400],
                note[400:],
                done=False,
            )
            return {"saved": True}
        return {
            "enabled": True,
            "root": str(root),
            "retained": db.execute("SELECT count(*) FROM turns").fetchone()[0],
            "latest_time": snapshot(latest).get("time"),
            "by_client": [
                dict(row)
                for row in db.execute(
                    "SELECT client,count(*) turns,sum(completed) replies,sum(resumed) resumes FROM turns GROUP BY client"
                )
            ],
        }
