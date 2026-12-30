#!/usr/bin/env python3
"""BOSS — 2D illustrated Urdu cartoon episode generator.

Creates an original, colourful 2D TV-cartoon-style story with recurring characters,
scene-specific backgrounds, frame-based animation, Urdu captions and Urdu speech.
Run: python make_video.py
Output: output/boss_cartoon_story.mp4
"""
from __future__ import annotations

import math
import os
import shutil
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from gtts import gTTS
import arabic_reshaper
from bidi.algorithm import get_display
from pydub import AudioSegment

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
WORK = OUT / "work"
OUT.mkdir(exist_ok=True)
WORK.mkdir(exist_ok=True)

W, H, FPS = 1280, 720, 24
INK = (49, 35, 43)
CREAM = (255, 247, 226)
PURPLE = (130, 49, 111)
SANA_SKIN = (238, 177, 139)
DADI_SKIN = (197, 132, 99)
GREEN = (54, 145, 82)
GOLD = (244, 183, 54)

# Each scene is one spoken line. The same character design is reused throughout.
# The story is an original light comedy: "آخری سموسہ کہاں گیا؟"
SCENES = [
    {"bg":"living", "speaker":"Sana", "line":"اتوار کی صبح ثنا نے اعلان کیا، آج ناشتے میں آخری سموسہ صرف میرا ہوگا!", "caption":"آخری سموسہ صرف میرا!"},
    {"bg":"living", "speaker":"Dadi", "line":"دادی نے ہنستے ہوئے کہا، پہلے میز صاف کرو، پھر سموسے کا سوچنا۔", "caption":"پہلے میز صاف کرو!"},
    {"bg":"living", "speaker":"Mithu", "line":"طوطا مٹھو اچانک بولا، سموسہ؟ سموسہ؟ اور پلیٹ کے پاس جا بیٹھا۔", "caption":"مٹھو کی نظر سموسے پر!"},
    {"bg":"kitchen", "speaker":"Sana", "line":"ثنا واپس آئی تو پلیٹ خالی تھی۔ وہ چیخی، ارے! میرا سموسہ کہاں گیا؟", "caption":"ارے! سموسہ کہاں گیا؟"},
    {"bg":"kitchen", "speaker":"Dadi", "line":"دادی نے مٹھو کو دیکھا۔ مٹھو نے فوراً کہا، میں تو بس نگرانی کر رہا تھا!", "caption":"میں تو نگرانی کر رہا تھا!"},
    {"bg":"courtyard", "speaker":"Sana", "line":"ثنا نے پورا صحن دیکھا، مگر سموسہ کہیں نہ ملا۔ مٹھو اس کے پیچھے پیچھے چلتا رہا۔", "caption":"سموسے کی تلاش شروع!"},
    {"bg":"courtyard", "speaker":"Mithu", "line":"اچانک مٹھو کے پروں کے نیچے سے کرکرا سا ٹکڑا گرا۔ ثنا نے آنکھیں بڑی کر لیں!", "caption":"یہ کیا گرا؟"},
    {"bg":"living", "speaker":"Dadi", "line":"دادی ہنس پڑیں۔ سموسہ مٹھو نے نہیں کھایا تھا، وہ تو صوفے کے پیچھے لڑھک گیا تھا!", "caption":"راز کھل گیا!"},
    {"bg":"living", "speaker":"Sana", "line":"ثنا نے سموسہ تین حصوں میں بانٹا۔ مٹھو بولا، میرے حصے میں مرچ کم رکھنا!", "caption":"سب نے مل کر کھایا!"},
]

def get_font(size, bold=False):
    names = [
        "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Bold.ttf" if bold else "/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for name in names:
        if os.path.exists(name):
            return ImageFont.truetype(name, size)
    return ImageFont.load_default()

def rtl(text):
    if any("\u0600" <= ch <= "\u06ff" for ch in text):
        return get_display(arabic_reshaper.reshape(text))
    return text

def text_center(draw, xy, text, fnt, fill=INK):
    draw.text(xy, rtl(text), font=fnt, fill=fill, anchor="mm")

def line(draw, pts, fill=INK, width=4):
    draw.line(pts, fill=fill, width=width, joint="curve")

def rounded(draw, box, fill, outline=INK, radius=18, width=3):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)

def draw_window(draw, x, y, w, h):
    rounded(draw, (x,y,x+w,y+h), (173,215,235), (105,72,65), 8, 8)
    draw.rectangle((x+8,y+8,x+w-8,y+h-8), fill=(179,224,242))
    draw.ellipse((x+w-78,y+22,x+w-30,y+70), fill=(255,220,105))
    draw.rectangle((x+w//2-5,y+8,x+w//2+5,y+h-8), fill=(245,235,214))
    draw.rectangle((x+8,y+h//2-5,x+w-8,y+h//2+5), fill=(245,235,214))

def background(kind, t):
    im = Image.new("RGB", (W,H), (241,218,196))
    d = ImageDraw.Draw(im)
    if kind in ("living","kitchen"):
        d.rectangle((0,0,W,500), fill=(232,207,190) if kind=="living" else (221,232,218))
        d.rectangle((0,500,W,H), fill=(155,103,76) if kind=="living" else (190,160,119))
        # patterned wall trim
        d.rectangle((0,470,W,490), fill=(177,119,89))
        draw_window(d, 70,75,250,260)
        if kind=="living":
            # framed wall art and sofa
            rounded(d,(900,75,1125,270),(242,222,186),(118,76,59),10,7)
            d.ellipse((955,115,1070,230),fill=(117,158,104),outline=INK,width=3)
            rounded(d,(720,360,1190,575),(137,74,101),(67,44,55),35,6)
            rounded(d,(750,385,1160,500),(176,104,130),(67,44,55),25,4)
            d.rectangle((760,555,790,620),fill=(92,58,45)); d.rectangle((1120,555,1150,620),fill=(92,58,45))
            # carpet
            d.ellipse((240,540,940,710),fill=(222,177,139),outline=(135,83,63),width=5)
            for x in range(300,900,70):
                d.arc((x,575,x+70,670),0,180,fill=(173,105,87),width=3)
        else:
            # kitchen cupboards and counter
            for x in (420,650,880):
                rounded(d,(x,80,x+205,260),(197,153,111),(104,68,48),8,5)
                d.rectangle((x+95,90,x+103,250),fill=(128,83,57))
                d.ellipse((x+85,160,x+97,172),fill=GOLD)
            rounded(d,(340,360,1210,480),(129,91,71),(75,51,43),10,5)
            d.rectangle((360,480,390,625),fill=(100,65,48))
            d.rectangle((1160,480,1190,625),fill=(100,65,48))
            # plate on counter
            d.ellipse((790,385,990,435),fill=(247,243,224),outline=(91,80,74),width=4)
    else:
        d.rectangle((0,0,W,490),fill=(148,205,231))
        d.rectangle((0,490,W,H),fill=(113,167,91))
        # garden wall
        d.rectangle((0,360,W,510),fill=(220,190,151))
        for x in range(20,W,95):
            d.rectangle((x,380,x+4,490),fill=(188,153,119))
        # trees
        for x,y in [(120,310),(1110,300)]:
            d.rectangle((x-18,y,x+18,560),fill=(113,76,48))
            d.ellipse((x-110,y-145,x+110,y+75),fill=(66,145,76),outline=(55,112,62),width=5)
            d.ellipse((x-70,y-180,x+70,y+10),fill=(78,159,82))
        # flower pots
        for x in (360,900):
            d.polygon([(x-38,530),(x+38,530),(x+27,600),(x-27,600)],fill=(183,89,62),outline=INK)
            for dx in (-25,0,25):
                line(d,[(x,535),(x+dx,470)],(47,119,60),5)
                d.ellipse((x+dx-12,455,x+dx+12,480),fill=(230,102,117))
        d.ellipse((300,565,970,730),fill=(190,151,104),outline=(119,87,61),width=4)
    return im

def draw_sana(d, x, y, t, mouth=False, pose=0):
    # Original recurring girl: purple traditional outfit, pink scarf, stable face/hair.
    bob = math.sin(t*2.2)*4
    # legs and shoes
    line(d,[(x-22,y+220+bob),(x-30,y+300+bob)],(73,48,45),13)
    line(d,[(x+22,y+220+bob),(x+30,y+300+bob)],(73,48,45),13)
    d.ellipse((x-58,y+292+bob,x-8,y+312+bob),fill=(75,45,42))
    d.ellipse((x+8,y+292+bob,x+58,y+312+bob),fill=(75,45,42))
    # dress
    d.polygon([(x-45,y+75+bob),(x+45,y+75+bob),(x+85,y+245+bob),(x-85,y+245+bob)],fill=PURPLE,outline=INK)
    for yy in range(120,230,35):
        line(d,[(x-65,y+yy+bob),(x+65,y+yy+bob)],(226,157,63),3)
    # arms
    line(d,[(x-40,y+100+bob),(x-90,y+175+bob),(x-75,y+195+bob)],SANA_SKIN,18)
    line(d,[(x+40,y+100+bob),(x+90,y+165+bob),(x+75,y+185+bob)],SANA_SKIN,18)
    # head and hair
    d.ellipse((x-55,y-15+bob,x+55,y+100+bob),fill=SANA_SKIN,outline=INK,width=4)
    d.pieslice((x-59,y-25+bob,x+59,y+75+bob),180,360,fill=(55,35,31),outline=INK)
    # scarf flowing over shoulder
    line(d,[(x+42,y+25+bob),(x+70,y+95+bob),(x+90,y+175+bob)],(224,76,116),17)
    # eyes, brows, nose
    d.ellipse((x-28,y+35+bob,x-15,y+51+bob),fill=INK)
    d.ellipse((x+15,y+35+bob,x+28,y+51+bob),fill=INK)
    line(d,[(x-31,y+26+bob),(x-14,y+23+bob)],INK,3)
    line(d,[(x+14,y+23+bob),(x+31,y+26+bob)],INK,3)
    d.ellipse((x-3,y+53+bob,x+3,y+59+bob),fill=(184,104,82))
    if mouth:
        d.ellipse((x-10,y+66+bob,x+10,y+83+bob),fill=(117,35,55))
    else:
        d.arc((x-13,y+63+bob,x+13,y+84+bob),5,175,fill=(112,42,52),width=3)

def draw_dadi(d, x, y, t, mouth=False):
    bob=math.sin(t*1.5)*2
    # sari body
    d.polygon([(x-65,y+65+bob),(x+65,y+65+bob),(x+105,y+255+bob),(x-105,y+255+bob)],fill=(49,133,93),outline=INK)
    line(d,[(x-48,y+100+bob),(x-95,y+170+bob)],DADI_SKIN,18)
    line(d,[(x+48,y+100+bob),(x+95,y+165+bob)],DADI_SKIN,18)
    # head, grey hair and sari pallu
    d.ellipse((x-55,y-15+bob,x+55,y+100+bob),fill=DADI_SKIN,outline=INK,width=4)
    d.pieslice((x-60,y-28+bob,x+60,y+70+bob),180,360,fill=(220,218,204),outline=INK)
    line(d,[(x+45,y+8+bob),(x+85,y+90+bob),(x+100,y+185+bob)],(239,169,68),18)
    d.ellipse((x-28,y+35+bob,x-15,y+50+bob),fill=INK)
    d.ellipse((x+15,y+35+bob,x+28,y+50+bob),fill=INK)
    d.ellipse((x-4,y+54+bob,x+4,y+62+bob),fill=(150,75,60))
    if mouth: d.ellipse((x-10,y+68+bob,x+10,y+84+bob),fill=(104,35,48))
    else: d.arc((x-13,y+66+bob,x+13,y+84+bob),5,175,fill=INK,width=3)
    # glasses
    d.ellipse((x-38,y+28+bob,x-5,y+59+bob),outline=(65,45,40),width=3)
    d.ellipse((x+5,y+28+bob,x+38,y+59+bob),outline=(65,45,40),width=3)
    line(d,[(x-5,y+42+bob),(x+5,y+42+bob)],INK,2)

def draw_parrot(d,x,y,t,flap=False):
    lift=math.sin(t*5)*7
    d.ellipse((x-45,y-45+lift,x+45,y+45+lift),fill=(65,171,82),outline=INK,width=4)
    d.ellipse((x-15,y-70+lift,x+35,y-15+lift),fill=(65,171,82),outline=INK,width=4)
    d.ellipse((x+12,y-52+lift,x+25,y-39+lift),fill=(255,255,255))
    d.ellipse((x+17,y-48+lift,x+23,y-42+lift),fill=INK)
    if flap:
        d.polygon([(x+32,y-39+lift),(x+68,y-29+lift),(x+35,y-12+lift)],fill=(238,163,48),outline=INK)
    else:
        d.polygon([(x+32,y-37+lift),(x+62,y-28+lift),(x+35,y-17+lift)],fill=(238,163,48),outline=INK)
    if flap:
        d.polygon([(x-22,y+5+lift),(x-85,y-30+lift),(x-65,y+35+lift)],fill=(40,130,66),outline=INK)
    else:
        d.ellipse((x-28,y-4+lift,x+28,y+34+lift),fill=(44,143,71),outline=INK,width=2)
    d.polygon([(x-15,y+38+lift),(x-28,y+85+lift),(x-3,y+55+lift)],fill=(41,104,62))
    d.polygon([(x+5,y+38+lift),(x+20,y+83+lift),(x+25,y+52+lift)],fill=(41,104,62))

def frame(scene, idx, total, active):
    t=idx/FPS
    im=background(scene["bg"],t)
    d=ImageDraw.Draw(im)
    # recurring character positions are deliberately stable across shots
    if scene["bg"]=="living":
        draw_sana(d,390,330,t,active=="Sana" and (idx//3)%2==0)
        draw_dadi(d,800,330,t,active=="Dadi" and (idx//3)%2==0)
        draw_parrot(d,1030,340,t,active=="Mithu" and (idx//3)%2==0)
    elif scene["bg"]=="kitchen":
        draw_sana(d,410,315,t,active=="Sana" and (idx//3)%2==0)
        draw_dadi(d,820,315,t,active=="Dadi" and (idx//3)%2==0)
        draw_parrot(d,1050,300,t,active=="Mithu" and (idx//3)%2==0)
    else:
        draw_sana(d,440,320,t,active=="Sana" and (idx//3)%2==0)
        draw_parrot(d,790,350,t,active=="Mithu" and (idx//3)%2==0)
    # Speech/caption panel styled like a TV cartoon subtitle.
    rounded(d,(70,24,1210,112),(255,250,236),(109,70,58),22,4)
    text_center(d,(640,68),scene["caption"],get_font(36,True),(75,43,49))
    # Small episode title
    rounded(d,(20,625,300,690),(255,246,222),(118,76,56),15,3)
    text_center(d,(160,657),"آخری سموسہ؟",get_font(26,True),(83,49,47))
    # Simple expressive action details per scene
    if scene["bg"]=="kitchen":
        d.ellipse((865,390,955,414),fill=(246,242,226),outline=INK,width=3)
        if idx%48<24:
            d.polygon([(890,386),(930,375),(948,394),(910,405)],fill=(190,133,64),outline=INK)
    return im

def which(name):
    return shutil.which(name)

def main():
    if not which("ffmpeg") or not which("ffprobe"):
        raise SystemExit("FFmpeg and ffprobe are required.")
    audio_parts=[]
    frame_counts=[]
    print("Generating Urdu dialogue audio...")
    for i, scene in enumerate(SCENES):
        mp3=WORK/f"dialogue_{i:02d}.mp3"
        gTTS(text=scene["line"],lang="ur",slow=False).save(str(mp3))
        clip=AudioSegment.from_file(mp3)
        # Every scene is quantized to exact whole frames; silence fills the remaining frames.
        frames=max(1,math.ceil((len(clip)+550)*FPS/1000))
        exact_ms=round(frames*1000/FPS)
        audio_parts.append(clip+AudioSegment.silent(duration=max(0,exact_ms-len(clip))))
        frame_counts.append(frames)
        print(f"  dialogue {i+1}/{len(SCENES)}: {len(clip)/1000:.2f}s")
    narration=sum(audio_parts,AudioSegment.empty())
    wav=WORK/"urdu_dialogue.wav"
    narration.export(wav,format="wav")

    silent=WORK/"silent_cartoon.mp4"
    cmd=["ffmpeg","-y","-hide_banner","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24",
         "-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","veryfast",
         "-crf","19","-pix_fmt","yuv420p",str(silent)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i,(scene,nframes) in enumerate(zip(SCENES,frame_counts)):
            for f in range(nframes):
                proc.stdin.write(frame(scene,f,nframes,scene["speaker"]).tobytes())
            print(f"Rendered 2D scene {i+1}/{len(SCENES)}")
        proc.stdin.close()
        code=proc.wait()
        if code: raise RuntimeError(f"FFmpeg video render failed: {code}")
    except Exception:
        if proc.stdin and not proc.stdin.closed: proc.stdin.close()
        proc.wait()
        raise

    final=OUT/"boss_cartoon_story.mp4"
    subprocess.run(["ffmpeg","-y","-hide_banner","-loglevel","error","-i",str(silent),"-i",str(wav),
                    "-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","160k",
                    "-movflags","+faststart",str(final)],check=True)
    probe=subprocess.run(["ffprobe","-v","error","-show_entries","stream=codec_type,duration",
                          "-of","json",str(final)],capture_output=True,text=True,check=True)
    import json
    streams=json.loads(probe.stdout)["streams"]
    kinds={s["codec_type"] for s in streams}
    if not {"video","audio"}.issubset(kinds):
        raise RuntimeError("Final MP4 is missing an audio or video stream.")
    vd=next(float(s["duration"]) for s in streams if s["codec_type"]=="video")
    ad=next(float(s["duration"]) for s in streams if s["codec_type"]=="audio")
    if abs(vd-ad)>0.06:
        raise RuntimeError(f"Audio/video durations differ: video={vd:.3f}s audio={ad:.3f}s")
    print(f"\nSUCCESS: {final}")
    print(f"Duration: {vd:.2f}s | Video: {W}x{H} at {FPS}fps | Audio/video sync check passed.")

if __name__=="__main__":
    main()
