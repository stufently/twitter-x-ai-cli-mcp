# Runtime image: the CLI and the MCP server (stdio or Streamable HTTP).
FROM ghcr.io/astral-sh/uv:0.12.23 AS uv

FROM python:3.14.8-slim AS build
COPY --from=uv /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PROJECT_ENVIRONMENT=/opt/venv UV_PYTHON_DOWNLOADS=never
WORKDIR /src
COPY pyproject.toml uv.lock README.md LICENSE ./
COPY src ./src
RUN uv sync --frozen --no-dev --no-editable

FROM python:3.14.8-slim
COPY --from=build /opt/venv /opt/venv
ENV PATH=/opt/venv/bin:$PATH PYTHONUNBUFFERED=1
RUN useradd --system --create-home app
USER app
ENTRYPOINT ["x-ai"]
CMD ["--help"]
