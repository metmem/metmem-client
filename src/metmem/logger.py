import atexit
import hashlib
import logging
import logging.handlers
import queue
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

_LOGGER_NAME = "metmem"
_LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"
_LOG_DATE_FORMAT = "%Y-%m-%dT%H:%M:%SZ"
_WORKSPACE_SINKS: dict[Path, "_WorkspaceSink"] = {}
_SINKS_LOCK = threading.RLock()


@dataclass
class _WorkspaceSink:
    logger: logging.Logger
    queue_handler: logging.handlers.QueueHandler
    listener: logging.handlers.QueueListener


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


def get_client_logger(
    log_directory: Path | str,
    client_id: str,
    verbose: bool,
) -> logging.LoggerAdapter:
    """Return a client logger that asynchronously writes to its workspace log."""
    directory = Path(log_directory).expanduser().resolve()
    directory.mkdir(parents=True, exist_ok=True)

    with _SINKS_LOCK:
        sink = _WORKSPACE_SINKS.get(directory)
        if sink is None:
            sink = _create_workspace_sink(directory)
            _WORKSPACE_SINKS[directory] = sink

    return _ClientLoggerAdapter(sink.logger, client_id, verbose)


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
        handler.setFormatter(_make_formatter())
        logger.addHandler(handler)


def _create_workspace_sink(directory: Path) -> _WorkspaceSink:
    directory_hash = hashlib.sha256(str(directory).encode("utf-8")).hexdigest()[:16]
    logger = get_logger(f"workspace.{directory_hash}")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    log_queue: queue.Queue[logging.LogRecord] = queue.Queue()
    queue_handler = logging.handlers.QueueHandler(log_queue)
    file_handler = logging.handlers.RotatingFileHandler(
        directory / "metmem.log",
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    stream_handler = logging.StreamHandler()
    file_handler.setFormatter(_make_formatter())
    stream_handler.setFormatter(_make_formatter())

    listener = logging.handlers.QueueListener(
        log_queue,
        file_handler,
        stream_handler,
        respect_handler_level=True,
    )
    logger.addHandler(queue_handler)
    listener.start()
    return _WorkspaceSink(logger, queue_handler, listener)


def _make_formatter() -> logging.Formatter:
    formatter = logging.Formatter(_LOG_FORMAT, datefmt=_LOG_DATE_FORMAT)
    formatter.converter = time.gmtime
    return formatter


def shutdown_logging() -> None:
    """Drain and close all asynchronous workspace log handlers."""
    with _SINKS_LOCK:
        sinks = list(_WORKSPACE_SINKS.values())
        _WORKSPACE_SINKS.clear()

        for sink in sinks:
            sink.listener.stop()
            sink.logger.removeHandler(sink.queue_handler)
            sink.queue_handler.close()
            for handler in sink.listener.handlers:
                handler.flush()
                handler.close()


atexit.register(shutdown_logging)
