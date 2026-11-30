"""Shared configuration for the File Integrity Monitoring System.

All paths are derived from this file's location, so the application works
from any current working directory.
"""

from pathlib import Path

PROJECT_TITLE = "File Integrity Monitoring System Using Python and SHA-256 Hashing"

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
LOGS_DIR = PROJECT_ROOT / "logs"
REPORTS_DIR = PROJECT_ROOT / "reports"

BASELINE_FILE = DATA_DIR / "baseline.json"
AUDIT_LOG = LOGS_DIR / "audit.log"

BASELINE_VERSION = "1.0"
HASH_ALGORITHM = "sha256"
CHUNK_SIZE = 64 * 1024

# The application must not hash its own evidence files when the project
# folder itself is selected for monitoring.
INTERNAL_DIRECTORIES = (DATA_DIR, LOGS_DIR, REPORTS_DIR)


def ensure_directories() -> None:
    """Create the data, logs and reports folders if they do not exist."""
    for directory in (DATA_DIR, LOGS_DIR, REPORTS_DIR):
        directory.mkdir(parents=True, exist_ok=True)


def is_app_internal_file(file_path: Path) -> bool:
    """Return True for baseline, log or report files owned by this app."""
    try:
        resolved = Path(file_path).resolve()
    except OSError:
        return False

    for directory in INTERNAL_DIRECTORIES:
        try:
            resolved.relative_to(directory.resolve())
            return True
        except ValueError:
            continue
    return False
