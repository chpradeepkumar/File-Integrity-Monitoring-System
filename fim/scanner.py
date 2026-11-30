"""Folder validation and recursive SHA-256 scanning."""

import os
from pathlib import Path

from .config import is_app_internal_file
from .hash_utils import calculate_sha256


def validate_folder(folder_path):
    """Validate user input and return an absolute Path to the folder."""
    text = str(folder_path).strip().strip('"').strip("'")
    if not text:
        raise ValueError("Folder path cannot be empty.")

    path = Path(text).expanduser()
    if not path.exists():
        raise FileNotFoundError(f"Folder not found: {text}")
    if not path.is_dir():
        raise NotADirectoryError(f"The path is not a folder: {text}")
    if not os.access(path, os.R_OK):
        raise PermissionError(f"Permission denied while reading folder: {text}")
    return path.resolve()


def _relative_path(file_path: Path, root: Path) -> str:
    """Store paths with '/' separators so baselines are portable."""
    try:
        return file_path.resolve().relative_to(root).as_posix()
    except (OSError, ValueError):
        return str(file_path)


def scan_folder(folder_path, errors=None):
    """Return {relative_file_path: sha256_hexdigest} for a folder tree.

    ``errors`` may be an external list; inaccessible files are appended to
    it as dictionaries so the caller can show them in reports and logs.
    Monitored files are only read, never changed or deleted.
    """
    root = validate_folder(folder_path)
    local_errors = [] if errors is None else errors
    hashes = {}

    def record_error(exc):
        name = getattr(exc, "filename", None)
        display = _relative_path(Path(name), root) if name else str(root)
        local_errors.append({"path": display, "error": str(exc)})

    try:
        for directory, subdirectories, filenames in os.walk(root, onerror=record_error):
            subdirectories.sort()
            filenames.sort()
            current_directory = Path(directory)

            for filename in filenames:
                file_path = current_directory / filename
                if is_app_internal_file(file_path):
                    continue

                relative = _relative_path(file_path, root)
                digest = calculate_sha256(file_path)
                if digest is None:
                    local_errors.append(
                        {
                            "path": relative,
                            "error": "File could not be read (missing or permission denied).",
                        }
                    )
                else:
                    hashes[relative] = digest
    except OSError as exc:
        record_error(exc)

    return hashes
