import logging

from metmem.logger import configure_logging, get_logger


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
