#!/usr/bin/env python3
"""BOSS Cartoon Video Maker — deterministic 2D cartoon video with Urdu narration.

Run: python make_video.py
Output: output/boss_cartoon_story.mp4

This is a lightweight, reproducible first version. It uses Pillow for original
2D cartoon frames, gTTS for Urdu narration, and FFmpeg for final MP4 encoding.
No website, web app, or GUI is created.
"""
from __future__ import annotations

import math
import os
import subprocess
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
    from gtts import gTTS
    import arabic_reshaper
    from bidi.algorithm import get_display
except ImportError as exc:
    raise SystemExit("Install dependencies first: pip install -r requirements.txt") from exc

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
WORK = OUT / "work"
OUT.mkdir(exist_ok=True)
WORK.mkdir(exist_ok=True)

WIDTH, HEIGHT, FPS = 1280, 720, 24
# Recurring original characters: same colors, clothing and proportions in every scene.
SKY = (155, 211, 245)
INK = (35, 42, 55)
BLUE = (46, 112, 185)
GOLD = (245, 184, 62)
GREEN = (73, 155, 105)
SKIN = (211, 151, 111)

STORY = [
    ("صبح کا وقت تھا۔ علی اور مریم اپنے گاؤں کے باغ میں کھیلنے آئے۔",
     "A New Morning", "صبح کا خوبصورت دن"),
    ("اچانک انہیں ایک چھوٹا سا پرندہ زمین پر بیٹھا ملا۔ وہ اڑ نہیں پا رہا تھا۔",
     "A Little Bird", "انہیں ایک ننھا پرندہ ملا"),
    ("علی نے کہا، ہمیں اس کی مدد کرنی چاہیے۔ مریم نے پانی کا پیالہ لیا۔",
     "Let's Help", "دونوں نے مدد کا فیصلہ کیا"),
    ("انہوں نے پرندے کو محفوظ سایہ دار جگہ پر رکھا اور اس کے لیے پانی رکھا۔",
     "A Safe Place", "پرندے کو آرام دیا"),
    ("کچھ دیر بعد پرندہ بہتر محسوس کرنے لگا اور اپنے پر ہلانے لگا۔",
     "Feeling Better", "پرندہ بہتر ہونے لگا"),
    ("مریم نے کہا، اسے کسی بڑے اور ماہر شخص کی مدد بھی چاہیے۔",
     "Ask for Help", "انہوں نے بڑوں سے مدد لی"),
    ("باغ کے مالی نے پرندے کو دیکھا اور اسے محفوظ طریقے سے سنبھالا۔",
     "Kindness Matters", "مالی نے مدد کی"),
    ("علی اور مریم خوش تھے۔ انہوں نے سیکھا کہ ہر جاندار کے ساتھ نرمی کرنی چاہیے۔",
     "The End", "مہربانی سب سے اچھی ہے"),
]

def font(size: int, bold: bool = False):
    candidates = [
        "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def centered(draw, xy, text, fnt, fill, anchor="mm"):
    # Shape Urdu/Arabic letters and reorder them for correct right-to-left display.
    if any("\u0600" <= ch <= "\u06ff" for ch in text):
        text = get_display(arabic_reshaper.reshape(text))
    draw.text(xy, text, font=fnt, fill=fill, anchor=anchor)

def draw_character(draw, x, y, scale, name, talking=False, step=0):
    # Stable model sheet: Ali wears blue; Maryam wears mustard. Only pose/mouth animate.
    r = int(52 * scale)
    shirt = BLUE if name == "Ali" else GOLD
    hair = (48, 38, 32)
    # body and legs
    draw.rounded_rectangle((x-r, y+55*scale, x+r, y+190*scale), radius=int(28*scale), fill=shirt, outline=INK, width=max(2,int(3*scale)))
    leg_shift = math.sin(step * 0.35) * 5 * scale
    draw.line((x-18*scale, y+185*scale, x-23*scale+leg_shift, y+255*scale), fill=INK, width=max(5,int(13*scale)))
    draw.line((x+18*scale, y+185*scale, x+23*scale-leg_shift, y+255*scale), fill=INK, width=max(5,int(13*scale)))
    draw.ellipse((x-48*scale, y+245*scale, x-5*scale, y+265*scale), fill=(70,48,40))
    draw.ellipse((x+5*scale, y+245*scale, x+48*scale, y+265*scale), fill=(70,48,40))
    # Distinct, consistent character designs: Ali has dark hair; Maryam wears a mustard hijab.
    if name == "Maryam":
        draw.ellipse((x-r-10*scale, y-r-10*scale, x+r+10*scale, y+r+34*scale),
                     fill=GOLD, outline=INK, width=max(2,int(3*scale)))
        draw.ellipse((x-r+8*scale, y-r+7*scale, x+r-8*scale, y+r+10*scale),
                     fill=SKIN, outline=INK, width=max(2,int(2*scale)))
    else:
        draw.ellipse((x-r, y-r, x+r, y+r), fill=SKIN, outline=INK, width=max(2,int(3*scale)))
        draw.pieslice((x-r-2, y-r-5, x+r+2, y+r//2), 180, 360, fill=hair)
    # eyes
    draw.ellipse((x-20*scale, y-5*scale, x-10*scale, y+7*scale), fill=INK)
    draw.ellipse((x+10*scale, y-5*scale, x+20*scale, y+7*scale), fill=INK)
    # mouth changes while narration is playing
    if talking and step % 2 == 0:
        draw.ellipse((x-10*scale, y+22*scale, x+10*scale, y+38*scale), fill=(105,45,48))
    else:
        draw.arc((x-13*scale, y+17*scale, x+13*scale, y+39*scale), 5, 175, fill=INK, width=max(2,int(3*scale)))

def make_background(scene_idx):
    im = Image.new("RGB", (WIDTH, HEIGHT), SKY)
    d = ImageDraw.Draw(im)
    # soft clouds
    for cx, cy in [(170,120),(540,95),(1020,135)]:
        d.ellipse((cx-65,cy-22,cx+15,cy+28), fill=(246,250,255))
        d.ellipse((cx-25,cy-48,cx+55,cy+30), fill=(246,250,255))
        d.ellipse((cx+15,cy-20,cx+85,cy+28), fill=(246,250,255))
    # distant hills and ground
    d.ellipse((-160,390,650,800), fill=(112,184,119))
    d.ellipse((420,360,1450,820), fill=(89,164,104))
    d.rectangle((0,565,WIDTH,HEIGHT), fill=(107,173,91))
    # trees
    for tx, ty in [(90,410),(1160,405)]:
        d.rectangle((tx-12,ty,tx+12,610), fill=(112,76,49))
        d.ellipse((tx-85,ty-125,tx+85,ty+35), fill=(55,139,78))
    # path
    d.polygon([(470,720),(810,720),(720,555),(590,555)], fill=(218,190,143))
    return im

def render_frame(scene_idx, frame_idx, total_frames, title, subtitle, speaker):
    im = make_background(scene_idx)
    d = ImageDraw.Draw(im)
    # small bird, consistently placed
    bx, by = 900, 475
    d.ellipse((bx-28,by-18,bx+28,by+18), fill=(246,220,88), outline=INK, width=3)
    d.ellipse((bx+10,by-16,bx+18,by-8), fill=INK)
    d.polygon([(bx+27,by-2),(bx+48,by+4),(bx+27,by+9)], fill=(231,133,49))
    # characters
    talking = (frame_idx % 8) < 4
    draw_character(d, 420, 365, 1.0, "Ali", talking and speaker == "Ali", frame_idx)
    draw_character(d, 625, 365, 1.0, "Maryam", talking and speaker == "Maryam", frame_idx+2)
    # top title banner
    d.rounded_rectangle((260,24,1020,92), radius=22, fill=(255,255,255), outline=(225,235,245), width=2)
    centered(d, (640,58), title, font(34, True), INK)
    # subtitle strip
    d.rounded_rectangle((120,620,1160,690), radius=18, fill=(255,255,255))
    centered(d, (640,655), subtitle, font(30, True), (37,75,55))
    return im

def ffmpeg_encode(video_path: Path, audio_path: Path, output_path: Path):
    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(video_path), "-i", str(audio_path),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-movflags", "+faststart", str(output_path)
    ]
    subprocess.run(cmd, check=True)

def main():
    try:
        from pydub import AudioSegment
    except ImportError:
        raise SystemExit("pydub missing. Run: pip install -r requirements.txt")
    if not shutil_which("ffmpeg"):
        raise SystemExit("FFmpeg is required. Install FFmpeg and retry.")
    audio_parts = []
    scene_frame_counts = []
    print("Creating Urdu narration...")
    for i, (line, title, subtitle) in enumerate(STORY):
        mp3 = WORK / f"voice_{i:02d}.mp3"
        gTTS(text=line, lang="ur", slow=False).save(str(mp3))
        clip = AudioSegment.from_file(mp3)
        # Quantize each scene to whole video frames, then pad audio to that exact duration.
        target_frames = math.ceil((len(clip) + 450) * FPS / 1000)
        target_ms = round(target_frames * 1000 / FPS)
        padded = clip + AudioSegment.silent(duration=max(0, target_ms - len(clip)))
        audio_parts.append(padded)
        scene_frame_counts.append(target_frames)
        print(f"  scene {i+1}/{len(STORY)}: {len(clip)/1000:.1f}s narration")
    narration = sum(audio_parts, AudioSegment.empty())
    # Lossless PCM WAV avoids MP3 encoder-padding differences at scene boundaries.
    audio_file = WORK / "narration.wav"
    narration.export(audio_file, format="wav")

    silent_video = WORK / "silent_video.mp4"
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
           "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "-",
           "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
           "-pix_fmt", "yuv420p", str(silent_video)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        for i, ((line, title, subtitle), frames) in enumerate(zip(STORY, scene_frame_counts)):
            speaker = "Ali" if i % 2 == 0 else "Maryam"
            for f in range(frames):
                frame = render_frame(i, f, frames, title, subtitle, speaker)
                proc.stdin.write(frame.tobytes())
            print(f"Rendered scene {i+1}/{len(STORY)}")
        proc.stdin.close()
        code = proc.wait()
        if code:
            raise RuntimeError(f"FFmpeg video rendering failed with exit code {code}")
    except Exception:
        if proc.stdin and not proc.stdin.closed:
            proc.stdin.close()
        proc.wait()
        raise

    final = OUT / "boss_cartoon_story.mp4"
    ffmpeg_encode(silent_video, audio_file, final)
    # Verify that both streams exist and their durations are aligned.
    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,duration",
         "-of", "default=noprint_wrappers=1", str(final)],
        check=True, capture_output=True, text=True
    )
    lines = probe.stdout.strip().splitlines()
    if "codec_type=video" not in lines or "codec_type=audio" not in lines:
        raise RuntimeError("Final MP4 is missing its audio or video stream.")
    durations = [float(line.split("=", 1)[1]) for line in lines if line.startswith("duration=")]
    if len(durations) >= 2 and abs(durations[0] - durations[1]) > (2 / FPS):
        raise RuntimeError(f"Audio/video duration mismatch: {durations}")
    print(f"\nDONE: {final}")
    print(f"Duration: {len(narration)/1000:.1f} seconds")
    print("Verified: MP4 contains audio and video with aligned total durations.")
    print("Note: Urdu TTS requires internet access during generation.")

def shutil_which(name):
    import shutil
    return shutil.which(name)

if __name__ == "__main__":
    main()
