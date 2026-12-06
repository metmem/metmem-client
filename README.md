# Metmem

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![GitHub stars](https://img.shields.io/github/stars/metmem/metmem-client?style=social)](https://github.com/metmem/metmem-client)

Metmem is an early-stage project for recording model-training metrics from
Python workflows. The intended design is a Python client that sends metrics to
a local daemon, which stores them in a local database using workspace
configuration.

The client, daemon, and configuration schema are still under development. The
current CLI is a Cobra scaffold, so end-to-end metric logging is not available
yet. A local studio and synchronization with a hosted Metmem service are
future ideas.

## Requirements

- Python 3.12 or newer
- [uv](https://docs.astral.sh/uv/)
- Go 1.27.4 or newer for the CLI, as specified in `cli/go.mod`
- `make` to use the Makefile targets

## Set up the development environment

Clone the repository and enter its root directory:

```bash
git clone https://github.com/metmem/metmem-client.git
cd metmem-client
```

Install the Python project and its dependencies:

```bash
make dev
```

The `dev` target runs `uv sync --all-packages --all-extras`. To download the
Go CLI dependencies as well, run:

```bash
cd cli
go mod download
cd ..
```

## Build

Build the Python source distribution and wheel, then build the Go CLI:

```bash
make build
```

The build artifacts are written to `dist/`:

- `metmem-0.1.0.tar.gz`, Python source distribution
- `metmem-0.1.0-py3-none-any.whl`, Python wheel
- `metmem-cli`, Go CLI executable

Install the Python wheel into the active environment with:

```bash
uv pip install dist/metmem-0.1.0-py3-none-any.whl
```

Run the CLI help:

```bash
./dist/metmem-cli --help
```

The CLI currently has no metric logging commands. Its command interface is
still being developed.

## Makefile targets

| Target       | Description                                                       |
| ------------ | ----------------------------------------------------------------- |
| `make dev`   | Sync Python dependencies and install the project for development. |
| `make build` | Build the Python distributions and Go CLI into `dist/`.           |
| `make cli`   | Run the Go CLI from its module directory.                         |
| `make clean` | Remove the `dist/` build directory.                               |

## Project layout

```text
.
├── cli/                 # Go CLI module
├── src/metmem/          # Python package
├── main.py              # Local Python example scaffold
├── Makefile             # Development and build commands
├── pyproject.toml       # Python package metadata and Hatchling config
└── uv.lock              # Locked Python dependencies
```

## Configuration and data

The workspace data directory is `.metmem/`, with `config.json` for workspace
settings and a `data/` directory for project data. Creating `MetmemClient()`
loads the config from the current working directory. If `.metmem/` or its config
file is missing, the client creates them with the default schema version and
empty settings. Pass `workspace_root` to use a different workspace, or pass
settings explicitly to avoid loading the workspace config.

The configuration schema and workspace integration are not yet a stable
user-facing API.
Authentication information is not stored in `config.json`; a future
authentication feature should use a secure credential store.

## Logging

Client verbosity is per instance: warnings are enabled by default, while
`verbose=1` also enables info logs.

```python
from metmem import MetmemClient, shutdown_logging

quiet_client = MetmemClient()
verbose_client = MetmemClient(verbose=1)

shutdown_logging()
```

Client logs are written asynchronously to `.metmem/metmem.log` in the workspace.
Call `shutdown_logging()` when the application exits to drain queued messages;
it is also called automatically at process exit.

For workspace-specific logs in other components, use the client logger or pass
it into the component; those records use the same asynchronous workspace file.
`get_logger(__name__)` is for module-level logs, which can be configured
separately with `configure_logging(level)`.

## License

Metmem is licensed under the Apache License, Version 2.0. The complete license
text is included in [LICENSE](./LICENSE).
