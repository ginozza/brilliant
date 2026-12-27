# Contributing

Run `uv sync --locked`, `uv run pytest`, and `uv run ruff check --select E9,F,I brilliant tests benchmarks`. Add regression tests using temporary directories, document every option, and review licenses. Never commit personal data. Network, heavy video, and external-service tests require explicit environments. To update a dependency, edit `pyproject.toml`, regenerate `uv.lock` with `uv lock`, and review the diff and security audits.
