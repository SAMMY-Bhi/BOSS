# BOSS — Urdu 2D Cartoon Video Generator

BOSS creates an MP4 directly from Python code. It does not launch a website, app, or dashboard.

## Generate the cartoon

1. Install Python 3.10+ and FFmpeg.
2. Install packages: `pip install -r requirements.txt`
3. Run: `python make_video.py`
4. Output: `output/boss_cartoon_story.mp4`

## Kaggle Notebook

1. Upload `BOSS_Cartoon_Video.ipynb` to Kaggle.
2. Turn Internet on in Notebook settings (gTTS needs it for Urdu speech).
3. Run the notebook. The MP4 is created in the notebook's `output/` folder.

## GitHub Actions

Open the Actions tab, choose **Create Cartoon Video**, select **Run workflow**, and download the `BOSS-cartoon-video` artifact when the run completes.

## Current episode

The generator now contains a new nine-scene Urdu comedy, **"آخری سموسہ کہاں گیا؟"**, with recurring original characters Sana, Dadi, and Mithu the parrot. It draws its own 2D rooms, kitchen, courtyard, characters, captions, and animation frames. It is a hand-drawn/vector 2D cartoon approach inspired by the broad look of TV cartoons; it does not copy the exact characters or artwork from the reference clip.

Each scene's speech is generated separately. Its audio is padded to a whole number of video frames, and the final MP4 is checked for audio/video streams and close total-duration alignment.

## Important limitations

- Urdu speech is generated online by gTTS, so Internet access is required.
- Character mouth movement is timed to the active dialogue scene but is not phoneme-level AI lip-sync.
- The characters and backgrounds are original procedural drawings; they are not frame-for-frame replicas of the supplied reference video.
- The workflow uses CPU rendering. A GPU is not required for this Pillow/FFmpeg 2D animation.
