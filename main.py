"""Command-line interface for the File Integrity Monitoring System.

Run with: python main.py
"""

from fim.auditor import configure_logging, log_scan_event, read_audit_log
from fim.baseline import (
    baseline_exists,
    get_baseline_hashes,
    load_baseline,
    save_baseline,
    timestamp_now,
)
from fim.comparator import compare_hashes
from fim.config import BASELINE_FILE, AUDIT_LOG, PROJECT_TITLE
from fim.reporter import (
    build_report,
    list_reports,
    read_report,
    save_json_report,
    save_txt_report,
)
from fim.scanner import scan_folder, validate_folder

BANNER_WIDTH = 41
MENU = (
    "1. Create New Baseline",
    "2. Scan and Check File Integrity",
    "3. View Previous Audit Logs",
    "4. View Previous Reports",
    "5. Exit",
)


def print_banner():
    """Print the application heading and numbered menu."""
    print("=" * BANNER_WIDTH)
    print(" FILE INTEGRITY MONITORING SYSTEM")
    print("       PYTHON + SHA-256")
    print("=" * BANNER_WIDTH)
    for option in MENU:
        print(option)
    print("=" * BANNER_WIDTH)


def ask_yes_no(question):
    """Ask a question that requires an explicit yes or no answer."""
    while True:
        answer = input(f"{question} [y/N]: ").strip().lower()
        if answer in ("y", "yes"):
            return True
        if answer in ("n", "no", ""):
            return False
        print("[ERROR] Please type 'y' for yes or 'n' for no.")


def prompt_folder():
    """Ask for a folder and validate it with a friendly error message."""
    folder_text = input("Enter folder path to monitor: ").strip()
    try:
        return validate_folder(folder_text)
    except (ValueError, OSError) as exc:
        print(f"[ERROR] {exc}")
        return None


def print_scan_errors(errors):
    """Show unreadable files without exposing any file contents."""
    if not errors:
        return
    print(f"[WARNING] {len(errors)} file(s) could not be scanned:")
    for item in errors:
        print(f"  - {item['path']}: {item['error']}")


def handle_create_baseline():
    """Menu option 1: scan a folder and store its SHA-256 baseline."""
    print("\n--- CREATE NEW BASELINE ---")
    root = prompt_folder()
    if root is None:
        return

    errors = []
    hashes = scan_folder(root, errors=errors)
    print(f"Successfully scanned {len(hashes)} file(s).")
    print_scan_errors(errors)

    if not hashes:
        print("[WARNING] No readable files were found in this folder.")

    if baseline_exists():
        print(f"[WARNING] A baseline already exists at: {BASELINE_FILE}")
        if not ask_yes_no("Do you want to replace it?"):
            print("Baseline was not changed.")
            return

    try:
        target = save_baseline(root, hashes, errors, replace=True)
    except OSError as exc:
        print(f"[ERROR] Could not save baseline: {exc}")
        return

    print(f"[SUCCESS] Baseline saved to: {target}")
    print("[NOTE] A JSON baseline can itself be modified and is not tamper-proof.")
    print("[NOTE] Protect it with access controls or secure storage.")


def handle_integrity_scan():
    """Menu option 2: compare a fresh scan with the stored baseline."""
    print("\n--- SCAN AND CHECK FILE INTEGRITY ---")
    try:
        baseline = load_baseline()
    except (FileNotFoundError, ValueError) as exc:
        print(f"[ERROR] {exc}")
        return

    root = prompt_folder()
    if root is None:
        return

    errors = []
    current_hashes = scan_folder(root, errors=errors)
    comparison = compare_hashes(get_baseline_hashes(baseline), current_hashes)
    scan_time = timestamp_now()

    print(f"\nScan time: {scan_time}")
    print(f"Folder   : {root}")
    print("-" * 48)
    for item in comparison["statuses"]:
        print(f"[{item['status']}] {item['path']}")
    if not comparison["statuses"]:
        print("No files were available for comparison.")
    print("-" * 48)

    counts = comparison["counts"]
    print(
        f"Summary: {counts['ok']} OK, {counts['modified']} MODIFIED, "
        f"{counts['added']} ADDED, {counts['deleted']} DELETED"
    )
    print_scan_errors(errors)

    status = "COMPLETED_WITH_ERRORS" if errors else "COMPLETED"
    try:
        log_scan_event(root, status, len(current_hashes), comparison, errors)
        print(f"Audit event written to: {AUDIT_LOG}")
    except OSError as exc:
        print(f"[WARNING] Audit event could not be written: {exc}")

    report = build_report(
        root,
        scan_time,
        comparison,
        len(current_hashes),
        errors,
        status,
    )
    try:
        json_path = save_json_report(report)
        txt_path = save_txt_report(report)
        print(f"JSON report saved to: {json_path}")
        print(f"TXT report saved to  : {txt_path}")
    except OSError as exc:
        print(f"[WARNING] Report could not be saved: {exc}")


def handle_view_logs():
    """Menu option 3: display recent audit entries."""
    print("\n--- PREVIOUS AUDIT LOGS ---")
    print(f"Log file: {AUDIT_LOG}\n")
    for entry in read_audit_log(limit=20):
        print(entry)


def handle_view_reports():
    """Menu option 4: list reports and display the selected one."""
    print("\n--- PREVIOUS REPORTS ---")
    reports = list_reports()
    if not reports:
        print("No reports found. Run an integrity scan first.")
        return

    for number, report in enumerate(reports, start=1):
        print(f"{number}. {report.name}")

    answer = input("\nEnter report number to view (or 'q' to go back): ").strip().lower()
    if answer in ("q", "quit", "back", ""):
        return
    try:
        index = int(answer) - 1
    except ValueError:
        print("[ERROR] Please enter a valid number or 'q'.")
        return
    if index < 0 or index >= len(reports):
        print("[ERROR] Report number is out of range.")
        return
    try:
        print()
        print(read_report(reports[index]))
    except (ValueError, OSError) as exc:
        print(f"[ERROR] {exc}")


def main():
    """Run the interactive menu until the user chooses to exit."""
    configure_logging()
    print(f"Welcome to {PROJECT_TITLE}")

    while True:
        print()
        print_banner()
        try:
            choice = input("Enter your choice (1-5): ").strip()
        except KeyboardInterrupt:
            print("\nExiting safely. Goodbye!")
            break

        handlers = {
            "1": handle_create_baseline,
            "2": handle_integrity_scan,
            "3": handle_view_logs,
            "4": handle_view_reports,
        }
        if choice in handlers:
            try:
                handlers[choice]()
            except KeyboardInterrupt:
                print("\nOperation cancelled.")
        elif choice == "5":
            print("Exiting safely. Goodbye!")
            break
        else:
            print("[ERROR] Invalid choice. Please enter a number from 1 to 5.")

        if choice != "5":
            try:
                input("\nPress Enter to continue...")
            except KeyboardInterrupt:
                print("\nExiting safely. Goodbye!")
                break


if __name__ == "__main__":
    main()
