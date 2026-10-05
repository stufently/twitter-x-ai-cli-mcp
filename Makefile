# Everything runs in Docker as the invoking user; nothing is installed on the host.
UID ?= $(shell id -u)
GID ?= $(shell id -g)
DEV_IMAGE ?= twitter-x-ai-cli-mcp-dev
IMAGE ?= twitter-x-ai-cli-mcp
UV_IMAGE := ghcr.io/astral-sh/uv:0.12.23-python3.14-trixie-slim
RUN := docker run --rm --user $(UID):$(GID) -v $(CURDIR):/app -w /app -e PYTHONPATH=/app/src $(DEV_IMAGE)
PYTEST_ARGS ?=

.PHONY: lock dev-image test lint format typecheck check image smoke

lock:
	docker run --rm --user $(UID):$(GID) -e HOME=/tmp -e UV_CACHE_DIR=/tmp/uv-cache \
		-v $(CURDIR):/app -w /app $(UV_IMAGE) uv lock

dev-image:
	docker build -q -f Dockerfile.dev -t $(DEV_IMAGE) .

test: dev-image
	$(RUN) pytest -q $(PYTEST_ARGS)

lint: dev-image
	$(RUN) ruff check .
	$(RUN) ruff format --check .

format: dev-image
	$(RUN) ruff format .
	$(RUN) ruff check --fix .

typecheck: dev-image
	$(RUN) mypy

check: lint typecheck test

image:
	docker build -t $(IMAGE) .

smoke: image
	docker run --rm $(IMAGE) --version
	docker run --rm $(IMAGE) --help
