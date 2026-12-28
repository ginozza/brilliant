"""Read-only retrieval of packaged procedures and installed specialist roles."""

from __future__ import annotations

import re
import sqlite3
import unicodedata
from contextlib import closing
from pathlib import Path

from .core import catalog, check, empty, ident, read, verify
from .ui_skills import recommend

# Short bilingual routing terms for requests without literal catalog matches.
ALIASES = {
    "review": "revisar revisión codigo cambios pull request regresiones revisar code diff",
    "debug": "bug error falla traceback excepción depurar arreglar corregir falla",
    "test": "pytest unittest pruebas casos cobertura tests testing",
    "audit": "seguridad permisos vulnerabilidades secretos security",
    "refactor": "refactorizar refactorizacion simplificar deuda técnica",
    "explore": "repositorio repo entender estructura mapa arquitectura dependencias",
    "start": "proyecto nuevo inicializar scaffold",
    "feature": "implementar funcionalidad endpoint api backend frontend desarrollar",
    "release": "publicar versión despliegue ci cd pipeline deploy",
    "rag": "rag embeddings vectores retrieval recuperación indexar llm",
    "evaluate": "modelo evaluación benchmark dataset aprendizaje automático",
    "fine-tune": "entrenamiento fine tuning ajustar",
    "idea": "negocio startup oportunidad mercado emprender idea",
    "demand": "demanda clientes entrevistas validar disposición a pagar por una propuesta",
    "product": "producto roadmap prd producto",
    "profitability": "rentabilidad margen costes ventas utilidad",
    "storyboard": "video vídeos audiovisual cortos tiktok reels shorts guion",
    "motion": "animación movimiento remotion gráficos motion",
    "edit": "ffmpeg audio editar montaje subtítulos render captions footage",
    "budget": "finanzas gastos ingresos presupuesto ahorro dinero csv cop",
    "credit": "crédito cuotas deudas intereses",
    "literature": "investigación papers bibliografía artículos citas literatura",
    "report": "informe fuentes pdf síntesis",
    "weekly": "tareas agenda calendario semana productividad hábitos distribuir tiempo reuniones pendientes",
    "learn": "aprender estudiar estudio aprendizaje repaso",
    "brand": "marca identidad branding",
    "ux": "ui ux interfaz diseño web usabilidad accesibilidad dashboard",
    "system": "componentes colores tipografía css tokens",
    "automate": "automatización automatizar n8n webhook eventos programar",
    "sync": "sincronizar sincronización duplicados",
}
# Extra terms for lexical fallback. Keep the E5 passage text stable so existing
# installations can use their local embedding cache without a rebuild.
LEXICAL_ALIASES = {
    "review": "regressions changes inspection",
    "debug": "crash crashes crashing startup troubleshoot exception diagnose failing fix cae cuelga bloquea",
    "test": "coverage assertions fixtures unit integration",
    "audit": "permissions vulnerabilities secrets isolation",
    "refactor": "simplify cleanup technical debt",
    "explore": "repository architecture dependencies structure",
    "start": "initialize bootstrap",
    "feature": "implement functionality develop",
    "release": "deployment rollout version",
    "document": "documentation readme tutorial",
    "rag": "vectors indexing search",
    "evaluate": "evaluation metrics dataset",
    "fine-tune": "training finetune",
    "idea": "opportunity",
    "demand": "customers interviews validation",
    "product": "requirements roadmap",
    "profitability": "margin costs revenue profit",
    "storyboard": "script shots",
    "motion": "animation graphics",
    "edit": "subtitles editing",
    "budget": "finance expenses savings income money spending plata sueldo",
    "credit": "loans installments debt interest",
    "literature": "research bibliography articles citations",
    "report": "sources synthesis",
    "weekly": "tasks calendar schedule meetings productivity",
    "learn": "study learning practice",
    "brand": "identity",
    "ux": "interface design usability accessibility",
    "system": "components colors",
    "type": "typography fonts",
    "automate": "automation webhooks triggers events",
    "sync": "synchronize duplicates",
}
GUIDES = (
    "agents",
    "skills",
    "studio",
    "domains",
    "automation",
    "integrations",
    "tools",
    "projects",
    "memory",
    "backup-and-restore",
)
STOP = set(
    "para como con por una del que las los sobre quiero necesito hacer usar crea crear haz dame como puedo esta este proyecto brilliant the and for from with what how this you please use or do not".split()
)


def words(value: str) -> list[str]:
    plain = (
        unicodedata.normalize("NFKD", value.casefold())
        .encode("ascii", "ignore")
        .decode()
    )
    return [w for w in re.findall(r"[a-z0-9]{2,40}", plain) if w not in STOP]


def guides():
    base = Path(__file__).parent / "guides"
    for name in GUIDES:
        path = (
            base / f"{name}.md"
            if base.is_dir()
            else base.parent.parent / "docs" / name / "README.md"
        )
        if not path.is_file():
            continue
        for i, paragraph in enumerate(path.read_text("utf8").split("\n\n")):
            if len(paragraph) > 45:
                yield f"docs/{name}/README.md#{i + 1}", paragraph.strip()


def passages():
    profiles, agents, flows = catalog(empty())
    return {
        k: " ".join(
            [
                profiles[f["profile"]]["description"],
                k,
                ALIASES.get(k, ""),
                f["objective"],
                *(agents[a]["objective"] for a in f["agents"]),
            ]
        )
        for k, f in sorted(flows.items())
    }


def recall(home: Path, query: str) -> str:
    """Build an in-memory FTS index. No requests, prompts or indexes on disk."""
    terms = list(dict.fromkeys(words(query[:600])))[:24]
    check(terms, "Describe the goal with keywords")
    state = read(home)
    profiles, agents, flows = catalog(empty())
    allowed = set(state["installed"])
    with closing(sqlite3.connect(":memory:")) as db:
        db.execute(
            "CREATE VIRTUAL TABLE idx USING fts5(kind UNINDEXED,key UNINDEXED,tags,body, tokenize='unicode61 remove_diacritics 2')"
        )

        def add(kind, key, tags, body):
            db.execute(
                "INSERT INTO idx VALUES(?,?,?,?)",
                (kind, key, " ".join(words(tags)), body),
            )

        for key, flow in flows.items():
            if flow["profile"] in allowed:
                add(
                    "flow",
                    key,
                    " ".join((key, ALIASES.get(key, ""), LEXICAL_ALIASES.get(key, ""))),
                    flow["objective"] + " " + " ".join(flow["agents"]),
                )
        for key, p in profiles.items():
            if key in allowed:
                add(
                    "profile",
                    key,
                    key + " " + p["description"] + " " + " ".join(p["capabilities"]),
                    p["documentation"],
                )
        for ref, body in guides():
            add("guide", ref, ref.split("/")[1] + " " + body[:30], body)

        def first(kind):
            return db.execute(
                "SELECT key,body FROM idx WHERE idx MATCH ? AND kind=? ORDER BY bm25(idx,0,0,5,1),key LIMIT 1",
                (" OR ".join(terms), kind),
            ).fetchone()

        hit = first("flow")
        match = first("profile")
        doc = first("guide")
    lines = []
    from .semantic import rank

    try:
        scores = [
            (k, v) for k, v in rank(passages(), query) if flows[k]["profile"] in allowed
        ]
    except Exception:
        scores = []
    if scores:
        best, score = scores[0]
        if hit and dict(scores)[hit[0]] >= score - 0.009:
            best = hit[0]
        if hit or score >= 0.82:
            hit = (best, None)
            lines.append(f"E5 + BM25 · {dict(scores)[best]:.3f}")
    candidate = recommend(query, state["skills"])
    if candidate:
        try:
            verify(home, candidate)
        except (ValueError, OSError, KeyError):
            pass
        else:
            # UI motion is often semantically close to video production.
            # Preserve engineering reviews and only redirect incompatible routes.
            target = "feature" if candidate in {"write-swift", "animate-expo", "ask-sonner"} else "ux"
            compatible = {"feature", "review", "test", "debug", "refactor", "audit"}
            if target == "ux":
                compatible.update({"ux", "system", "type", "mockup"})
            if (not hit or hit[0] not in compatible) and flows[target]["profile"] in allowed:
                hit = (target, None)
                lines.clear()
                if target in dict(scores):
                    lines.append(f"E5 + BM25 · {dict(scores)[target]:.3f} · UI routing")
            lines.insert(0, f"Client skill: {candidate} (Emil Kowalski). Load by name if available and relevant.")
    if hit or match:
        key = (
            hit[0]
            if hit
            else next(k for k, f in flows.items() if f["profile"] == match[0])
        )
        flow = flows[key]
        profile = flow["profile"]
        lines.append(f"{profile} · {key} · {flow['objective']}")
        for agent in flow["agents"][:2]:
            lines.append(f"{agent} → {agents[agent]['objective']}")
        verify(home, profile)
        skill = (home / "skills" / profile / "SKILL.md").read_text("utf8")
        steps = [line[3:] for line in skill.splitlines() if re.match(r"^\d\. ", line)]
        lines.append("Skill " + profile + " · " + " → ".join(steps))
        tools = profiles[profile]["tools"]
        if tools:
            lines.append(
                "Candidate tools (check availability): "
                + ", ".join(tools[:5])
            )
        lines.append("Source: brilliant/catalog.toml · " + profile)
    if doc and not (hit or match):
        ref, body = doc
        lines.append(ref + " · " + body.replace("\x60", "").strip()[:350])
    return (
        "\n".join(lines)[:1200] or "No matches. Follow the project rules."
    )


def focus(root: Path, query: str) -> str:
    """Bound symbol navigation to local source files, never file contents."""
    from .work import repo_map

    terms = set(words(query))
    check(terms, "Provide terms or symbols to locate")
    ranked = []
    for file, symbols in repo_map(root).items():
        hits = [s for s in symbols if terms.intersection(words(s))]
        score = len(terms.intersection(words(file))) * 3 + len(hits)
        if score:
            ranked.append((-score, file, hits or symbols))
    return (
        "\n".join(f"{f}  {', '.join(s[:6])}" for _, f, s in sorted(ranked)[:8])[:1100]
        or "No matches in the partial map. Use targeted search."
    )


def detail(home: Path, name: str, section: int = 1) -> str:
    check(1 <= section <= 100, "Section out of range")
    state = read(home)
    key = ident(name)
    # Only built-in, installed skills are exposed across unrelated clients.
    check(
        key in catalog(empty())[0] and key in state["installed"],
        "Shared skill not available",
    )
    verify(home, key)
    body = (home / "skills" / key / "SKILL.md").read_text("utf8")
    offset = (section - 1) * 1200
    check(offset < len(body), "No more sections")
    return (
        f"{key}/SKILL.md · {section}/{(len(body) + 1199) // 1200}\n"
        + body[offset : offset + 1200]
    )
