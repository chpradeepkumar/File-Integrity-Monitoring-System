"""Tests for folder validation and recursive scanning."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fim import scanner


class TestScanner(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)

    def tearDown(self):
        self.temporary_directory.cleanup()

    def write_file(self, relative_path, content):
        path = self.root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def test_scan_folder_finds_nested_files(self):
        self.write_file("notes.txt", "first")
        self.write_file("subfolder/report.txt", "second")
        self.write_file("subfolder/deeper/example.txt", "third")

        errors = []
        hashes = scanner.scan_folder(self.root, errors=errors)

        self.assertEqual(len(hashes), 3)
        self.assertEqual(set(hashes), {"notes.txt", "subfolder/report.txt", "subfolder/deeper/example.txt"})
        self.assertTrue(all(len(value) == 64 for value in hashes.values()))
        self.assertEqual(errors, [])

    def test_invalid_folder_path_raises_friendly_error(self):
        with self.assertRaises(FileNotFoundError):
            scanner.validate_folder(self.root / "does_not_exist")
        file_path = self.write_file("plain.txt", "not a folder")
        with self.assertRaises(NotADirectoryError):
            scanner.validate_folder(file_path)
        with self.assertRaises(ValueError):
            scanner.validate_folder("   ")

    def test_inaccessible_file_is_reported_without_crash(self):
        self.write_file("good.txt", "readable")
        self.write_file("blocked.txt", "unreadable")
        real_calculator = scanner.calculate_sha256

        def sometimes_fails(path):
            if Path(path).name == "blocked.txt":
                return None
            return real_calculator(path)

        errors = []
        with patch.object(scanner, "calculate_sha256", side_effect=sometimes_fails):
            hashes = scanner.scan_folder(self.root, errors=errors)

        self.assertEqual(list(hashes), ["good.txt"])
        self.assertEqual(len(errors), 1)
        self.assertEqual(errors[0]["path"], "blocked.txt")

    def test_application_internal_files_are_skipped(self):
        self.write_file("notes.txt", "included")
        self.write_file("baseline.json", "excluded")
        with patch.object(scanner, "is_app_internal_file", side_effect=lambda path: Path(path).name == "baseline.json"):
            hashes = scanner.scan_folder(self.root)
        self.assertEqual(list(hashes), ["notes.txt"])

    def test_empty_folder_returns_empty_dictionary(self):
        self.assertEqual(scanner.scan_folder(self.root), {})


if __name__ == "__main__":
    unittest.main()
