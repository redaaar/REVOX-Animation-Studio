"""Episode package creation and validation CLI."""
from __future__ import annotations
import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path

def create_episode(title: str, number: int, root: Path) -> Path:
    folder = root / f"episode-{number:03d}"
    folder.mkdir(parents=True, exist_ok=False)
    manifest = {
        "project": "REVOX Animation Studio", "episode_number": number,
        "title": title, "language": "ar", "format": "3D animation",
        "target_duration_minutes": 25, "status": "planning",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "pipeline": {k: "pending" for k in
            ("script", "storyboard", "assets", "animation", "voice", "render", "edit", "review")}
    }
    (folder / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (folder / "story.md").write_text(
        f"# {title}\n\n## الفكرة الرئيسية\nاكتب ملخص الحلقة هنا.\n\n"
        "## الشخصيات\n- الاسم والوصف والدافع\n\n## السيناريو والحوار\nاكتب المشاهد بالعربية الفصحى.\n",
        encoding="utf-8")
    (folder / "voice-ar.txt").write_text("# الحوار الصوتي\n\nضع اسم المتحدث قبل كل جملة.\n", encoding="utf-8")
    with (folder / "shot-list.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["shot_id", "scene", "description", "camera", "duration_seconds", "status"])
        w.writerow(["S001", "01", "لقطة افتتاحية تجريبية", "wide", 8, "planned"])
    return folder

def validate_episode(folder: Path) -> list[str]:
    errors = []
    for name in ("manifest.json", "story.md", "shot-list.csv", "voice-ar.txt"):
        if not (folder / name).is_file():
            errors.append(f"Missing required file: {name}")
    p = folder / "manifest.json"
    if p.exists():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
            if not data.get("title"): errors.append("Manifest title is empty")
            if not isinstance(data.get("episode_number"), int): errors.append("episode_number must be an integer")
        except (json.JSONDecodeError, OSError) as e:
            errors.append(f"Invalid manifest: {e}")
    return errors

def main():
    parser = argparse.ArgumentParser(prog="revox-studio")
    sub = parser.add_subparsers(dest="command", required=True)
    new = sub.add_parser("new-episode")
    new.add_argument("--title", required=True)
    new.add_argument("--number", type=int, required=True)
    new.add_argument("--root", type=Path, default=Path("production/episodes"))
    check = sub.add_parser("validate")
    check.add_argument("folder", type=Path)
    args = parser.parse_args()
    if args.command == "new-episode":
        print(f"Created: {create_episode(args.title, args.number, args.root)}")
    else:
        errors = validate_episode(args.folder)
        if errors:
            print("\n".join(f"ERROR: {e}" for e in errors))
            raise SystemExit(1)
        print(f"OK: {args.folder}")

if __name__ == "__main__":
    main()
