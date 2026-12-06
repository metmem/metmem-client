.PHONY: dev build clean cli lint test
.SILENT:

PYTEST_BASETEMP ?= .pytest-tmp

dev:
	uv sync --all-packages --all-extras
	cd cli && go mod download

build:
	uv build
	cd cli && go build -o ../dist/metmem-cli

clean:
	rm -rf dist

cli:
	cd cli && go run main.go

lint:
	uv run ruff check . --fix
	uv run ruff format .

test:
	uv run pytest --basetemp="$(PYTEST_BASETEMP)"