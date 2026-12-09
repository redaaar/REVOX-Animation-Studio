"""Build the Blender character and encode a portable MP4 preview with FFmpeg."""
import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path


BLENDER_TIMEOUT_SECONDS = 20 * 60
FFMPEG_TIMEOUT_SECONDS = 5 * 60


def run_stage(command, stage, timeout):
    """Run one external tool with a hard limit and a stage-specific error."""
    try:
        subprocess.run(command, check=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise SystemExit(f"{stage} timed out after {timeout} seconds") from None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--blender", default="blender")
    parser.add_argument("--render-preview", action="store_true")
    parser.add_argument("--blend", type=Path, default=Path("production/assets/hero.blend"))
    parser.add_argument("--preview", type=Path, default=Path("production/renders/hero-preview.mp4"))
    args = parser.parse_args()

    blender = shutil.which(args.blender)
    if not blender:
        raise SystemExit("Blender executable not found")
    args.blend.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="revox-frames-") as temp_dir:
        frames_dir = Path(temp_dir) / "frames"
        command = [
            blender, "-b", "-P", "blender/create_character.py", "--",
            "--output", str(args.blend),
        ]
        if args.render_preview:
            command += ["--render-preview", str(frames_dir)]
        run_stage(command, "Blender scene generation/render", BLENDER_TIMEOUT_SECONDS)

        if not args.blend.is_file():
            raise SystemExit(f"Blender did not create the project: {args.blend}")

        if args.render_preview:
            ffmpeg = shutil.which("ffmpeg")
            if not ffmpeg:
                raise SystemExit("FFmpeg executable not found")
            args.preview.parent.mkdir(parents=True, exist_ok=True)
            pattern = str(frames_dir / "frame_%04d.png")
            encode = [
                ffmpeg, "-hide_banner", "-loglevel", "error", "-y",
                "-framerate", "24", "-i", pattern,
                "-c:v", "libx264", "-pix_fmt", "yuv420p",
                "-movflags", "+faststart", str(args.preview),
            ]
            run_stage(encode, "FFmpeg MP4 encoding", FFMPEG_TIMEOUT_SECONDS)
            if not args.preview.is_file() or args.preview.stat().st_size == 0:
                raise SystemExit("FFmpeg did not create a non-empty MP4")
            print("PREVIEW_OK", args.preview)

    print("PIPELINE_OK", args.blend)


if __name__ == "__main__":
    main()
