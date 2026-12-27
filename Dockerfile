FROM ghcr.io/astral-sh/uv:0.11.16 AS uv
FROM python:3.13-slim
COPY --from=uv /uv /usr/local/bin/
WORKDIR /app
COPY pyproject.toml uv.lock LICENSE README.md ./
COPY brilliant ./brilliant
COPY docs ./docs
RUN uv sync --locked --no-dev --no-editable && useradd --create-home brilliant
USER brilliant
ENV PATH="/app/.venv/bin:$PATH" BRILLIANT_HOME=/home/brilliant/data
ENTRYPOINT ["brilliant"]
CMD ["--help"]
