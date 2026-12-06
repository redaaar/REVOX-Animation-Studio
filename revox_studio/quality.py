"""Pre-production validation checks."""
from __future__ import annotations
import csv
import json
from pathlib import Path

def check_episode(folder: Path) -> list[str]:
    issues = []
    manifest = folder / "manifest.json"
    shots = folder / "shot-list.csv"
    if not manifest.exists():
        issues.append("manifest.json is missing")
    else:
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
            duration = data.get("target_duration_minutes")
            if not isinstance(duration, int) or not 1 <= duration <= 60:
                issues.append("target_duration_minutes must be an integer from 1 to 60")
        except (ValueError, OSError):
            issues.append("manifest.json is invalid JSON or unreadable")
    if not shots.exists():
        issues.append("shot-list.csv is missing")
    else:
        try:
            with shots.open(encoding="utf-8-sig", newline="") as f:
                rows = list(csv.DictReader(f))
            if not rows:
                issues.append("shot-list.csv has no shots")
            ids = [r.get("shot_id", "") for r in rows]
            if any(not x for x in ids):
                issues.append("one or more shots have no shot_id")
            if len(ids) != len(set(ids)):
                issues.append("shot IDs are not unique")
        except (OSError, csv.Error):
            issues.append("shot-list.csv cannot be read")
    return issues
