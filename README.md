# REVOX Animation Studio

Free-first toolkit for planning and organizing Arabic 3D animation production.

**Stage: MVP foundation.** This repository does not yet generate a finished 20–30 minute episode. Full rendering requires a Blender worker with sufficient compute, memory, and storage.

## Quick start (Python 3.11+)
```bash
python -m pip install -e .
revox-studio new-episode --title "الحلقة التجريبية" --number 1
revox-studio validate production/episodes/episode-001
```

## Structure
- `revox_studio/`: episode planning CLI and validation
- `blender/`: procedural Blender preview script
- `production/`: episode packages and render guidance
- `.github/workflows/`: CI and weekly preparation

GitHub Actions handles lightweight automation, not a guaranteed free render farm. Never commit API keys or large render files. See [production pipeline](docs/PRODUCTION_PIPELINE.md) and [LICENSE](LICENSE).
