FROM ghcr.io/astral-sh/uv:0.13.10 AS uv
FROM python:3.13-slim
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /srv/app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 UV_PYTHON_DOWNLOADS=never
COPY server/pyproject.toml server/uv.lock ./
RUN uv sync --locked --no-dev --no-cache && useradd --system --create-home app && mkdir /data && chown app /data
COPY server/app ./app
COPY server/scripts ./scripts
COPY server/alembic ./alembic
COPY server/alembic.ini ./
USER app
ENV DATABASE_URL=sqlite+aiosqlite:////data/adoruworld.db UPLOAD_DIR=/data/uploads
EXPOSE 8000
CMD [".venv/bin/uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
