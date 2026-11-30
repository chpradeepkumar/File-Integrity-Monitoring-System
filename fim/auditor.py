"""Audit logging of integrity scan events.

This log records scan activity and detected changes only. It never stores
file contents, and it does not record operating-system user access history.
"""

import logging
from datetime import datetime
from pathlib import Path

from .config import AUDIT_LOG, ensure_directories

LOGGER_NAME = "fim.audit"


def configure_logging(log_path=None):
    """Configure a file logger once and return it."""
    log_file = Path(log_path or AUDIT_LOG)
    log_file.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(logging.INFO)
    logger.propagate = False

    for handler in list(logger.handlers):
        if isinstance(handler, logging.FileHandler):
            if Path(handler.baseFilename) != log_file.resolve():
                logger.removeHandler(handler)
                handler.close()

    if not logger.handlers:
        handler = logging.FileHandler(log_file, encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(handler)

    return logger


def close_log_handlers():
    """Close open log files (useful before deleting log folders in tests)."""
    logger = logging.getLogger(LOGGER_NAME)
    for handler in list(logger.handlers):
        handler.flush()
        handler.close()
        logger.removeHandler(handler)


def log_scan_event(folder, status, total_files, comparison, errors=None):
    """Write one readable audit line describing a completed scan."""
    logger = configure_logging()
    ensure_directories()

    def names(key):
        return ", ".join(comparison.get(key, [])) or "-"

    error_summary = "; ".join(
        f"{item.get('path', 'unknown')}: {item.get('error', 'error')}"
        for item in (errors or [])
    ) or "-"

    counts = comparison.get("counts", {})
    logger.info(
        "%s | status=%s | folder=%s | total_files=%d | unchanged=%d | "
        "modified=%d | added=%d | deleted=%d | inaccessible=%d | "
        "modified_files=%s | added_files=%s | deleted_files=%s | errors=%s",
        datetime.now().astimezone().isoformat(timespec="seconds"),
        status,
        folder,
        total_files,
        counts.get("ok", len(comparison.get("ok", []))),
        counts.get("modified", len(comparison.get("modified", []))),
        counts.get("added", len(comparison.get("added", []))),
        counts.get("deleted", len(comparison.get("deleted", []))),
        len(errors or []),
        names("modified"),
        names("added"),
        names("deleted"),
        error_summary,
    )


def read_audit_log(limit=20, log_path=None):
    """Return the newest audit entries (newest last)."""
    path = Path(log_path or AUDIT_LOG)
    if not path.is_file():
        return ["No audit log entries yet."]
    try:
        lines = [line.rstrip("\n") for line in path.read_text(encoding="utf-8").splitlines()]
    except OSError as exc:
        return [f"Could not read audit log: {exc}"]
    entries = [line for line in lines if line.strip()]
    if limit is not None:
        entries = entries[-limit:]
    return entries or ["No audit log entries yet."]
