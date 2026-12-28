import argparse
import asyncio
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

STORIES = {
    "cartoon": {
        "title": "The Little Cloud's Big Promise",
        "lines": [
            "A tiny cloud drifted over a town that had not seen rain in weeks.",
            "The other clouds hurried past, but this little cloud wanted to help.",
            "It gathered every cool breeze it could find and tried once more.",
            "A soft sprinkle touched the thirsty garden. The flowers lifted their heads.",
            "The little cloud learned that even a small beginning can make a difference."
        ],
    },
    "mystery": {
        "title": "The Case of the Silent Clock",
        "lines": [
            "At midnight, the old station clock stopped, although its gears were still turning.",
            "Detective Mira noticed a thin line of dust missing beneath the clock.",
            "A folded timetable contained a clue: one train had been erased from the records.",
            "She followed the clue to a locked office and found the missing clock hand.",
            "The mystery was solved, but a second note warned that this was only the beginning."
        ],
    },
}

def load_font(size):
    for candidate in [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()

def make_card(path, title, text, index, total):
    w, h = 1280, 720
    img = Image.new("RGB", (w, h), (22, 29, 48))
    d = ImageDraw.Draw(img)
    d.ellipse((930, -120, 1400, 350), fill=(48, 69, 105))
    d.ellipse((-180, 500, 300, 980), fill=(38, 55, 83))
    d.rounded_rectangle((90, 90, 1190, 630), radius=36, fill=(30, 41, 65), outline=(111, 151, 190), width=3)
    d.text((145, 140), title, font=load_font(42), fill=(245, 226, 170))
    # Simple line wrapping
    words, lines, current = text.split(), [], ""
    font = load_font(38)
    for word in words:
        trial = (current + " " + word).strip()
        if d.textbbox((0, 0), trial, font=font)[2] > 970 and current:
            lines.append(current)
            current = word
        else:
            current = trial
    if current:
        lines.append(current)
    y = 270
    for line in lines:
        d.text((150, y), line, font=font, fill=(245, 247, 250))
        y += 58
    d.text((1060, 575), f"{index}/{total}", font=load_font(22), fill=(180, 197, 218))
    img.save(path)

async def make_voice(text, path):
    import edge_tts
    communicate = edge_tts.Communicate(text, "en-US-AriaNeural")
    await communicate.save(str(path))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--channel", choices=STORIES.keys(), required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    story = STORIES[args.channel]
    output = Path(args.output).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        audio = td / "voice.mp3"
        asyncio.run(make_voice(" ".join(story["lines"]), audio))
        frames = []
        for i, line in enumerate(story["lines"], 1):
            frame = td / f"card_{i:02d}.png"
            make_card(frame, story["title"], line, i, len(story["lines"]))
            frames.append(frame)

        # Create a basic narrated slideshow. Each card is held for a fixed duration.
        concat = td / "frames.txt"
        with concat.open("w", encoding="utf-8") as f:
            for frame in frames:
                f.write(f"file '{frame.as_posix()}'\n")
                f.write("duration 5\n")
            f.write(f"file '{frames[-1].as_posix()}'\n")

        cmd = [
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
            "-i", str(audio), "-vf", "scale=1280:720,format=yuv420p",
            "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage",
            "-c:a", "aac", "-b:a", "128k", "-shortest", str(output)
        ]
        subprocess.run(cmd, check=True)
    print(f"Created: {output}")

if __name__ == "__main__":
    main()
