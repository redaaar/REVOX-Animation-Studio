# REVOX Character Rig & Frame Engine

This document supersedes any interpretation of the studio as merely an image-to-video generator. The core product is a character rigging, skeletal animation, keyframe and frame-rendering system. Diffusion video generation is optional and must not replace editable bone animation.

## User experience
Input: one character image (2D or 3D source) and a natural-language motion instruction, e.g. "walk five steps, stop, turn right, raise the right hand and wave".
Output: an editable rig, bone/joint tracks, keyframes, interpolated per-frame transforms, rendered frames and a final video.

## Pipeline
1. Character analysis: detect silhouette, body parts, joints, front/back ordering and occlusions. Ask for correction when limbs overlap or hidden regions cannot be inferred reliably.
2. 2D branch: segment the character into layered parts; inpaint hidden regions behind joints; create a deformable mesh per part; create a hierarchical 2D skeleton (root, hips, spine, neck, head, shoulders, elbows, wrists, fingers, knees, ankles); bind mesh vertices to bones with weights. Support IK controls and sprite/mesh deformation.
3. 3D branch: reconstruct a textured 3D character from image/turnaround; generate an armature; skin/weight-paint the mesh; validate joint orientation and deformation. A single image cannot reveal unseen sides, so use inferred geometry and provide a review step or request front/side/back views for reliable production.
4. Motion planning: parse text into action segments, duration, root path, contacts and target poses. Generate skeletal motion using a compatible text-to-motion model; retarget model joints to the studio's canonical rig.
5. Animation editor: expose timeline, keyframes, bone controls, IK targets, curves, onion-skin/ghost frames, playback, undo and editable motion clips.
6. Frame solver: interpolate transforms between keys using quaternion interpolation for 3D rotations and suitable 2D angle/curve interpolation; enforce joint limits, foot planting and collision/contact constraints. Generate every output frame from the rig; do not rely on an image diffusion model to invent each frame.
7. Render/export: render frames through Blender (3D) or the 2D renderer; assemble image sequence with FFmpeg; run MP4 QA. Preserve project source (rig, mesh, keyframes, curves) alongside MP4.

## Candidate open models and components
- 3D text-to-motion: NVIDIA Kimodo-SOMA-RP. It accepts text, duration and pose constraints and outputs root translation plus 30-joint rotations at 30 fps, with a documented maximum of 10 seconds per generated motion. NVIDIA Open Model License; check its terms for the intended distribution and product.
- Alternative 3D text-to-motion: Tencent HY-Motion 1.0 / Lite. Text-to-skeleton motion; model card lists 26GB VRAM for standard and 24GB for Lite. License is Tencent Hunyuan Community License, not a blanket permissive commercial license; review before commercial distribution.
- Image-to-3D rigging reference: Homunculus (GPL-3.0) demonstrates a one-image to textured 3D model, 52-bone rig and text/video-driven animation pipeline, with 24GB GPU requirements stated by its author. Treat as a reference or separately isolated integration; GPL obligations must be reviewed before copying code into this project.
- 2D rig: implement editable mesh + hierarchical bones + weighted skinning and IK in the REVOX renderer; use segmentation/inpainting models as replaceable components. Do not assume a general image-to-video model produces an editable rig.

## Important constraints
- A single flat image does not contain hidden body parts or back-side geometry. The system must infer/inpaint and offer a manual correction step; automatic results are not guaranteed.
- Motion models output skeleton motion, not a complete character mesh or final episode.
- Generate motions in short clips, then connect them with transitions and continuity checks.
- A 20–30 minute episode requires many shots, asset reuse, motion reuse, review and rendering; it is not a single model inference.
- Check each model/code/data license independently before commercial use.

## First vertical-slice milestone
A) Upload one full-body 2D character PNG.
B) Create editable layered cutout, skeleton and bone weights; show the rig overlay.
C) Enter "raise left arm and wave".
D) Produce editable bone keyframes and all intermediate frames at 24 fps.
E) Preview, adjust keyframes, export PNG sequence and MP4.
F) Repeat with a 3D character via Blender armature and Kimodo motion retargeting.
