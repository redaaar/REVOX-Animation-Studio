#!/usr/bin/env python3
"""Run one REVOX image+prompt video shot on a cloud GPU.

Requires a GPU with at least 24 GB VRAM for the official Wan2.2 TI2V-5B recipe.
The script deliberately fails early on smaller GPUs rather than pretending a free
Colab T4 is sufficient.
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path


REPO_URL = "https://github.com/Wan-Video/Wan2.2.git"
MODEL_ID = "Wan-AI/Wan2.2-TI2V-5B"


def run(command: list[str], cwd: Path | None = None) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, cwd=cwd, check=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", required=True, help="Path to the character/reference image")
    parser.add_argument("--prompt", required=True, help="Describe the desired shot motion and scene in English")
    parser.add_argument("--output", default="production/renders/wan-shot.mp4", help="Output MP4 path")
    parser.add_argument("--size", default="1280*704", help="Wan supported width*height size (default official 720p landscape)")
    parser.add_argument("--steps", type=int, default=30)
    parser.add_argument("--repo-dir", default=".cache/Wan2.2")
    args = parser.parse_args()

    image = Path(args.image).expanduser().resolve()
    if not image.is_file():
        parser.error(f"Reference image not found: {image}")

    try:
        import torch
    except ImportError:
        print("Install PyTorch with CUDA support before running this worker.", file=sys.stderr)
        return 2
    if not torch.cuda.is_available():
        print("No CUDA GPU detected. Run this script on a cloud GPU worker.", file=sys.stderr)
        return 2
    vram_gib = torch.cuda.get_device_properties(0).total_memory / (1024**3)
    print(f"GPU: {torch.cuda.get_device_name(0)} ({vram_gib:.1f} GiB VRAM)")
    if vram_gib < 23.5:
        print("Wan2.2 TI2V-5B official single-GPU recipe requires >=24GB VRAM. "
              "Choose a larger GPU; this worker will not start a likely-to-fail download.", file=sys.stderr)
        return 2

    repo_dir = Path(args.repo_dir).expanduser().resolve()
    if not (repo_dir / "generate.py").is_file():
        repo_dir.parent.mkdir(parents=True, exist_ok=True)
        if repo_dir.exists():
            shutil.rmtree(repo_dir)
        run(["git", "clone", "--depth", "1", REPO_URL, str(repo_dir)])

    run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], cwd=repo_dir)
    try:
        from huggingface_hub import snapshot_download
    except ImportError:
        run([sys.executable, "-m", "pip", "install", "-U", "huggingface_hub"])
        from huggingface_hub import snapshot_download

    model_dir = repo_dir / "Wan2.2-TI2V-5B"
    snapshot_download(repo_id=MODEL_ID, local_dir=str(model_dir))

    output = Path(args.output).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    command = [
        sys.executable, "generate.py",
        "--task", "ti2v-5B",
        "--size", args.size,
        "--ckpt_dir", str(model_dir),
        "--offload_model", "True",
        "--convert_model_dtype",
        "--t5_cpu",
        "--sample_steps", str(args.steps),
        "--image", str(image),
        "--prompt", args.prompt,
        "--save_file", str(output),
    ]
    run(command, cwd=repo_dir)
    if not output.is_file() or output.stat().st_size == 0:
        print(f"Generation finished but output MP4 was not found: {output}", file=sys.stderr)
        return 3
    print(f"Shot saved: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
