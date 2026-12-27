# Engineering Log

## 2026-12-27 · Discovery
Git repository with no commits or remote. Windows, Python 3.11 to 3.14, Node 24, `uv`, and FFmpeg detected. Reviewed Agent Skills, MCP, LangGraph, OpenAI Agents SDK, `uv`, and Ollama. Split work across independent packages and an `argparse` contract. No public publishing or third-party sessions will be opened.

## 2026-12-27 · Build

Chose a Python-core CLI, TOML catalog, `argparse` extensions, and private persistence. Added studio, domains, and ecosystem separately. Reviewed all seven research notes. Validated the catalog after fixing a numeric identifier. Added project/notebook isolation, package validation, error traces, and skill file recovery after interruption.

## 2026-12-27 · Integration

- Detected and fixed a `shutil.which` difference on Python 3.11 and Windows. Reinstalled the wheel out-of-tree.
- Validated exporting and rolling back configurations without modifying user files. Downloaded a single skill from an exact GitHub revision in a disposable store.
- Prebuilt `llama-cpp-python` 0.3.38 failed on CPU init. Local build of 0.3.16 on Python 3.12 worked. The first model produced a truncated response; the implementation now marks `partial` when context or output is cut. The launcher uses the editable project to avoid a stale wheel from cache.
- Benchmarked two small models and kept all results, including failures. Qwen returned two complete responses in the specialist handoff test. The model copy stays in user cache, outside Git and backups.
- The PowerShell installer ran twice on the same store, followed by removal and custom selection. The user's regular store was initialized with ten installed profiles and three active, without creating test projects or importing data.
- Final suite ran with `BRILLIANT_TEST_REMOTION=1`, `BRILLIANT_CHROME` pointing to Chrome, and `BRILLIANT_MEDIA_PYTHON` pointing to an environment with MoviePy 2.2.1 and Manim 0.19.0. `uv run pytest --cov=brilliant -q`: 65 tests, 83% coverage. Built the wheel and audited dependencies. See `PROJECT-STATUS.md` for limits and next steps.

## 2026-12-27 · 0.2.0

Added local FTS5 and BM25 lookup of built-in workflows, a stdio MCP server with two read tools, compact symbol lookup, and per-user rules. Adopted MIT for first-party code and built-in skills. Verified transport from another directory. Existing entries for other servers were preserved and the second install was idempotent. Private backups of previous files were saved outside the repository. The server lives on internal storage so the SSD can be disconnected. Full Windows suite with `bridge` and video engines: 74 tests passed and 83% coverage. See the global guide for updating and rollback.

## 2026-12-27 · 0.3.0

Brilliant recommended the `rag` workflow from `ai-ml`. Verified extraction, 45 × 384 index, MCP response, and injection separately. Fixed a server hang by loading ONNX before the stdio reader. Full Windows suite with `bridge` extra and video engines: 76 tests passed. Confirmed a real `E5 + BM25` MCP result from Codex. Verified the Claude Code request body against a local receiver without completing remote inference. All three hook commands passed in two folders per client. IDE activation is not inferred from these replays.

## 2026-12-27 · 0.4.0

Used Brilliant's `rag` workflow. Implemented per-root indexing and fixed Windows short-path canonicalization. Verified isolation of same-named folders, edits with identical size and timestamp, background additions and removals, exclusions, Markdown/PDF/DOCX documents, and code search. Ran 80 tests with optional engines enabled; all passed.

Simultaneous testing of both copies revealed the CLI waited unnecessarily on the global lock. Separated `focus` and `index` execution and added a regression test. Subsequent concurrent syncs completed cleanly. The final suite reached 81 passing tests. On both roots, Claude Code automatically included project references in a test request to a local receiver without sending data to an external provider.

## Client Verification · December 27, 2026

Added native Codex trust diagnostics, distinction between replayed and real events, single-folder selection in Antigravity, and initial preparation of small indexes. All six hook replays passed with reference, skill, and two roles, along with 17 retrieval and index tests. Codex detected the hook on both roots with zero errors in `untrusted` state. Antigravity was on the sign-in screen. Automatic injection in live sessions of these two clients has not been confirmed yet.
