"""Validate an MP4's container, duration, video geometry, and optional audio."""
import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path


FFPROBE_TIMEOUT_SECONDS = 60


def inspect(path: Path, ffprobe="ffprobe", min_duration=0.0, require_audio=False):
    if not path.is_file() or path.stat().st_size == 0:
        raise FileNotFoundError(path)
    if min_duration < 0:
        raise ValueError("min_duration must be zero or greater")

    exe = shutil.which(ffprobe)
    if not exe:
        raise RuntimeError("ffprobe executable not found")

    try:
        result = subprocess.run(
            [
                exe, "-v", "error", "-show_entries",
                "format=duration,size:stream=codec_type,codec_name,width,height,sample_rate,channels",
                "-of", "json", str(path),
            ],
            capture_output=True, text=True, check=True,
            timeout=FFPROBE_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired as error:
        raise TimeoutError(
            f"ffprobe timed out after {FFPROBE_TIMEOUT_SECONDS} seconds"
        ) from error

    data = json.loads(result.stdout)
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)

    if not video:
        raise ValueError("MP4 has no video stream")
    width, height = video.get("width"), video.get("height")
    if not isinstance(width, int) or not isinstance(height, int) or width <= 0 or height <= 0:
        raise ValueError("Video stream has invalid width or height")

    raw_duration = data.get("format", {}).get("duration")
    try:
        duration = float(raw_duration)
    except (TypeError, ValueError):
        raise ValueError("MP4 has no valid duration") from None
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("MP4 duration must be a finite positive number")
    if duration < min_duration:
        raise ValueError(f"Video too short: {duration:.2f}s")
    if require_audio and not audio:
        raise ValueError("MP4 has no audio stream")

    return {
        "file": str(path),
        "bytes": path.stat().st_size,
        "duration_seconds": duration,
        "video": video,
        "audio": audio,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file", type=Path)
    parser.add_argument("--min-duration", type=float, default=0)
    parser.add_argument("--require-audio", action="store_true")
    args = parser.parse_args()
    try:
        report = inspect(args.file, min_duration=args.min_duration, require_audio=args.require_audio)
        print(json.dumps(report, ensure_ascii=False, indent=2))
    except Exception as error:
        print("VIDEO_QA_FAILED:", error, file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
