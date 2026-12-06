import unittest
from pathlib import Path
from revox_studio.video_qa import inspect
class VideoQATests(unittest.TestCase):
 def test_missing_video_is_rejected_before_ffprobe(self):
  with self.assertRaises(FileNotFoundError):
   inspect(Path("missing-revox-test.mp4"))
if __name__=="__main__":unittest.main()
