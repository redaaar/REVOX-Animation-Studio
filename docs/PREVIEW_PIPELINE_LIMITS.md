# Preview pipeline time limits

The short technical preview pipeline bounds external processes so a stalled tool
cannot occupy a cloud worker until the workflow-level timeout.

- Blender scene generation and preview rendering: 20 minutes.
- FFmpeg MP4 encoding: 5 minutes.
- A timeout exits the pipeline with a stage-specific error message.

These limits apply to the short preview command, not to a 20–30 minute finished
episode. Longer productions need a separate render profile and resumable scene
or shot jobs rather than simply increasing these preview limits.

Run the focused checks with:

```bash
python -m unittest discover -s tests -p 'test_pipeline_stages.py' -v
```
