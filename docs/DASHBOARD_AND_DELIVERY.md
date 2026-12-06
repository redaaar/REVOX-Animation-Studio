# REVOX dashboard and video delivery

The Arabic dashboard is deployed from `dashboard/` by the GitHub Pages workflow.
It polls the public GitHub Actions API for recent workflow runs and the latest commit.

Expected site URL after the first successful Pages deployment:
https://redaaar.github.io/REVOX-Animation-Studio/

The dashboard does not invent render progress. The preview player appears only after
`render-self-hosted.yml` successfully renders, verifies and publishes
`dashboard/media/demo.mp4`. The workflow also uploads the .blend and MP4 as a
downloadable Actions artifact.

## Render worker requirement
Register a machine as a GitHub Actions self-hosted runner with labels `linux` and
`blender`, and install Blender, FFmpeg, ffprobe and Python project dependencies.
GitHub-hosted free runners are not treated as a free GPU render service.

## MP4 validation
Run:
`python -m revox_studio.video_qa production/renders/hero-preview.mp4 --min-duration 1`
Add `--require-audio` for final dialogue videos. This checks stream metadata, not artistic
quality, Arabic pronunciation, lip-sync quality or visual continuity; those need human review.
