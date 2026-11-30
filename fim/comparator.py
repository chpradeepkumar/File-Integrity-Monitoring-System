"""Compare a stored baseline with the hashes from a fresh scan."""

STATUS_OK = "OK"
STATUS_MODIFIED = "MODIFIED"
STATUS_ADDED = "ADDED"
STATUS_DELETED = "DELETED"


def compare_hashes(old_hashes, current_hashes):
    """Classify every known file as OK, MODIFIED, ADDED or DELETED."""
    old = dict(old_hashes or {})
    current = dict(current_hashes or {})

    result = {
        "ok": [],
        "modified": [],
        "added": [],
        "deleted": [],
        "statuses": [],
    }

    for path in sorted(set(old) | set(current)):
        in_old = path in old
        in_current = path in current

        if in_old and in_current:
            status = STATUS_OK if old[path] == current[path] else STATUS_MODIFIED
        elif in_current:
            status = STATUS_ADDED
        else:
            status = STATUS_DELETED

        result[status.lower()].append(path)
        result["statuses"].append({"path": path, "status": status})

    result["counts"] = {
        "total_compared": len(result["statuses"]),
        "ok": len(result["ok"]),
        "modified": len(result["modified"]),
        "added": len(result["added"]),
        "deleted": len(result["deleted"]),
    }
    return result
