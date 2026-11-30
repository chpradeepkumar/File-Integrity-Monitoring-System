"""Human-readable TXT and machine-readable JSON integrity reports."""

import json
from datetime import datetime
from pathlib import Path

from .config import PROJECT_TITLE, REPORTS_DIR, ensure_directories

ALLOWED_SUFFIXES = {".txt", ".json"}
MAX_REPORT_BYTES = 2_000_000


def build_report(folder_path, scan_timestamp, comparison, total_files, errors=None, status="COMPLETED"):
    """Create the report dictionary shared by TXT and JSON output."""
    counts = comparison.get("counts", {})
    return {
        "project_title": PROJECT_TITLE,
        "scan_timestamp": scan_timestamp,
        "selected_folder": str(folder_path),
        "total_files_scanned": total_files,
        "unchanged_files": list(comparison.get("ok", [])),
        "modified_files": list(comparison.get("modified", [])),
        "added_files": list(comparison.get("added", [])),
        "deleted_files": list(comparison.get("deleted", [])),
        "errors": list(errors or []),
        "final_summary": {
            "status": status,
            "unchanged": counts.get("ok", len(comparison.get("ok", []))),
            "modified": counts.get("modified", len(comparison.get("modified", []))),
            "added": counts.get("added", len(comparison.get("added", []))),
            "deleted": counts.get("deleted", len(comparison.get("deleted", []))),
            "inaccessible": len(errors or []),
        },
    }


def format_report_text(report):
    """Render a report as a clean, readable TXT document."""
    summary = report.get("final_summary", {})
    lines = [
        "=" * 56,
        " FILE INTEGRITY MONITORING SYSTEM",
        "       PYTHON + SHA-256",
        "=" * 56,
        f"Project         : {report.get('project_title', '')}",
        f"Scan timestamp  : {report.get('scan_timestamp', '')}",
        f"Selected folder : {report.get('selected_folder', '')}",
        f"Files scanned   : {report.get('total_files_scanned', 0)}",
        "",
        f"UNCHANGED FILES ({len(report.get('unchanged_files', []))})",
    ]
    lines.extend(f"[OK] {path}" for path in report.get("unchanged_files", []))
    lines.append("")
    lines.append(f"MODIFIED FILES ({len(report.get('modified_files', []))})")
    lines.extend(f"[MODIFIED] {path}" for path in report.get("modified_files", []))
    lines.append("")
    lines.append(f"ADDED FILES ({len(report.get('added_files', []))})")
    lines.extend(f"[ADDED] {path}" for path in report.get("added_files", []))
    lines.append("")
    lines.append(f"DELETED FILES ({len(report.get('deleted_files', []))})")
    lines.extend(f"[DELETED] {path}" for path in report.get("deleted_files", []))
    lines.append("")
    lines.append(f"ERRORS / INACCESSIBLE FILES ({len(report.get('errors', []))})")
    for item in report.get("errors", []):
        lines.append(f"[ERROR] {item.get('path', 'unknown')}: {item.get('error', 'error')}")
    lines.extend(
        [
            "",
            "FINAL SCAN SUMMARY",
            f"  Status: {summary.get('status', 'COMPLETED')}",
            f"  Unchanged: {summary.get('unchanged', 0)}",
            f"  Modified: {summary.get('modified', 0)}",
            f"  Added: {summary.get('added', 0)}",
            f"  Deleted: {summary.get('deleted', 0)}",
            f"  Inaccessible: {summary.get('inaccessible', 0)}",
            "=" * 56,
            "",
        ]
    )
    return "\n".join(lines)


def _next_report_path(stem, suffix):
    ensure_directories()
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    candidate = REPORTS_DIR / f"{stem}{suffix}"
    counter = 1
    while candidate.exists():
        candidate = REPORTS_DIR / f"{stem}_{counter}{suffix}"
        counter += 1
    return candidate


def save_json_report(report):
    """Save a JSON report and return its path."""
    stem = "report_" + datetime.now().strftime("%Y%m%d_%H%M%S")
    target = _next_report_path(stem, ".json")
    with target.open("w", encoding="utf-8") as file_handle:
        json.dump(report, file_handle, indent=2, sort_keys=True)
        file_handle.write("\n")
    return target


def save_txt_report(report):
    """Save a readable TXT report and return its path."""
    stem = "report_" + datetime.now().strftime("%Y%m%d_%H%M%S")
    target = _next_report_path(stem, ".txt")
    target.write_text(format_report_text(report), encoding="utf-8")
    return target


def list_reports():
    """Return report paths sorted by filename."""
    if not REPORTS_DIR.is_dir():
        return []
    return sorted(
        path for path in REPORTS_DIR.iterdir()
        if path.is_file() and path.suffix.lower() in ALLOWED_SUFFIXES
    )


def read_report(path):
    """Read a report from the reports folder with basic safety checks."""
    raw = Path(str(path).strip().strip('"'))
    candidate = raw if raw.is_absolute() else REPORTS_DIR / raw.name
    resolved = candidate.resolve()
    if resolved.parent != REPORTS_DIR.resolve():
        raise ValueError("Only reports inside the application's reports folder can be opened.")
    if resolved.suffix.lower() not in ALLOWED_SUFFIXES:
        raise ValueError("Unsupported report type. Open a .txt or .json report.")
    if not resolved.is_file():
        raise FileNotFoundError(f"Report not found: {resolved.name}")
    if resolved.stat().st_size > MAX_REPORT_BYTES:
        raise ValueError("Report is too large to display safely.")
    return resolved.read_text(encoding="utf-8")
