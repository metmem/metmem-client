import uuid
from pathlib import Path

from .config import MetmemConfig, MetmemSettingSchema, WorkspaceConfigStore
from .logger import get_client_logger


class MetmemClient:
    def __init__(
        self,
        group_id: str | None = None,
        group_meta: dict[str, object] | None = None,
        verbose: int = 0,
        config: MetmemConfig | MetmemSettingSchema | dict[str, object] | None = None,
        *,
        workspace_root: Path | str = ".",
    ) -> None:
        self.group_id = group_id if group_id is not None else uuid.uuid4()
        self.group_meta = group_meta
        self.verbose = verbose
        store = WorkspaceConfigStore(workspace_root)
        self.logger = get_client_logger(
            store.metmem_dir,
            str(self.group_id),
            bool(verbose),
        )

        if config is None:
            self.config = store.load(logger=self.logger)
        elif isinstance(config, MetmemConfig):
            self.config = MetmemConfig.model_validate(config)
        else:
            settings = MetmemSettingSchema.model_validate(config)
            self.config = MetmemConfig(settings=settings)

        if group_id is None:
            self.logger.warning(
                "No group ID provided. Using %s as group ID",
                self.group_id,
            )
        else:
            self.logger.info("Group ID is specified: %s", group_id)

    # TODO: save data to persistant storage
    def add(self, data: dict[str, object] | str) -> None:
        self.logger.info("Data received: %s", data)
