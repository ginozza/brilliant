# Contribuir

Ejecuta `uv sync --locked`, `uv run pytest` y `uv run ruff check --select E9,F,I brilliant tests benchmarks`. Añade regresiones con directorios temporales, documenta cada opción y revisa licencias. No envíes información personal. Las pruebas de red, vídeo pesado y servicios externos requieren entornos explícitos. Para actualizar una dependencia modifica pyproject.toml, regenera uv.lock con uv lock y revisa el diff y las auditorías.
