# File Integrity Monitoring System Using Python and SHA-256 Hashing

A beginner-friendly, fully working cybersecurity project that detects changes in files inside a selected folder using SHA-256 fingerprints.

**Project owner:** Tushar Sharma, GLA University, Mathura, B.Tech Computer Science and Engineering, 3rd Year.
**Project type:** CodeAlpha Cyber Security Internship Project.

---

## 1. Project Introduction

A File Integrity Monitoring (FIM) system checks whether files have remained unchanged. It is used in security to detect accidental edits, unintended deletions, or unauthorised additions to important files.

This project:

1. Calculates a SHA-256 hash for every accessible file in a folder.
2. Saves the first set of hashes as a **baseline** in `data/baseline.json`.
3. On later scans, recalculates hashes and compares them with the baseline.
4. Reports four states: **OK**, **MODIFIED**, **ADDED**, and **DELETED**.
5. Writes an audit log and both TXT and JSON reports automatically.

The project uses only the Python standard library, so it runs on Windows, Linux and macOS without installing extra packages.

---

## 2. Problem Statement

Files can change without our knowledge. A configuration file may be edited, a report may be deleted, or a new unexpected file may appear. Manually checking every file is slow and unreliable.

A hashing-based monitoring tool solves this by converting each file into a short fixed-length fingerprint. If the file content changes, the fingerprint changes. Comparing today's fingerprints with a saved baseline gives a quick and reliable integrity check.

---

## 3. Project Objectives

- Generate SHA-256 hashes using chunk-based file reading.
- Scan folders recursively, including nested subfolders.
- Store a baseline in JSON with timestamp, version and algorithm information.
- Compare baseline hashes with current hashes.
- Clearly display OK, MODIFIED, ADDED and DELETED files.
- Record scan events in an audit log.
- Generate readable TXT and machine-readable JSON reports.
- Provide a simple menu-driven command-line interface.
- Include automated tests for all important scenarios.

---

## 4. Technologies Used

| Technology | Purpose |
| --- | --- |
| Python 3 | Main programming language |
| `hashlib` | SHA-256 hash generation |
| `pathlib` | Cross-platform path handling |
| `os` | Folder validation and recursive walking |
| `json` | Baseline and JSON report storage |
| `datetime` | Scan timestamps |
| `logging` | Audit log creation |
| `unittest` | Automated testing |

No third-party dependencies are required.

---

## 5. Project Architecture

The project follows a modular design. Each Python file has one clear responsibility:

```
CLI (main.py)
    |
    +-- config.py        paths, constants, directory setup
    +-- scanner.py       validate folder, walk folder tree
    |       +-- hash_utils.py    SHA-256 chunked hashing
    +-- baseline.py      create/save/load baseline JSON
    +-- comparator.py    OK / MODIFIED / ADDED / DELETED
    +-- auditor.py       audit log of scan events
    +-- reporter.py      TXT and JSON reports
```

Data flow:

```
Folder -> scan_folder() -> current hashes
Baseline JSON -> load_baseline() -> old hashes
old hashes + current hashes -> compare_hashes() -> statuses
statuses -> audit log + reports + CLI output
```

The application only **reads** monitored files. It never executes, edits or deletes them.

---

## 6. Folder Structure

```
File-Integrity-Monitoring-System/
|
|-- main.py                      CLI menu and application flow
|-- requirements.txt             Documents that no extra packages are needed
|-- README.md                    Full project documentation
|-- .gitignore                   Ignore Python cache and temporary files
|
|-- fim/
|   |-- __init__.py              Package marker and version
|   |-- config.py                Paths, constants and helper checks
|   |-- hash_utils.py            calculate_sha256()
|   |-- scanner.py               validate_folder(), scan_folder()
|   |-- baseline.py              Baseline create/save/load functions
|   |-- comparator.py            compare_hashes()
|   |-- auditor.py               Audit logging and log viewing helper
|   |-- reporter.py              Report building, saving and reading
|
|-- data/
|   `-- baseline.json            Stored SHA-256 baseline
|-- logs/
|   `-- audit.log                Scan-event audit log
|-- reports/                     Generated TXT and JSON reports
|
|-- sample_files/                Extra sample files for general testing
|   |-- notes.txt
|   |-- report.txt
|   `-- example.txt
|
|-- demo_files/                  Exact three-file demonstration folder
|   |-- notes.txt                Expected: OK
|   |-- report.txt               Edit this: expected MODIFIED
|   `-- old.txt                  Delete this: expected DELETED
|
`-- tests/
    |-- test_hash_utils.py       Hashing tests
    |-- test_scanner.py          Scanning and invalid path tests
    |-- test_comparator.py       Status classification tests
    |-- test_baseline.py         Baseline storage tests
    `-- test_integration.py      Full real-workflow test
```

`reports/` may contain generated report files after scans.

---

## 7. SHA-256 Explanation

SHA-256 (Secure Hash Algorithm, 256-bit) is a cryptographic hash function. It takes any input data and produces a 64-character hexadecimal string.

Example:

```
"hello" -> 2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824
```

Important properties:

- The same content always produces the same hash.
- Changing even one byte produces a completely different hash.
- It is practically impossible to find two different files with the same SHA-256 hash.
- A hash is one-way: the original file content cannot be recovered from it.

This project uses SHA-256, not MD5 or SHA-1, because MD5 and SHA-1 are considered weak for security use.

---

## 8. How the System Works

1. The user chooses option **1** and enters a folder path.
2. `validate_folder()` checks that the path exists and is a readable folder.
3. `scan_folder()` walks the folder tree and calls `calculate_sha256()` for each file.
4. `save_baseline()` writes relative paths and hashes into `data/baseline.json`.
5. The user chooses option **2**, enters a folder and a fresh scan is performed.
6. `compare_hashes()` checks each file:
   - same hash -> **OK**
   - different hash -> **MODIFIED**
   - only in current scan -> **ADDED**
   - only in baseline -> **DELETED**
7. The CLI prints each status, `auditor.py` writes one audit line, and `reporter.py` saves JSON and TXT reports.

The scanner skips the application's own `data/`, `logs/` and `reports/` folders so baseline, logs and reports are not hashed as monitored content.

---

## 9. Main Functions and Responsibilities

| File | Function | Responsibility |
| --- | --- | --- |
| `fim/hash_utils.py` | `calculate_sha256(file_path)` | Read a file in chunks and return its SHA-256 digest; return `None` on errors. |
| `fim/scanner.py` | `validate_folder(folder_path)` | Validate user input and return an absolute folder path. |
| `fim/scanner.py` | `scan_folder(folder_path, errors=None)` | Recursively hash accessible files and collect error details. |
| `fim/baseline.py` | `create_baseline_document()` | Build the JSON document with timestamp, version, algorithm, files and errors. |
| `fim/baseline.py` | `save_baseline()` | Save JSON safely; require `replace=True` to overwrite an existing baseline. |
| `fim/baseline.py` | `load_baseline()` | Load and validate the baseline; explain clearly when it is missing. |
| `fim/baseline.py` | `get_baseline_hashes()` | Extract the path-to-hash mapping. |
| `fim/comparator.py` | `compare_hashes(old_hashes, current_hashes)` | Classify all files as OK, MODIFIED, ADDED or DELETED. |
| `fim/auditor.py` | `log_scan_event()` | Record scan time, folder, counts and changed file names (never file contents). |
| `fim/auditor.py` | `read_audit_log()` | Show previous audit entries. |
| `fim/reporter.py` | `build_report()` | Build a report dictionary from comparison results. |
| `fim/reporter.py` | `save_json_report()` / `save_txt_report()` | Save both report formats with timestamped names. |
| `fim/reporter.py` | `list_reports()` / `read_report()` | List and safely open saved reports. |
| `main.py` | `main()` | Run the interactive menu and connect all modules. |

---

## 10. Installation Instructions

1. Install Python 3.8 or newer from <https://www.python.org/downloads/>.
2. Verify the installation:

```bash
python --version
```

3. Download or copy this project folder.
4. Open a terminal inside the project folder:

```bash
cd File-Integrity-Monitoring-System
```

5. No package installation is required, but the requirements file is included:

```bash
pip install -r requirements.txt
```

---

## 11. How to Run the Application

From the project folder:

```bash
python main.py
```

The menu appears:

```
=========================================
 FILE INTEGRITY MONITORING SYSTEM
       PYTHON + SHA-256
=========================================
1. Create New Baseline
2. Scan and Check File Integrity
3. View Previous Audit Logs
4. View Previous Reports
5. Exit
=========================================
```

Enter a number from 1 to 5. Invalid input produces a clear error message.

---

## 12. How to Create a Baseline

1. Run `python main.py`.
2. Choose `1`.
3. Enter the folder path, for example:

```text
sample_files
```

or an absolute path such as:

```text
C:\Users\hp\File-Integrity-Monitoring-System\sample_files
```

4. The application displays the number of scanned files.

```text
Successfully scanned 3 file(s).
[SUCCESS] Baseline saved to: ...\data\baseline.json
```

If a baseline already exists, the application asks:

```text
Do you want to replace it? [y/N]:
```

The baseline is not overwritten unless you type `y` or `yes`.

---

## 13. How to Perform an Integrity Scan

1. Create a baseline first (option 1).
2. Change, add or delete files in the monitored folder.
3. Run `python main.py` and choose `2`.
4. Enter the same folder path.
5. The tool prints statuses and saves:
   - one audit line in `logs/audit.log`
   - one JSON report in `reports/`
   - one TXT report in `reports/`

If no baseline exists, the application says:

```text
[ERROR] No baseline found. Please create a baseline first using option 1.
```

---

## 14. Expected Output Examples

### Example A: No changes

```text
[OK] notes.txt
[OK] report.txt
[OK] example.txt
Summary: 3 OK, 0 MODIFIED, 0 ADDED, 0 DELETED
```

### Example B: Faculty demonstration

After editing `report.txt`, adding `new.txt` and deleting `old.txt`:

```text
[ADDED] new.txt
[OK] notes.txt
[DELETED] old.txt
[MODIFIED] report.txt
Summary: 1 OK, 1 MODIFIED, 1 ADDED, 1 DELETED
Audit event written to: ...\logs\audit.log
JSON report saved to: ...\reports\report_YYYYMMDD_HHMMSS.json
TXT report saved to  : ...\reports\report_YYYYMMDD_HHMMSS.txt
```

Files are sorted alphabetically in the output. The four required statuses are real results of hash comparison, not predefined text.

---

## 15. Testing Instructions

Run all automated tests from the project folder:

```bash
python -m unittest discover -s tests -v
```

Expected result:

```text
Ran 18 tests in 0.080s
OK
```

Test coverage:

| Test | Scenario | Expected result |
| --- | --- | --- |
| 1 | Baseline with three files | All three hashes stored |
| 2 | Scan with no changes | All files OK |
| 3 | Modify a file | File MODIFIED |
| 4 | Add a file | File ADDED |
| 5 | Delete a file | File DELETED |
| 6 | Empty folder | Empty scan handled correctly |
| 7 | Invalid folder path | Friendly error raised |
| 8 | Missing baseline | Clear "create a baseline first" message |
| 9 | Inaccessible file | Error recorded, no crash |
| 10 | Large file | Chunked hashing works correctly |

`tests/test_integration.py` performs the full real workflow using temporary files and checks the generated TXT report and audit log.

---

## 16. Security Benefits

- Uses SHA-256, a strong cryptographic hash function.
- Detects content changes, additions and deletions.
- Stores relative paths, so reports are readable and portable.
- Never executes scanned files.
- Never modifies or deletes monitored files.
- Handles missing files and permission errors safely.
- Audit logs contain event information only, not file contents.
- Baseline, logs and reports are kept outside the sample folders.
- Reports are limited to a safe size when opened in the CLI.

---

## 17. Project Limitations

Be honest about these points in a viva or demonstration:

1. A JSON baseline is **not tamper-proof**. Anyone who can edit it can change the stored hashes.
2. The application does **not** prove who changed a file or when the operating-system access happened. Audit logs record only scan events and detected changes.
3. This tool does **not** detect malware and does **not** prevent attacks. It only reports integrity changes.
4. A scheduled/real-time watcher is not implemented.
5. Very large folders take time because every file is hashed on every scan.
6. Symlinks are followed as ordinary files; unusual link loops are not specially handled.
7. Detection happens only when a scan is run.
8. Protecting the baseline requires separate access controls, read-only storage or a secure server.

---

## 18. Future Improvements

- Graphical user interface (GUI).
- Automatic scheduled scanning with Windows Task Scheduler or cron.
- Email or desktop notifications when changes are found.
- Web dashboard for audit history and trends.
- Signed or access-controlled baseline storage.
- Real-time folder monitoring.
- Database storage for large baselines.
- Exportable PDF reports.
- Role-based access control for reports.

These are intentionally not implemented so the basic system stays simple, reliable and easy to explain.

---

## 19. Conclusion

This project demonstrates a practical use of cryptographic hashing for file integrity monitoring. It covers folder scanning, baseline creation, comparison, audit logging and reporting using only Python's standard library. The modular structure makes it easy to understand, test and extend, which makes it suitable for a B.Tech final-year or internship project demonstration.

---

## Demonstration Guide for Faculty

Use the prepared `demo_files/` folder with exactly three files:

```
notes.txt
report.txt
old.txt
```

Steps:

1. Run `python main.py`.
2. Choose `1. Create New Baseline`.
3. Enter `demo_files`.
4. If asked to replace the existing baseline, type `y`.
5. Open `demo_files/report.txt` and change its content; save it.
6. Create `demo_files/new.txt`.
7. Delete `demo_files/old.txt`.
8. Run the application again and choose `2. Scan and Check File Integrity`.
9. Enter `demo_files`.
10. Show the real statuses, then choose `3` to show audit logs and `4` to show the saved report.

Expected statuses:

```text
[OK] notes.txt
[MODIFIED] report.txt
[ADDED] new.txt
[DELETED] old.txt
```
