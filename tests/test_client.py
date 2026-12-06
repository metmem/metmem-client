import pytest

from metmem import MetmemClient
from metmem.config import MetmemConfig
from metmem.logger import shutdown_logging


@pytest.fixture(autouse=True)
def stop_workspace_log_listeners():
    yield
    shutdown_logging()


def test_client_instances_have_independent_verbosity(tmp_path, capsys):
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

    shutdown_logging()
    output = capsys.readouterr().err
    assert "quiet warning" in output
    assert "hidden info" not in output
    assert "visible info" in output


def test_client_creates_default_workspace_config_when_omitted(tmp_path):
    client = MetmemClient(workspace_root=tmp_path)

    assert client.config == MetmemConfig()
    assert (tmp_path / ".metmem" / "config.json").is_file()
    assert (tmp_path / ".metmem" / "data").is_dir()


def test_client_logs_to_workspace_when_settings_are_explicit(tmp_path):
    client = MetmemClient(config={}, workspace_root=tmp_path)

    assert client.config == MetmemConfig()
    assert (tmp_path / ".metmem" / "metmem.log").is_file()


def test_client_accepts_metmem_config_without_loading_workspace(tmp_path):
    config = MetmemConfig()

    client = MetmemClient(config=config, workspace_root=tmp_path)

    assert client.config == config
    assert (tmp_path / ".metmem" / "metmem.log").is_file()
    assert not (tmp_path / ".metmem" / "config.json").exists()


def test_client_accepts_no_parameters(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    client = MetmemClient()
    assert client is not None


@pytest.mark.parametrize(
    ("payload", "expected_fragments"),
    [
        pytest.param("New log", ("New log",), id="string"),
        pytest.param(
            {
                "id": "data-id",
                "data": {
                    "a": 0,
                    "b": "string",
                },
            },
            ("data-id", "'a': 0", "'b': 'string'"),
            id="mapping",
        ),
    ],
)
def test_add_logs_payload(
    tmp_path,
    capsys,
    payload,
    expected_fragments,
):
    client = MetmemClient(
        group_id="test-group",
        verbose=1,
        config={},
        workspace_root=tmp_path,
    )
    capsys.readouterr()
    client.add(payload)
    shutdown_logging()
    log_output = capsys.readouterr().err
    file_output = (tmp_path / ".metmem" / "metmem.log").read_text(encoding="utf-8")

    for fragment in expected_fragments:
        assert fragment in log_output
        assert fragment in file_output
