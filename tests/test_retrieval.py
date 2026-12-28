import pytest

from brilliant.core import catalog, empty, provision, save
from brilliant.retrieval import detail, recall


@pytest.fixture
def ready(tmp_path):
    state = empty()
    profiles = catalog(state)[0]
    provision(tmp_path, state, profiles, list(profiles))
    state["memory"]["private"] = {"text": "DO_NOT_DISCLOSE"}
    save(tmp_path, state)
    return tmp_path


@pytest.mark.parametrize(
    ("query", "key"),
    [
        ("review code for regressions", "code-reviewer"),
        ("pytest unit tests", "qa-engineer"),
        ("edit video ffmpeg subtitles", "video-editor"),
        ("evaluate RAG embeddings", "ai-ml"),
        ("automate n8n webhooks", "automation"),
        ("expenses budget cop", "personal-finance"),
        ("design accessible web UI", "design-studio"),
        # Keep Spanish inputs to check bilingual routing.
        ("revisar código y regresiones", "code-reviewer"),
        ("pruebas pytest unitarias", "qa-engineer"),
        ("editar vídeo ffmpeg subtítulos", "video-editor"),
        ("evaluar embeddings RAG", "ai-ml"),
        ("automatizar webhook n8n", "automation"),
        ("gastos presupuesto cop", "personal-finance"),
        ("Diseñar UI web accesible", "design-studio"),
    ],
)
def test_routes(ready, query, key):
    result = recall(ready, query)
    assert key in result and len(result) <= 1200
    assert "DO_NOT_DISCLOSE" not in result


def test_rejects_unknown(ready):
    assert "No matches" in recall(ready, 'xxxyyyzzz OR "DO_NOT_DISCLOSE"')
    with pytest.raises(ValueError):
        detail(ready, "../../state.json")
    assert "engineering" in detail(ready, "engineering")
    (ready / "skills" / "engineering" / "SKILL.md").write_text("Modified")
    with pytest.raises(ValueError):
        detail(ready, "engineering")


def test_local_map(tmp_path):
    from brilliant.retrieval import focus

    (tmp_path / "bridge.py").write_text("def special_lookup():\n    return 'PRIVATE'\n")
    (tmp_path / ".env").write_text("special_lookup=PRIVATE")
    result = focus(tmp_path, "lookup")
    assert "special_lookup@1" in result and "PRIVATE" not in result
