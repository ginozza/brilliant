"""Measure only the size of public local context, never project memory."""

import json
from pathlib import Path

from llama_cpp import Llama

from brilliant.core import catalog, empty
from brilliant.models import cached
from brilliant.retrieval import focus, recall
from brilliant.work import repo_map

model = Llama(model_path=str(cached()), vocab_only=True, verbose=False)


def count(text):
    return len(model.tokenize(text.encode(), add_bos=False))


root = Path(__file__).resolve().parents[1]
profiles, _, _ = catalog(empty())
query = "revisar código y regresiones"
symbols = "bridge recall retrieval"
results = {
    "tokenizer": "Qwen2.5-0.5B-Instruct Q4_K_M, no BOS",
    "query": query,
    "catalog_toml": count((root / "brilliant/catalog.toml").read_text("utf8")),
    "selected": count(recall(Path.home() / ".brilliant", query)),
    "symbols": symbols,
    "map": count(json.dumps(repo_map(root / "brilliant"), ensure_ascii=False)),
    "focus": count(focus(root / "brilliant", symbols)),
}
print(json.dumps(results, ensure_ascii=False, indent=2))
