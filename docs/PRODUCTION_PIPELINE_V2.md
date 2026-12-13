# Production pipeline v2

Implemented source files:
- Blender procedural character builder: humanoid geometry, named armature bones, bone-parented
  body parts, eyes, a MouthOpen shape key, and a starter head idle animation.
- Piper TTS adapter: generates WAV dialogue files from CSV when Piper and an Arabic ONNX voice
  are installed separately.
- FFmpeg editor: concatenates rendered shots and optionally adds narration.
- Blender pipeline runner: saves a reusable .blend and optionally renders a preview.

Commands:
- python -m revox_studio.pipeline
- python -m revox_studio.pipeline --render-preview
- python -m revox_studio.audio --script dialogue.csv --model models/arabic.onnx
- python -m revox_studio.edit --clips shot1.mp4 shot2.mp4 --audio narration.wav

Limits: this is starter geometry, not a finished character. Bone parenting is not deformation
skinning; hands, hair, clothing, facial expression shapes, viseme timing, and Arabic lip-sync
remain future work. Piper needs an external Arabic voice model and its quality/license must be
checked. FFmpeg assembly has not yet been tested with real episode footage. Full 20–30 minute
MP4 production has not been rendered or validated. A cloud render requires a separately
provisioned self-hosted worker; GitHub Actions is not a free GPU render farm.

## Starter scene contract

Before saving the generated `.blend`, the Blender builder checks that the expected
root/spine/head and limb bones exist, the `MouthOpen` shape key belongs specifically
to the `Mouth` mesh, an active camera is assigned, and at least one AREA light exists.
This avoids a false pass when an unrelated mesh happens to contain a shape key with
the same name. A missing component stops scene
creation with an actionable error instead of saving an incomplete starter asset.

The pure-Python contract is in `blender/scene_contract.py` and is covered by
`tests/test_scene_contract.py`; these unit tests run in the normal CI suite without
requiring Blender. The actual Blender scene-generation check runs when the builder runs.


## Blender script import path

The character builder explicitly adds its own `blender/` directory to `sys.path`
before importing `scene_contract`. This is required for headless `blender -P`
execution on clean CI runners, where Blender may not include the script directory
in Python's module search path. A source-level regression test protects this order;
the daily workflow additionally exercises the real Blender process.

## Procedural mouth idle animation

The starter character now keys the existing `MouthOpen` shape-key value at a few
points during its 48-frame idle preview. This is only a procedural visual pulse to
prove that the facial control is animated and renderable; it is **not** dialogue-
synchronized animation, phoneme recognition, or Arabic lip-sync. Audio-driven
visemes remain future work and must be driven by timestamped speech data.
