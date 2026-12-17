# REVOX Animation Studio — AI video engine

## Accepted production profile
- Animation: 2D and 3D
- Motion input: one reference image + a written motion prompt
- Compute: cloud GPU worker
- Deliverable: Arabic episodes, target runtime 20–30 minutes
- Preserve the existing Python/Blender/Piper/FFmpeg pipeline.

## Model selection (initial)
| Role | Model | Why | Important limitation |
|---|---|---|---|
| Image + prompt to video | [Wan2.2-TI2V-5B-Diffusers](https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B-Diffusers) | Apache-2.0; official text-image-to-video model; 720p/24fps capability | Official single-GPU recipe asks for at least 24GB VRAM. Not a dependable free-Colab workload. |
| Character motion transfer (later optional mode) | [Wan2.2-Animate-14B](https://huggingface.co/Wan-AI/Wan2.2-Animate-14B) | Apache-2.0; preserves a supplied character while copying motion/expression | Requires a driving video, not image + text alone; therefore not the default engine for this accepted workflow. |
| 3D scene production | Blender + existing procedural pipeline | Editable geometry, rigging, camera, lighting and render passes | Video diffusion output is not an editable 3D scene. |
| Assembly and QC | Existing FFmpeg editor + MP4 QA | Build episode from shot files and validate output | Must be tested with real rendered shots and audio. |

## Production architecture
1. Episode planner writes an Arabic script and splits it into scenes and short shots.
2. Character bible stores reference images, wardrobe, palette, proportions and prompt fragments.
3. Shot planner creates one prompt per shot (English prompt for the initial video model; Arabic dialogue remains separate).
4. Cloud worker generates short video clips from the reference image and prompt.
5. Blender creates editable 3D assets/scenes where 3D control is required; 2D shots use the same reference-image workflow with a 2D/anime style prompt.
6. Piper/voice adapter creates dialogue audio; Arabic lip-sync/visemes remain a separate milestone and are not claimed complete.
7. FFmpeg assembles shots, narration, music and subtitles; QA checks duration, frame rate, resolution, audio and file integrity.
8. Episode is marked complete only after all required shots pass QC and the MP4 is published.

## Cloud and cost reality
Hugging Face model weights can be downloaded freely under their stated license, but GPU inference is not automatically free. Hugging Face Jobs is billed by the minute and requires a positive credit balance. Colab free GPU availability and VRAM vary; Wan2.2 TI2V-5B's official recipe requires at least 24GB VRAM, so do not promise it will run on a free T4/16GB session. Start with a short 3–5 second proof-of-pipeline on a suitable GPU before planning an episode. Store HF tokens as environment secrets; never commit tokens or private media.

## First milestone
Generate one short shot from a user-supplied image + prompt on a cloud GPU with >=24GB VRAM, save MP4, and pass the repository's existing video QA. Then integrate the worker with the episode shot queue. No 20–30 minute episode is considered complete until the full episode has rendered and passed QA.

## Useful official references
- [Wan2.2 TI2V-5B Diffusers model card](https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B-Diffusers)
- [Wan2.2 Animate model card](https://huggingface.co/Wan-AI/Wan2.2-Animate-14B)
- [Hugging Face Jobs pricing](https://huggingface.co/docs/hub/en/jobs-pricing)
- [Hugging Face Jobs guide](https://huggingface.co/docs/huggingface_hub/en/guides/jobs)
