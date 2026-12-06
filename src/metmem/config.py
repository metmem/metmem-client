"""Workspace configuration and storage paths for metmem."""

import logging
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from .logger import get_logger

logger = get_logger(__name__)


class MetmemSettingSchema(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        strict=True,
        validate_assignment=True,
    )


class MetmemConfig(BaseModel):
    """Validated settings persisted in a workspace's .metmem/config.json."""

    model_config = ConfigDict(
        extra="forbid",
        revalidate_instances="always",
        strict=True,
        validate_assignment=True,
    )

    schema_version: Literal[1] = 1
    settings: MetmemSettingSchema = Field(default_factory=MetmemSettingSchema)


class WorkspaceConfigStore:
    """Read and write metmem settings and data paths for one workspace."""

    def __init__(
        self,
        workspace_root: Path | str = ".",
        *,
        logger: logging.Logger | logging.LoggerAdapter | None = None,
    ) -> None:
        root = Path(workspace_root).expanduser()
        if not root.exists():
            raise FileNotFoundError(f"Workspace does not exist: {root}")
        if not root.is_dir():
            raise NotADirectoryError(f"Workspace is not a directory: {root}")

        self.workspace_root = root.resolve()
        self.metmem_dir = self.workspace_root / ".metmem"
        self.config_path = self.metmem_dir / "config.json"
        self.data_dir = self.metmem_dir / "data"
        self.logger = logger or get_logger(__name__)

    def load(
        self,
        *,
        logger: logging.Logger | logging.LoggerAdapter | None = None,
    ) -> MetmemConfig:
        """Load and validate config, creating the default workspace files if needed."""
        self._ensure_directories()
        if not self.config_path.exists():
            config = MetmemConfig()
            self.save(config)
            active_logger = logger or self.logger
            active_logger.info(
                "Created default workspace config at %s",
                self.config_path,
            )
            return config

        return MetmemConfig.model_validate_json(
            self.config_path.read_text(encoding="utf-8")
        )

    def save(self, config: MetmemConfig) -> None:
        """Validate and atomically save config to this workspace."""
        self._ensure_directories()
        validated = MetmemConfig.model_validate(config)
        serialized = f"{validated.model_dump_json(indent=2)}\n"
        temporary_path: Path | None = None

        try:
            with NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.metmem_dir,
                prefix=".config-",
                suffix=".tmp",
                delete=False,
            ) as temporary_file:
                temporary_path = Path(temporary_file.name)
                temporary_file.write(serialized)

            temporary_path.replace(self.config_path)
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)

    def _ensure_directories(self) -> None:
        self.metmem_dir.mkdir(parents=True, exist_ok=True)
        self.data_dir.mkdir(exist_ok=True)
