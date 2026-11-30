"""End-to-end test of the real baseline, scan, compare and report workflow."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fim import auditor, reporter
from fim.baseline import get_baseline_hashes, load_baseline, save_baseline
from fim.comparator import compare_hashes
from fim.scanner import scan_folder


class TestEndToEnd(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.base = Path(self.temporary_directory.name)
        self.root = self.base / "monitored"
        self.root.mkdir()
        self.baseline_path = self.base / "baseline.json"
        self.reports_dir = self.base / "reports"
        self.log_path = self.base / "audit.log"

    def tearDown(self):
        auditor.close_log_handlers()
        self.temporary_directory.cleanup()

    def test_full_demonstration_workflow(self):
        (self.root / "notes.txt").write_text("unchanged", encoding="utf-8")
        (self.root / "report.txt").write_text("original", encoding="utf-8")
        (self.root / "old.txt").write_text("to be deleted", encoding="utf-8")

        save_baseline(self.root, scan_folder(self.root), path=self.baseline_path)

        (self.root / "report.txt").write_text("modified content", encoding="utf-8")
        (self.root / "new.txt").write_text("added content", encoding="utf-8")
        (self.root / "old.txt").unlink()

        errors = []
        current = scan_folder(self.root, errors=errors)
        comparison = compare_hashes(get_baseline_hashes(load_baseline(self.baseline_path)), current)

        self.assertEqual(comparison["ok"], ["notes.txt"])
        self.assertEqual(comparison["modified"], ["report.txt"])
        self.assertEqual(comparison["added"], ["new.txt"])
        self.assertEqual(comparison["deleted"], ["old.txt"])
        self.assertEqual(errors, [])

        report = reporter.build_report(self.root, "2026-01-01T00:00:00+00:00", comparison, len(current), errors)
        with patch.object(reporter, "REPORTS_DIR", self.reports_dir):
            json_path = reporter.save_json_report(report)
            txt_path = reporter.save_txt_report(report)
            text = reporter.read_report(txt_path.name)
            self.assertEqual(json_path.suffix, ".json")
            self.assertIn("[OK] notes.txt", text)
            self.assertIn("[MODIFIED] report.txt", text)
            self.assertIn("[ADDED] new.txt", text)
            self.assertIn("[DELETED] old.txt", text)

        with patch.object(auditor, "AUDIT_LOG", self.log_path):
            auditor.log_scan_event(self.root, "COMPLETED", len(current), comparison, errors)
            entries = auditor.read_audit_log(log_path=self.log_path)
        self.assertIn("status=COMPLETED", entries[-1])
        self.assertIn("modified_files=report.txt", entries[-1])
        self.assertNotIn("modified content", entries[-1])


if __name__ == "__main__":
    unittest.main()
