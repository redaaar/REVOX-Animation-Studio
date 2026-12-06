import csv
import tempfile
import unittest
from pathlib import Path
from revox_studio.director import build_episode, save_episode_plan
from revox_studio.storyboard import write_storyboard
from revox_studio.quality import check_episode

class PipelineTests(unittest.TestCase):
    def test_episode_plan_scene_count_and_language(self):
        plan = build_episode("اختبار", "مغامرة تجريبية", ["ليلى"], 10)
        self.assertEqual(plan["language"], "ar")
        self.assertEqual(plan["scene_count"], 20)

    def test_reject_empty_premise(self):
        with self.assertRaises(ValueError):
            build_episode("عنوان", "", [])

    def test_storyboard_unique_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "shots.csv"
            write_storyboard([{"visual_description": "لقطة"}], path)
            with path.open(encoding="utf-8-sig", newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(rows[0]["shot_id"], "SH0001")

    def test_quality_reports_missing_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            issues = check_episode(Path(tmp))
            self.assertTrue(any("manifest" in x for x in issues))
            self.assertTrue(any("shot-list" in x for x in issues))

if __name__ == "__main__":
    unittest.main()
