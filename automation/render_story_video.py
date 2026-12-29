"""Render a generated BrambleBop story as a narrated motion-comic episode.

This is a first production renderer: illustrated scene cards, gentle camera motion,
scene-specific TTS, and subtitles. It is not full character animation.
"""
import argparse
import asyncio
import json
import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import edge_tts

W, H = 1280, 720
PALETTES = [
    ((20, 34, 57), (61, 91, 120), (255, 196, 120)),
    ((42, 34, 65), (104, 76, 121), (255, 211, 145)),
    ((25, 53, 55), (66, 112, 96), (255, 220, 143)),
    ((57, 39, 45), (130, 79, 75), (255, 205, 132)),
]

def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def wrap(draw, text, fnt, max_width):
    lines, line = [], ""
    for word in re.sub(r"\s+", " ", text).split():
        test = f"{line} {word}".strip()
        if draw.textbbox((0, 0), test, font=fnt)[2] <= max_width or not line:
            line = test
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines

def scene_art(path, title, scene, index, total):
    top, bottom, accent = PALETTES[(index - 1) % len(PALETTES)]
    img = Image.new("RGB", (W, H))
    px = img.load()
    for y in range(H):
        t = y / H
        c = tuple(int(top[k] * (1-t) + bottom[k] * t) for k in range(3))
        for x in range(W):
            px[x, y] = c
    d = ImageDraw.Draw(img, "RGBA")
    # Soft atmospheric shapes and a distinctive foreground silhouette.
    d.ellipse((850, 70, 1110, 330), fill=(*accent, 65))
    d.ellipse((900, 110, 1060, 270), fill=(*accent, 95))
    d.polygon([(0, 520), (210, 390), (390, 540), (610, 360), (850, 540), (1050, 400), (1280, 520), (1280,720),(0,720)], fill=(12, 20, 35, 145))
    d.rectangle((0, 570, W, H), fill=(10, 18, 31, 155))
    for x, y, r in [(150,150,7),(340,230,4),(690,130,5),(1160,330,6),(1020,80,4)]:
        d.ellipse((x-r,y-r,x+r,y+r), fill=(255,255,255,145))
    # Location is prominent to help viewers track scene changes.
    location = str(scene.get("location", "A new place")).upper()
    d.rounded_rectangle((58, 48, 610, 105), radius=18, fill=(8, 14, 26, 145), outline=(*accent, 190), width=2)
    d.text((82, 62), location[:54], font=font(24, True), fill=(255,255,255,245))
    # Story title and scene marker.
    d.text((62, 135), title[:58], font=font(35, True), fill=(*accent, 255), stroke_width=1, stroke_fill=(0,0,0,90))
    d.text((1120, 65), f"{index:02d} / {total:02d}", font=font(22, True), fill=(255,255,255,220))
    desc = str(scene.get("visual_description", ""))
    panel = (58, 430, 1222, 660)
    d.rounded_rectangle(panel, radius=28, fill=(5, 12, 24, 205), outline=(255,255,255,55), width=2)
    lines = wrap(d, desc, font(25), 1080)[:4]
    y = 458
    for line in lines:
        d.text((88, y), line, font=font(25), fill=(247,248,250,255))
        y += 39
    dialogue = scene.get("dialogue", [])
    preview = "  •  ".join(f"{x.get('speaker','')}: {x.get('text','')}" for x in dialogue[:2])
    if preview:
        small = wrap(d, preview, font(17), 1080)[:2]
        y = 365
        for line in small:
            d.text((70, y), line, font=font(17), fill=(255,255,255,225))
            y += 24
    img = img.filter(ImageFilter.GaussianBlur(0.25))
    img.save(path, quality=92)

async def tts(text, path):
    await edge_tts.Communicate(text, "en-US-AriaNeural", rate="+2%").save(str(path))

def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--story", required=True)
    ap.add_argument("--output", required=True)
    args = ap.parse_args()
    story = json.loads(Path(args.story).read_text(encoding="utf-8"))
    scenes = story.get("scenes", [])
    if not scenes:
        raise SystemExit("Story contains no scenes.")
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temp:
        td = Path(temp)
        clips = []
        for i, scene in enumerate(scenes, 1):
            lines = scene.get("dialogue", [])
            spoken = " ".join(str(line.get("text", "")) for line in lines).strip()
            if not spoken:
                raise SystemExit(f"Scene {i} has no spoken dialogue.")
            image = td / f"scene_{i:02d}.png"
            audio = td / f"scene_{i:02d}.mp3"
            clip = td / f"scene_{i:02d}.mp4"
            scene_art(image, story.get("title", "BrambleBop"), scene, i, len(scenes))
            asyncio.run(tts(spoken, audio))
            # Slow zoom gives each illustrated scene gentle movement.
            vf = "scale=1408:792,zoompan=z='min(zoom+0.00035,1.055)':d=1:s=1280x720:fps=24,format=yuv420p"
            run(["ffmpeg", "-y", "-loop", "1", "-i", str(image), "-i", str(audio),
                 "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage",
                 "-c:a", "aac", "-b:a", "128k", "-shortest", "-movflags", "+faststart", str(clip)])
            clips.append(clip)
            print(f"Rendered scene {i}/{len(scenes)}", flush=True)
        concat = td / "concat.txt"
        concat.write_text("".join(f"file '{p.as_posix()}'\n" for p in clips), encoding="utf-8")
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
             "-c", "copy", "-movflags", "+faststart", str(out)])
    print(f"VIDEO_CREATED={out}")
    print(f"SCENES_RENDERED={len(scenes)}")

if __name__ == "__main__":
    main()
