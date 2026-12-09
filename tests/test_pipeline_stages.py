import subprocess
import unittest
from unittest.mock import patch

from revox_studio.pipeline import (
    BLENDER_TIMEOUT_SECONDS,
    FFMPEG_TIMEOUT_SECONDS,
    run_stage,
)


class PipelineStageTests(unittest.TestCase):
    def test_stage_runs_with_its_timeout(self):
        with patch("revox_studio.pipeline.subprocess.run") as run:
            run_stage(["tool", "--version"], "Tool check", 12)
        run.assert_called_once_with(["tool", "--version"], check=True, timeout=12)

    def test_stage_timeout_has_a_clear_message(self):
        error = subprocess.TimeoutExpired(["blender"], 1200)
        with patch("revox_studio.pipeline.subprocess.run", side_effect=error):
            with self.assertRaisesRegex(SystemExit, "Blender scene generation/render timed out"):
                run_stage(["blender"], "Blender scene generation/render", 1200)

    def test_preview_stage_limits_are_bounded(self):
        self.assertEqual(BLENDER_TIMEOUT_SECONDS, 20 * 60)
        self.assertEqual(FFMPEG_TIMEOUT_SECONDS, 5 * 60)
        self.assertLess(BLENDER_TIMEOUT_SECONDS + FFMPEG_TIMEOUT_SECONDS, 35 * 60)


if __name__ == "__main__":
    unittest.main()
