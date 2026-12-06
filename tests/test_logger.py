import logging

from metmem.logger import (
    configure_logging,
    get_client_logger,
    get_logger,
    shutdown_logging,
)


def test_get_logger_uses_metmem_namespace():
    assert get_logger("client").name == "metmem.client"
    assert get_logger("metmem.config").name == "metmem.config"
    assert get_logger().name == "metmem"


def test_configure_logging_is_idempotent(monkeypatch):
    package_logger = logging.getLogger("metmem")
    monkeypatch.setattr(package_logger, "handlers", [])
    monkeypatch.setattr(package_logger, "level", logging.NOTSET)
    monkeypatch.setattr(package_logger, "propagate", True)

    configure_logging()
    configure_logging(logging.DEBUG)

    assert len(package_logger.handlers) == 1
    assert package_logger.level == logging.DEBUG
    assert package_logger.propagate is False


def test_client_logger_writes_queued_records_to_workspace_file(tmp_path):
    log_directory = tmp_path / ".metmem"
    client_logger = get_client_logger(log_directory, "test-client", verbose=True)

    client_logger.info("async file log marker")
    shutdown_logging()

    log_contents = (log_directory / "metmem.log").read_text(encoding="utf-8")
    assert "INFO" in log_contents
    assert "[client:test-client]" in log_contents
    assert "async file log marker" in log_contents
