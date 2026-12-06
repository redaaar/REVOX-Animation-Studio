"""Storyboard and shot-list helpers."""
from __future__ import annotations
import csv
from pathlib import Path

FIELDS = ["shot_id", "scene", "beat", "visual_description", "camera", "movement", "duration_seconds", "audio_cue", "status"]

def write_storyboard(rows: list[dict], output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    seen = set()
    with output.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for index, row in enumerate(rows, 1):
            item = {key: row.get(key, "") for key in FIELDS}
            item["shot_id"] = item["shot_id"] or f"SH{index:04d}"
            if item["shot_id"] in seen:
                raise ValueError(f"Duplicate shot_id: {item['shot_id']}")
            seen.add(item["shot_id"])
            item["status"] = item["status"] or "planned"
            writer.writerow(item)
