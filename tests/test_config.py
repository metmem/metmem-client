import pytest

from metmem.config import MetmemConfig, WorkspaceConfigStore


def test_workspace_config_store_rejects_missing_workspace(tmp_path):
    with pytest.raises(FileNotFoundError):
        WorkspaceConfigStore(tmp_path / "missing")


def test_workspace_config_store_rejects_file_as_workspace(tmp_path):
    workspace_file = tmp_path / "workspace"
    workspace_file.write_text("", encoding="utf-8")

    with pytest.raises(NotADirectoryError):
        WorkspaceConfigStore(workspace_file)


def test_load_creates_default_workspace_config(tmp_path):
    store = WorkspaceConfigStore(tmp_path)

    config = store.load()

    assert config == MetmemConfig()
    assert store.metmem_dir.is_dir()
    assert store.data_dir.is_dir()
    assert (
        MetmemConfig.model_validate_json(store.config_path.read_text(encoding="utf-8"))
        == config
    )


def test_load_reads_existing_workspace_config(tmp_path):
    store = WorkspaceConfigStore(tmp_path)
    store.metmem_dir.mkdir()
    store.config_path.write_text(
        '{"schema_version": 1, "settings": {}}',
        encoding="utf-8",
    )

    assert store.load() == MetmemConfig()
    assert store.data_dir.is_dir()
