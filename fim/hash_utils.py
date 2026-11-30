"""SHA-256 file hashing helpers.

SHA-256 produces a 256-bit (64 hexadecimal character) fingerprint of a
file. Changing even one byte of the file changes the fingerprint.
"""

import hashlib
from pathlib import Path

from .config import CHUNK_SIZE


def calculate_sha256(file_path):
    """Return the SHA-256 hex digest of a file, or None if it is unreadable.

    The file is read in small chunks so even very large files do not need to
    be loaded completely into memory. Missing files and permission errors
    are handled by returning None instead of crashing the application.
    """
    try:
        path = Path(file_path)
        if not path.is_file():
            return None

        digest = hashlib.sha256()
        with path.open("rb") as file_handle:
            for chunk in iter(lambda: file_handle.read(CHUNK_SIZE), b""):
                digest.update(chunk)
        return digest.hexdigest()
    except (OSError, ValueError):
        return None
