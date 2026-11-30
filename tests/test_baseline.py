"""Tests for baseline JSON creation, loading and overwrite protection."""

import json
import tempfile
import unittest
from pathlib import Path

from fim.baseline import (
    baseline_exists,
    create_baseline_document,
    get_baseline_hashes,
    load_baseline,
    save_baseline,
)


class TestBaseline(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary_directory.name)
        self.baseline_path = self.root / "baseline.json"
        self.hashes = {"notes.txt": "a" * 64, "report.txt": "b" * 64, "old.txt": "c" * 64}

    def tearDown(self):
        self.temporary_directory.cleanup()

    def test_save_baseline_stores_three_files(self):
        target = save_baseline(self.root, self.hashes, path=self.baseline_path)

        self.assertEqual(target, self.baseline_path)
        self.assertTrue(baseline_exists(self.baseline_path))
        document = load_baseline(self.baseline_path)
        self.assertEqual(get_baseline_hashes(document), self.hashes)
        self.assertEqual(document["file_count"], 3)
        self.assertEqual(document["algorithm"], "sha256")
        self.assertIn("created_at", document)
        self.assertIn("baseline_version", document)

    def test_existing_baseline_requires_confirmation(self):
        save_baseline(self.root, self.hashes, path=self.baseline_path)
        with self.assertRaises(FileExistsError):
            save_baseline(self.root, self.hashes, path=self.baseline_path)
        save_baseline(self.root, {"new.txt": "d" * 64}, path=self.baseline_path, replace=True)
        self.assertEqual(list(get_baseline_hashes(load_baseline(self.baseline_path))), ["new.txt"])

    def test_missing_baseline_has_clear_error(self):
        with self.assertRaisesRegex(FileNotFoundError, "create a baseline first"):
            load_baseline(self.baseline_path)

    def test_invalid_baseline_json_raises_value_error(self):
        self.baseline_path.write_text("{ not valid json", encoding="utf-8")
        with self.assertRaises(ValueError):
            load_baseline(self.baseline_path)
        self.baseline_path.write_text('{"other": 1}', encoding="utf-8")
        with self.assertRaises(ValueError):
            load_baseline(self.baseline_path)

    def test_empty_folder_baseline_is_valid(self):
        document = create_baseline_document(self.root, {}, [])
        self.assertEqual(document["files"], {})
        self.assertEqual(document["file_count"], 0)
        self.assertEqual(json.loads(json.dumps(document))["files"], {})


if __name__ == "__main__":
    unittest.main()
