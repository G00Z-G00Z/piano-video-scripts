FROM python:3.12-slim-bookworm AS runtime

COPY --from=ghcr.io/astral-sh/uv:0.7.8 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PROJECT_ENVIRONMENT=/opt/venv

WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY src ./src
RUN uv sync --frozen --no-dev --no-editable
COPY config ./config
COPY pieces ./pieces

ENV PATH=/opt/venv/bin:$PATH HOME=/tmp PIANO_SCRIPTS_CONTAINER=1
RUN useradd --create-home app
USER app

ENTRYPOINT ["piano-scripts"]
CMD ["--help"]

FROM runtime AS test
USER root
RUN uv sync --frozen --no-editable
COPY tests ./tests
USER app
ENTRYPOINT ["pytest", "-p", "no:cacheprovider"]
CMD []
