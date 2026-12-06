import logging

from metmem import MetmemClient
from metmem.config import MetmemConfig


def test_client_instances_have_independent_verbosity(tmp_path, monkeypatch, capsys):
    package_logger = logging.getLogger("metmem")
    monkeypatch.setattr(package_logger, "handlers", [])
    monkeypatch.setattr(package_logger, "propagate", True)
    monkeypatch.setattr(package_logger, "level", logging.NOTSET)

    quiet_client = MetmemClient(
        group_id="quiet",
        config={},
        workspace_root=tmp_path,
    )
    verbose_client = MetmemClient(
        group_id="verbose",
        verbose=1,
        config={},
        workspace_root=tmp_path,
    )
    quiet_client.logger.warning("quiet warning")
    quiet_client.logger.info("hidden info")
    verbose_client.logger.info("visible info")

    output = capsys.readouterr().err
    assert "quiet warning" in output
    assert "hidden info" not in output
    assert "visible info" in output


def test_client_creates_default_workspace_config_when_omitted(tmp_path):
    client = MetmemClient(workspace_root=tmp_path)

    assert client.config == MetmemConfig()
    assert (tmp_path / ".metmem" / "config.json").is_file()
    assert (tmp_path / ".metmem" / "data").is_dir()


def test_client_wraps_explicit_settings_in_config_without_loading_workspace(tmp_path):
    client = MetmemClient(config={}, workspace_root=tmp_path)

    assert client.config == MetmemConfig()
    assert not (tmp_path / ".metmem").exists()


def test_client_accepts_metmem_config_without_loading_workspace(tmp_path):
    config = MetmemConfig()

    client = MetmemClient(config=config, workspace_root=tmp_path)

    assert client.config == config
    assert not (tmp_path / ".metmem").exists()


def test_client_accepts_no_parameters():
    client = MetmemClient()
    assert client is not None
