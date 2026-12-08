import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

from revox_studio.video_qa import inspect, FFPROBE_TIMEOUT_SECONDS


class VideoQATests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.video = Path(self.temp.name) / "preview.mp4"
        self.video.write_bytes(b"not-a-real-video")

    def probe(self, *, duration="2.0", video=None, audio=False):
        streams = [video or {
            "codec_type": "video", "codec_name": "h264", "width": 1280, "height": 720
        }]
        if audio:
            streams.append({"codec_type": "audio", "codec_name": "aac"})
        return Mock(stdout=json.dumps({
            "format": {"duration": duration, "size": str(self.video.stat().st_size)},
            "streams": streams,
        }))

    def run_probe(self, result, **kwargs):
        with patch("revox_studio.video_qa.shutil.which", return_value="/usr/bin/ffprobe"), \
             patch("revox_studio.video_qa.subprocess.run", return_value=result):
            return inspect(self.video, **kwargs)

    def test_missing_video_is_rejected_before_ffprobe(self):
        with self.assertRaises(FileNotFoundError):
            inspect(Path(self.temp.name) / "missing.mp4")

    def test_accepts_valid_video_and_reports_geometry(self):
        report = self.run_probe(self.probe(), min_duration=1)
        self.assertEqual(report["video"]["width"], 1280)
        self.assertEqual(report["duration_seconds"], 2.0)

    def test_rejects_zero_dimensions(self):
        with self.assertRaisesRegex(ValueError, "invalid width or height"):
            self.run_probe(self.probe(video={
                "codec_type": "video", "codec_name": "h264", "width": 0, "height": 720
            }))

    def test_rejects_missing_or_non_finite_duration(self):
        for duration in (None, "nan", "inf", "0"):
            with self.subTest(duration=duration):
                with self.assertRaisesRegex(ValueError, "duration"):
                    self.run_probe(self.probe(duration=duration))

    def test_can_require_audio(self):
        with self.assertRaisesRegex(ValueError, "no audio"):
            self.run_probe(self.probe(), require_audio=True)
        self.assertIsNotNone(self.run_probe(self.probe(audio=True), require_audio=True)["audio"])

    def test_ffprobe_has_a_timeout(self):
        with patch("revox_studio.video_qa.shutil.which", return_value="/usr/bin/ffprobe"), \
             patch("revox_studio.video_qa.subprocess.run", return_value=self.probe()) as run:
            inspect(self.video)
        self.assertEqual(run.call_args.kwargs["timeout"], FFPROBE_TIMEOUT_SECONDS)

    def test_ffprobe_timeout_has_a_clear_error(self):
        timeout = __import__("subprocess").TimeoutExpired("ffprobe", FFPROBE_TIMEOUT_SECONDS)
        with patch("revox_studio.video_qa.shutil.which", return_value="/usr/bin/ffprobe"), \
             patch("revox_studio.video_qa.subprocess.run", side_effect=timeout):
            with self.assertRaisesRegex(TimeoutError, "ffprobe timed out"):
                inspect(self.video)


if __name__ == "__main__":
    unittest.main()
