"""File Integrity Monitoring System package.

Modules:
    hash_utils  - SHA-256 hashing
    scanner     - folder validation and recursive scanning
    baseline    - baseline JSON creation and loading
    comparator  - OK / MODIFIED / ADDED / DELETED classification
    auditor     - scan-event audit logging
    reporter    - TXT and JSON reports
    config      - shared paths and constants
"""

__version__ = "1.0.0"
