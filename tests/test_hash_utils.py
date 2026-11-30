"""Tests for SHA-256 hash generation."""

import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fim import hash_utils


class TestHashUtils(unittest.TestCase):
    def test_known_sha256_value(self):
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "hello.txt"
            file_path.write_bytes(b"hello")
            self.assertEqual(
                hash_utils.calculate_sha256(file_path),
                "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824",
            )

    def test_missing_file_returns_none(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertIsNone(hash_utils.calculate_sha256(Path(directory) / "missing.txt"))

    def test_large_file_uses_chunked_reading(self):
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "large.bin"
            file_path.write_bytes(bytes(range(256)) * 1000)

            expected = hashlib.sha256()
            with patch.object(hash_utils, "CHUNK_SIZE", 1024):
                with file_path.open("rb") as handle:
                    for chunk in iter(lambda: handle.read(1024), b""):
                        expected.update(chunk)
                digest = hash_utils.calculate_sha256(file_path)

            self.assertEqual(digest, expected.hexdigest())
            self.assertEqual(len(digest), 64)

    def test_permission_error_returns_none(self):
        with tempfile.TemporaryDirectory() as directory:
            file_path = Path(directory) / "locked.txt"
            file_path.write_text("secret", encoding="utf-8")
            with patch.object(Path, "open", side_effect=PermissionError("denied")):
                self.assertIsNone(hash_utils.calculate_sha256(file_path))


if __name__ == "__main__":
    unittest.main()
