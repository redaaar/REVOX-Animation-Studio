# Video QA

`python -m revox_studio.video_qa <file.mp4> [--min-duration SECONDS] [--require-audio]`

The validator uses FFprobe (from FFmpeg) and exits non-zero when the file is empty, has no video stream, has invalid dimensions, has a missing/non-finite/zero duration, is shorter than the requested minimum, or lacks audio when `--require-audio` is set.

FFprobe is limited to 60 seconds per file. A timeout is reported as a clear QA failure rather than allowing a worker to hang indefinitely.

Audio is optional by default because silent previews are valid during visual pipeline development. This is metadata/stream QA; it does not yet detect black frames, frozen motion, clipping, or lip-sync drift. A successful check is not proof of a finished episode.
