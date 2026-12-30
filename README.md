# BOSS — Coding-to-Video (2D Cartoon MVP)

This repository creates an MP4 directly from Python code. It does **not** create a website, web app, or GUI.

## Run locally

1. Install Python 3.10+ and FFmpeg.
2. Install dependencies: `pip install -r requirements.txt`
3. Run: `python make_video.py`
4. Find the result at `output/boss_cartoon_story.mp4`

## Run on Kaggle

1. Upload `BOSS_Cartoon_Video.ipynb` as a Kaggle Notebook.
2. Enable Internet in Notebook settings (Urdu narration uses gTTS).
3. Run the notebook cell(s). The MP4 is written to `/kaggle/working/output/` and can be downloaded from the notebook output.

A GPU is not required for this first 2D renderer. Kaggle CPU is enough; selecting a GPU does not make this Pillow/FFmpeg animation faster.

## What this first version does

- Original recurring 2D characters (Ali in blue, Maryam in mustard).
- A different eight-scene Urdu story.
- Urdu narration generated per scene.
- Scene duration follows the generated narration length, reducing voice drift.
- A simple mouth movement during dialogue.
- H.264/AAC MP4 output.

## Honest limitations

This is a working first-generation 2D cartoon pipeline, not photorealistic AI video. Character motion and lip movement are procedural approximations, not neural lip-sync. gTTS requires internet and voice quality/availability depends on the service. The first story is included in `make_video.py`; customize the `STORY` list for a new plot while keeping the same character drawing code.

GitHub-hosted Actions runners do not provide a general-purpose GPU. Use Kaggle for notebook execution, or your own machine for local execution.
