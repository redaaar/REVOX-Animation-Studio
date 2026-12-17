# REVOX Animation Studio

Free-first toolkit for planning and producing Arabic 3D animation.

**Current stage: production pipeline prototype.** It includes episode planning, a procedural
Blender character starter, a Piper TTS adapter, FFmpeg assembly, an MP4 metadata QA command,
and an Arabic operations dashboard. It does not yet produce a finished 20–30 minute episode.

## Dashboard
Expected URL after publishing and one-time GitHub Pages setup:
https://redaaar.github.io/REVOX-Animation-Studio/

The dashboard shows recent GitHub workflow activity and actual project-stage status.
A playable/downloadable preview appears only after a configured render worker successfully
renders, validates and publishes it.

## Quick start
```bash
python -m pip install -e .
python -m revox_studio.cli new-episode --title "الحلقة التجريبية" --number 1
python -m revox_studio.cli validate production/episodes/episode-001
```

## Media pipeline
- Build character: `python -m revox_studio.pipeline`
- Render preview: `python -m revox_studio.pipeline --render-preview`
- Check MP4: `python -m revox_studio.video_qa production/renders/hero-preview.mp4 --min-duration 1`
- Arabic voice: `python -m revox_studio.audio --script dialogue.csv --model models/arabic.onnx`
- Assemble shots: `python -m revox_studio.edit --clips shot1.mp4 shot2.mp4 --audio narration.wav`

## Important
A render worker must be separately provisioned and registered as a self-hosted GitHub Actions
runner. GitHub Actions is not a guaranteed free GPU render farm. The current character is
starter geometry; professional sculpting, skin deformation, full facial expressions, Arabic
viseme alignment and production-quality animation remain under development.

## AI video generation (cloud GPU)

The accepted 2D + 3D workflow and model/licensing notes are in [docs/AI_VIDEO_ENGINE.md](docs/AI_VIDEO_ENGINE.md).
The first image + text shot worker uses the Apache-2.0 [Wan2.2-TI2V-5B](https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B) model:

```bash
# Run on a CUDA cloud worker with at least 24 GB VRAM.
python -m pip install torch huggingface_hub
python cloud/wan22_ti2v_worker.py --image production/assets/character.png --prompt "A friendly cartoon hero waves, smiles and turns toward the camera in a sunny Moroccan village." --output production/renders/shot-001.mp4
python -m revox_studio.video_qa production/renders/shot-001.mp4 --min-duration 1
```

This is a short-shot proof of pipeline, not a full episode renderer. Free GPU availability is not guaranteed; see the model notes before provisioning compute.
