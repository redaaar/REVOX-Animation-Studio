"""Rule-based episode planner. It creates a structured draft, not finished creative writing."""
from __future__ import annotations
import json
from pathlib import Path

def build_episode(title: str, premise: str, characters: list[str], target_minutes: int = 25) -> dict:
    if not title.strip() or not premise.strip():
        raise ValueError("title and premise are required")
    if not 1 <= target_minutes <= 60:
        raise ValueError("target_minutes must be between 1 and 60")
    names = [x.strip() for x in characters if x.strip()]
    if not names:
        names = ["الشخصية الرئيسية"]
    scene_count = max(4, round(target_minutes * 2))
    scenes = []
    for i in range(scene_count):
        scenes.append({
            "scene": i + 1,
            "heading": f"مشهد {i + 1:02d}",
            "dramatic_function": ["تقديم", "تطور", "عقبة", "حلقة وصل"][i % 4],
            "location": "يحدد لاحقاً",
            "characters": names[:],
            "summary": "اكتب الحدث والحوار والحركة هنا.",
            "estimated_seconds": round(target_minutes * 60 / scene_count),
            "shots": []
        })
    return {
        "title": title, "premise": premise, "language": "ar",
        "target_duration_minutes": target_minutes,
        "characters": names, "scene_count": scene_count, "scenes": scenes,
        "notice": "هذه بنية تخطيط أولية؛ يلزم تأليف الحوار ومراجعة الإيقاع يدوياً أو بمساعدة نموذج لغوي."
    }

def save_episode_plan(data: dict, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
