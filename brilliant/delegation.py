"""Select bounded native subtasks from the user request and built-in roles."""

import os
import re
import unicodedata

TOOLS = {
    "codex": "spawn_agent",
    "claude": "Agent",
    "antigravity": "invoke_subagent",
    "copilot": "subagent",
}
GROUPS = (
    r"review\w*|audit\w*|revis\w*|inspect\w*|evaluat\w*|anali[sz]\w*",
    r"test\w*|qa|regresion\w*|regression\w*|prueb\w*|valid\w*|verif\w*",
    r"implement\w*|build|fix|refactor\w*|migrat\w*|migrar|corrig\w*|crea\w*|desarroll\w*",
    r"doc(s|ument\w*)|readme|guia\w*",
    r"security|seguridad|permission\w*|permisos|privacy|privacidad",
    r"performance|rendimiento|latency|latencia",
    r"research|investiga\w*|compar\w*",
    r"translat\w*|traduc\w*|traduz\w*|localiz\w*",
)
BLOCK = re.compile(
    r"\[brilliant:child\]|\b(?:solo mode|work alone|single agent|sin herramientas|no tools|"
    r"typo|errata|quick question|pregunta rapida|one.line|una linea|"
    r"(?:don't|do not|never|without|no|sin|evita|disable)\b.{0,55}?"
    r"(?:delega\w*|(?:sub.?|other )?agents?|agentes?|herramientas|tools?|parallel\w*))\b"
)


def plan(client, data, prompt, context):
    if client not in TOOLS or os.getenv("BRILLIANT_DELEGATION", "").lower() in {
        "0",
        "off",
        "false",
    }:
        return []
    if any(
        data.get(k)
        for k in (
            "agent_id",
            "agent_type",
            "parentAgentId",
            "parentConversationId",
            "isSubagent",
            "subagent_type",
        )
    ):
        return []
    query = "".join(
        c
        for c in unicodedata.normalize("NFD", prompt.lower())
        if not unicodedata.combining(c)
    )
    query = " ".join(query.split()).replace("’", "'")
    if BLOCK.search(query) or "Skill " not in context:
        return []
    roles = list(
        dict.fromkeys(re.findall(r"^([a-z][a-z0-9-]*) → ", context, re.MULTILINE))
    )[:2]
    hits = [bool(re.search(r"\b(?:" + pattern + r")\b", query)) for pattern in GROUPS]
    broad = re.search(
        r"\b(repository|repo|repositorio|codebase|cross.module|multiple|varios|multi.file|end.to.end|integral|arquitectura|architecture|monorepo|full|complete|complet[oa])\b",
        query,
    )
    explicit = re.search(
        r"\b(delegate|delega|delegar|(?:use|usa|utiliza|spawn|launch) (?:\w+ ){0,2}sub[ -]?agent(?:es|s)?|in parallel|en paralelo)\b",
        query,
    )
    if not (
        explicit
        or ((any(hits[:3]) or hits[6] or hits[7]) and (broad or sum(hits) >= 2))
    ):
        return []
    return roles[: 2 if explicit or broad or sum(hits) >= 3 else 1]


def instruction(client, roles):
    return (
        f"\n[Brilliant:delegate] Parent only. Use {TOOLS[client]} with brilliant-specialist "
        f"once per independent role ({', '.join(roles)}), concurrently where possible. "
        "Pass [Brilliant:child], the role's objective above, relevant skill steps, a distinct "
        "read-only question and minimal project paths. Include short safe excerpts if children lack file tools. No secrets. Keep edits in the parent. "
        "Wait for results, verify and integrate them. Respect user limits and host policy. "
        "If unavailable or redundant, work locally. Never report an unconfirmed launch."
    )
