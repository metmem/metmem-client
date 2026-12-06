import logging
from typing import Any

_LOGGER_NAME = "metmem"
_LOG_FORMAT = "%(name)s: %(message)s"


class _ClientLoggerAdapter(logging.LoggerAdapter):
    def __init__(
        self,
        logger: logging.Logger,
        client_id: str,
        verbose: bool,
    ) -> None:
        super().__init__(logger, {"client_id": client_id})
        self.verbose = verbose

    def isEnabledFor(self, level: int) -> bool:
        return self.logger.isEnabledFor(level) and (
            level >= logging.WARNING or (self.verbose and level >= logging.INFO)
        )

    def process(
        self,
        msg: Any,
        kwargs: dict[str, Any],
    ) -> tuple[str, dict[str, Any]]:
        return f"[client={self.extra['client_id']}] {msg}", kwargs


def get_logger(name: str | None = None) -> logging.Logger:
    """Return a logger under the shared metmem namespace."""
    if not name or name == _LOGGER_NAME:
        logger_name = _LOGGER_NAME
    elif name.startswith(f"{_LOGGER_NAME}."):
        logger_name = name
    else:
        logger_name = f"{_LOGGER_NAME}.{name}"
    return logging.getLogger(logger_name)


def get_client_logger(client_id: str, verbose: bool) -> logging.LoggerAdapter:
    """Return a client logger with verbosity isolated to this adapter."""
    logger = get_logger("client")
    logger.setLevel(logging.INFO)
    _ensure_package_handler()
    return _ClientLoggerAdapter(logger, client_id, verbose)


def configure_logging(level: int = logging.INFO) -> None:
    """Configure one formatted stream handler for metmem loggers."""
    logger = logging.getLogger(_LOGGER_NAME)
    logger.setLevel(level)
    _ensure_package_handler()


def _ensure_package_handler() -> None:
    logger = logging.getLogger(_LOGGER_NAME)
    logger.propagate = False

    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter(_LOG_FORMAT))
        logger.addHandler(handler)
