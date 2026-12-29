"""Fail-closed technical QC for a rendered episode.

This is a technical media gate, not an artistic/editorial review.
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path


def run(command):
    return subprocess.run(command, check=True, capture_output=True, text=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("video")
    parser.add_argument("--min-seconds", type=int, default=480)
    parser.add_argument("--max-seconds", type=int, default=900)
    args = parser.parse_args()

    path = Path(args.video)
    if not path.is_file() or path.stat().st_size < 1_000_000:
        raise RuntimeError("Video is missing or suspiciously small.")

    probe = run([
        "ffprobe", "-v", "error", "-show_streams", "-show_format",
        "-of", "json", str(path)
    ])
    data = json.loads(probe.stdout)
    streams = data.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if video is None or audio is None:
        raise RuntimeError("QC FAIL: both video and audio streams are required.")

    duration = float(data.get("format", {}).get("duration", 0))
    if not args.min_seconds <= duration <= args.max_seconds:
        raise RuntimeError(
            f"QC FAIL: duration {duration:.1f}s is outside "
            f"{args.min_seconds}–{args.max_seconds}s."
        )
    width, height = int(video.get("width", 0)), int(video.get("height", 0))
    if width < 1280 or height < 720:
        raise RuntimeError(f"QC FAIL: resolution is {width}x{height}; minimum is 1280x720.")

    # Detect extended black sections and frozen frames. Any reported section blocks upload.
    filters = "blackdetect=d=2:pix_th=0.10,freezedetect=n=-50dB:d=4"
    scan = subprocess.run([
        "ffmpeg", "-hide_banner", "-i", str(path), "-vf", filters,
        "-an", "-f", "null", "-"
    ], capture_output=True, text=True)
    if scan.returncode != 0:
        raise RuntimeError("QC FAIL: FFmpeg could not decode the full video.")
    diagnostics = scan.stderr.lower()
    if "black_start:" in diagnostics:
        raise RuntimeError("QC FAIL: extended black frames detected.")
    if "freeze_start:" in diagnostics:
        raise RuntimeError("QC FAIL: frozen video section detected.")

    print(
        f"QC PASS (technical): {duration:.1f}s, {width}x{height}, "
        f"{video.get('codec_name')} video + {audio.get('codec_name')} audio"
    )
    print("NOTE: artistic quality, story coherence, character consistency and policy suitability "
          "still require a separate review gate before public upload.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(1)
