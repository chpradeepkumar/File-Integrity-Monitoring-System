"""Baseline creation, storage and loading.

The baseline is a JSON document. It is convenient and human-readable, but
it is NOT tamper-proof: anyone who can edit the JSON can change the stored
hashes. Protecting it needs operating-system access controls or secure
storage outside the monitored machine.
"""

import json
import os
from datetime import datetime
from pathlib import Path

from .config import (
    BASELINE_FILE,
    BASELINE_VERSION,
    HASH_ALGORITHM,
    PROJECT_TITLE,
    ensure_directories,
)


def timestamp_now() -> str:
    """Return a readable local timestamp with timezone information."""
    return datetime.now().astimezone().isoformat(timespec="seconds")


def create_baseline_document(folder_path, hashes, errors=None):
    """Build the dictionary that will be written to baseline.json."""
    return {
        "project_title": PROJECT_TITLE,
        "baseline_version": BASELINE_VERSION,
        "algorithm": HASH_ALGORITHM,
        "created_at": timestamp_now(),
        "monitored_folder": str(folder_path),
        "file_count": len(hashes),
        "inaccessible_count": len(errors or []),
        "errors": list(errors or []),
        "files": dict(sorted(hashes.items())),
    }


def baseline_exists(path=BASELINE_FILE) -> bool:
    """Check whether a baseline file already exists."""
    return Path(path).is_file()


def load_baseline(path=BASELINE_FILE):
    """Load and validate a baseline document."""
    baseline_path = Path(path)
    if not baseline_path.is_file():
        raise FileNotFoundError(
            "No baseline found. Please create a baseline first using option 1."
        )
    try:
        document = json.loads(baseline_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Baseline file is unreadable or invalid JSON: {exc}") from exc
    if not isinstance(document, dict) or not isinstance(document.get("files"), dict):
        raise ValueError("Baseline file does not contain a valid 'files' section.")
    return document


def get_baseline_hashes(document) -> dict:
    """Extract only the path-to-hash mapping from a baseline document."""
    files = document.get("files", {}) if isinstance(document, dict) else {}
    if not isinstance(files, dict):
        raise ValueError("Baseline file does not contain a valid 'files' section.")
    return {
        str(path): str(digest)
        for path, digest in files.items()
        if isinstance(digest, str)
    }


def save_baseline(folder_path, hashes, errors=None, path=BASELINE_FILE, replace=False):
    """Save a baseline. Existing baselines require ``replace=True``."""
    target = Path(path)
    if target.exists() and not replace:
        raise FileExistsError(
            "A baseline already exists. Confirm replacement before overwriting it."
        )

    ensure_directories()
    document = create_baseline_document(folder_path, hashes, errors)
    temporary = target.with_name(target.name + ".tmp")
    try:
        with temporary.open("w", encoding="utf-8") as file_handle:
            json.dump(document, file_handle, indent=2, sort_keys=True)
            file_handle.write("\n")
        os.replace(temporary, target)
    except OSError:
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass
        raise
    return target
