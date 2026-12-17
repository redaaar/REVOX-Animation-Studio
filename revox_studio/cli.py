"""Episode package creation, planning, and validation CLI."""
from __future__ import annotations
import argparse
import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from .director import build_episode, save_episode_plan

def create_episode(title: str, number: int, root: Path) -> Path:
    folder = root / f"episode-{number:03d}"
    folder.mkdir(parents=True, exist_ok=False)
    manifest = {
        "project": "REVOX Animation Studio", "episode_number": number,
        "title": title, "language": "ar", "format": "2D + 3D animation",
        "target_duration_minutes": 25, "status": "planning",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "pipeline": {k: "pending" for k in
            ("script", "storyboard", "assets", "ai_video", "animation", "voice", "render", "edit", "review")}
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
    new = sub.add_parser("new-episode", help="Create a blank episode workspace")
    new.add_argument("--title", required=True)
    new.add_argument("--number", type=int, required=True)
    new.add_argument("--root", type=Path, default=Path("production/episodes"))
    plan = sub.add_parser("plan-episode", help="Generate a structured Arabic episode outline")
    plan.add_argument("--title", required=True)
    plan.add_argument("--premise", required=True)
    plan.add_argument("--characters", nargs="*", default=[])
    plan.add_argument("--minutes", type=int, default=25)
    plan.add_argument("--output", type=Path, default=Path("production/episode-plan.json"))
    check = sub.add_parser("validate", help="Validate an episode workspace")
    check.add_argument("folder", type=Path)
    args = parser.parse_args()
    if args.command == "new-episode":
        print(f"Created: {create_episode(args.title, args.number, args.root)}")
    elif args.command == "plan-episode":
        data = build_episode(args.title, args.premise, args.characters, args.minutes)
        save_episode_plan(data, args.output)
        print(f"Episode plan saved: {args.output} ({data['scene_count']} scenes)")
    else:
        errors = validate_episode(args.folder)
        if errors:
            print("\n".join(f"ERROR: {e}" for e in errors))
            raise SystemExit(1)
        print(f"OK: {args.folder}")

if __name__ == "__main__":
    main()
