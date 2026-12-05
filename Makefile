.PHONY: dev build clean cli
.SILENT:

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