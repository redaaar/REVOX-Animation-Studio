# REVOX dashboard and video delivery

The Arabic dashboard source lives in `dashboard/`. GitHub Actions publishes it to the
`gh-pages` branch. The expected site URL is:
https://redaaar.github.io/REVOX-Animation-Studio/

## One-time GitHub Pages setup
After the first successful dashboard publish, open the repository Settings → Pages.
Under Build and deployment, choose **Deploy from a branch**, select branch **gh-pages**
and folder **/(root)**, then Save. GitHub Pages account/repository eligibility still applies.
The URL becomes active after GitHub finishes its first deployment.

The dashboard polls the public GitHub Actions API and shows recent runs and latest commit.
It displays a video player only when `dashboard/media/demo.mp4` exists.

## Render and publish a preview
Register a separate machine as a GitHub Actions self-hosted runner with labels `linux`
and `blender`. Install Blender, FFmpeg, ffprobe and project dependencies. Then open
Actions → REVOX Blender render (self-hosted) → Run workflow. The preview job builds a
Blender character, renders a short MP4, validates its streams/duration, uploads downloadable
Actions artifacts, and publishes the preview into the dashboard.

GitHub-hosted free runners are not a guaranteed free GPU render service. The render workflow
does not start until a matching self-hosted worker is connected.

## MP4 validation
Run:
`python -m revox_studio.video_qa production/renders/hero-preview.mp4 --min-duration 1`
Add `--require-audio` for final dialogue videos. This checks stream metadata, not artistic
quality, Arabic pronunciation, lip-sync quality or visual continuity; those need human review.


## Free-first cloud CPU preview
A separate `render-cloud-preview.yml` workflow uses a temporary GitHub-hosted Ubuntu runner,
installs Blender and FFmpeg, renders the short preview with Cycles CPU, validates the MP4,
uploads a downloadable Actions artifact, and republishes the dashboard with an embedded player.
It is a small proof-of-pipeline render, not a GPU render farm or a suitable guarantee for
20–30 minute episode production. Public repository runner allowances and GitHub policy apply.
