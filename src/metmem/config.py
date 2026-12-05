"""Workspace configuration and storage paths for Seno."""

from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

class MetmemSettingSchema(BaseModel):
    pass

class MetmemConfig(BaseModel):
    """Validated settings persisted in a workspace's .seno/config.json."""

    model_config = ConfigDict(
        extra="forbid",
        revalidate_instances="always",
        strict=True,
        validate_assignment=True,
    )

    schema_version: Literal[1] = 1
    settings: MetmemSettingSchema = Field(default_factory=dict)


class WorkspaceConfigStore:
    """Read and write Seno settings and data paths for one workspace."""

    def __init__(self, workspace_root: Path | str) -> None:
        root = Path(workspace_root).expanduser()
        if not root.exists():
            raise FileNotFoundError(f"Workspace does not exist: {root}")
        if not root.is_dir():
            raise NotADirectoryError(f"Workspace is not a directory: {root}")

        self.workspace_root = root.resolve()
        self.seno_dir = self.workspace_root / ".seno"
        self.config_path = self.seno_dir / "config.json"
        self.data_dir = self.seno_dir / "data"

    def load(self) -> MetmemConfig:
        """Load and validate config, creating the default workspace files if needed."""
        self._ensure_directories()
        if not self.config_path.exists():
            config = MetmemConfig()
            self.save(config)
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
                dir=self.seno_dir,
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
        self.seno_dir.mkdir(parents=True, exist_ok=True)
        self.data_dir.mkdir(exist_ok=True)
