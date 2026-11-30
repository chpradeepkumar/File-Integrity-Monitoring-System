"""Tests for baseline-versus-current comparison."""

import unittest

from fim.comparator import compare_hashes


class TestComparator(unittest.TestCase):
    def test_all_four_statuses_are_detected(self):
        old = {
            "notes.txt": "hash1",
            "report.txt": "hash2",
            "old.txt": "hash3",
        }
        current = {
            "notes.txt": "hash1",
            "report.txt": "CHANGED",
            "new.txt": "hash4",
        }

        result = compare_hashes(old, current)

        self.assertEqual(result["ok"], ["notes.txt"])
        self.assertEqual(result["modified"], ["report.txt"])
        self.assertEqual(result["added"], ["new.txt"])
        self.assertEqual(result["deleted"], ["old.txt"])
        self.assertEqual(
            result["statuses"],
            [
                {"path": "new.txt", "status": "ADDED"},
                {"path": "notes.txt", "status": "OK"},
                {"path": "old.txt", "status": "DELETED"},
                {"path": "report.txt", "status": "MODIFIED"},
            ],
        )
        self.assertEqual(result["counts"]["total_compared"], 4)

    def test_unchanged_files_are_ok(self):
        hashes = {"a.txt": "abc", "b.txt": "def"}
        result = compare_hashes(hashes, dict(hashes))
        self.assertEqual(result["ok"], ["a.txt", "b.txt"])
        self.assertEqual(result["counts"]["modified"], 0)

    def test_empty_baseline_marks_everything_added(self):
        result = compare_hashes({}, {"a.txt": "abc"})
        self.assertEqual(result["added"], ["a.txt"])
        self.assertEqual(result["counts"]["deleted"], 0)


if __name__ == "__main__":
    unittest.main()
