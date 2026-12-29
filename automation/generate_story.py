"""Generate a structured BrambleBop episode draft with the Gemini API.

This creates a screenplay JSON only. It does not generate artwork or a finished video.
Set GEMINI_API_KEY in the environment; never commit the key.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
API_ROOT = "https://generativelanguage.googleapis.com/v1beta/models"


def request_story(channel: str, theme: str) -> dict:
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY is missing. Add it as a GitHub Actions secret.")

    if channel != "cartoon":
        raise RuntimeError("This first story generator is intentionally scoped to BrambleBop only.")

    prompt = f"""
Create an original, colourful, funny, emotionally engaging Hindi cartoon story for BrambleBop, for children aged 4–9. The recurring hero trio must be Golu (a cheerful golden bear cub wearing a teal hoodie and blue shorts), Chiku (a clever orange fox wearing purple overalls), and Mili (a kind mint-green bunny wearing a yellow star T-shirt and blue shorts). Keep their personalities and visual identities consistent. Build a simple, easy-to-follow adventure with clear cause-and-effect, gentle humour, teamwork, and a warm ending.
Theme seed: {theme or "invent a fresh, colourful playground adventure with a surprising but child-friendly problem"}.
Target spoken runtime: 10 to 12 minutes, approximately 1,500 to 1,700 spoken words. Do not stop early; give every scene substantial dialogue and complete the full episode.
Write the entire story, all dialogue, narration, and scene descriptions in natural, lively Hindi using Devanagari script. Keep character names simple and consistent. Make it genuinely entertaining, with a strong opening hook,
clear character motivations, escalating complications, visual comedy, emotional payoff, and
a satisfying ending. Do not imitate existing films, shows, books, creators, or copyrighted
characters. Avoid generic moral-of-the-story narration.

Return ONLY valid JSON with this exact structure:
{{
  "title": "short clickable title",
  "logline": "one sentence",
  "audience": "Hindi-speaking children and family audience",
  "estimated_spoken_words": 1400,
  "characters": [
    {{"name":"Golu", "visual_description":"सुनहरा भालू, फ़िरोज़ी हुडी, नीली निकर, नारंगी बैग"}},\n    {{"name":"Chiku", "visual_description":"नारंगी लोमड़ी, बैंगनी ओवरऑल, गुलाबी कमीज़"}},\n    {{"name":"Mili", "visual_description":"हल्की हरी खरगोश, पीली स्टार वाली टी-शर्ट, नीली निकर"}}
  ],
  "scenes": [
    {{
      "scene_number": 1,
      "location": "...",
      "time_of_day": "...",
      "visual_description": "specific visual action that can be illustrated",
      "dialogue": [
        {{"speaker":"Narrator or character name", "text":"spoken line"}}
      ],
      "sound_cues": ["..."],
      "duration_seconds": 45
    }}
  ],
  "ending_message": "brief takeaway shown through the story, not preached"
}}
Create 12 to 18 scenes. Dialogue must carry the story. Every scene must contain meaningful
visual action and dialogue. Ensure all spoken dialogue is in Hindi Devanagari and totals 1,300 to 1,500 Hindi words. Do not summarize scenes or compress dialogue. Finish all 12 to 18 scenes before returning JSON.
"""

    url = f"{API_ROOT}/{MODEL}:generateContent?key={key}"
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.85, "responseMimeType": "application/json", "maxOutputTokens": 8192}
    }
    req = urllib.request.Request(
        url, data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"}, method="POST"
    )
    # Retry both transient API errors and malformed/partial JSON responses.
    story = None
    last_error = None
    for retry in range(5):
        try:
            with urllib.request.urlopen(req, timeout=180) as response:
                payload = json.loads(response.read().decode("utf-8"))
            raw = payload["candidates"][0]["content"]["parts"][0]["text"]
            story = json.loads(raw)
            break
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:1200]
            last_error = f"HTTP {exc.code}: {detail}"
            if exc.code not in (429, 500, 502, 503, 504) or retry == 4:
                raise RuntimeError(f"Gemini API returned {last_error}") from exc
        except urllib.error.URLError as exc:
            last_error = str(exc)
            if retry == 4:
                raise RuntimeError(f"Could not reach Gemini API after retries: {exc}") from exc
        except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
            last_error = f"Gemini returned malformed or incomplete JSON: {exc}"
            if retry == 4:
                raise RuntimeError("Gemini did not return the required JSON story structure after 5 attempts.") from exc
        delay = min(60, 8 * (2 ** retry))
        print(f"Gemini response failed ({last_error}); retrying in {delay}s ({retry + 1}/5)...", flush=True)
        time.sleep(delay)

    if story is None:
        raise RuntimeError(f"Gemini story generation failed after retries: {last_error}")

    # A first draft can be slightly short even with a generous token budget.
    # Expand it in-place rather than failing and making the user rerun the workflow.
    for attempt in range(2):
        words = spoken_word_count(story)
        if words >= 1100:
            break
        expand_prompt = f"""
The following BrambleBop episode draft is structurally complete but has only {words} spoken words.
Expand the existing episode to 1,300-1,500 Hindi spoken words. Preserve its title, premise, characters,
scene order, and ending. Add natural, entertaining dialogue to the existing scenes; deepen reactions,
comic timing, and character interaction. Do not add filler, repeat lines, or change the story's meaning.
Return the COMPLETE revised story as valid JSON using exactly the same schema and all existing fields. Keep the three recurring characters Golu, Chiku, and Mili and their established designs unchanged.
Do not include markdown fences or commentary.

CURRENT STORY JSON:
{json.dumps(story, ensure_ascii=False)}
"""
        expand_body = {
            "contents": [{"parts": [{"text": expand_prompt}]}],
            "generationConfig": {"temperature": 0.75, "responseMimeType": "application/json", "maxOutputTokens": 8192}
        }
        expand_req = urllib.request.Request(
            url, data=json.dumps(expand_body).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST"
        )
        expanded_story = None
        last_error = None
        for retry in range(4):
            try:
                with urllib.request.urlopen(expand_req, timeout=180) as response:
                    expanded_payload = json.loads(response.read().decode("utf-8"))
                expanded_raw = expanded_payload["candidates"][0]["content"]["parts"][0]["text"]
                expanded_story = json.loads(expanded_raw)
                break
            except urllib.error.HTTPError as exc:
                detail = exc.read().decode("utf-8", errors="replace")[:500]
                last_error = RuntimeError(f"HTTP {exc.code}: {detail}")
                if exc.code not in (429, 500, 502, 503, 504) or retry == 3:
                    raise RuntimeError(f"Gemini expansion request failed: {last_error}") from exc
            except urllib.error.URLError as exc:
                last_error = exc
                if retry == 3:
                    raise RuntimeError(f"Gemini expansion request failed after retries: {exc}") from exc
            except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
                raise RuntimeError("Gemini could not return a complete expanded JSON story.") from exc
            delay = 5 * (2 ** retry)
            print(f"Gemini expansion temporarily unavailable; retrying in {delay}s ({retry + 1}/4)...", flush=True)
            time.sleep(delay)
        if expanded_story is None:
            raise RuntimeError(f"Gemini expansion failed after retries: {last_error}")
        story = expanded_story

    validate_story(story)
    return story


def spoken_word_count(story: dict) -> int:
    dialogue = []
    for scene in story.get("scenes", []):
        for line in scene.get("dialogue", []) if isinstance(scene, dict) else []:
            if isinstance(line, dict) and isinstance(line.get("text"), str):
                dialogue.append(line["text"])
    return len(re.findall(r"\b[\w’'-]+\b", " ".join(dialogue)))


def validate_story(story: dict) -> None:
    required = ("title", "logline", "characters", "scenes")
    missing = [key for key in required if not story.get(key)]
    if missing:
        raise ValueError(f"Story is missing required fields: {', '.join(missing)}")
    if not isinstance(story["scenes"], list) or not 12 <= len(story["scenes"]) <= 18:
        raise ValueError("Story must contain between 12 and 18 scenes.")

    spoken = []
    for index, scene in enumerate(story["scenes"], 1):
        if not scene.get("location") or not scene.get("visual_description"):
            raise ValueError(f"Scene {index} needs a location and visual_description.")
        if not isinstance(scene.get("dialogue"), list) or not scene["dialogue"]:
            raise ValueError(f"Scene {index} needs dialogue.")
        for line in scene["dialogue"]:
            if not line.get("speaker") or not line.get("text"):
                raise ValueError(f"Scene {index} contains an incomplete dialogue line.")
            spoken.append(line["text"])

    words = len(re.findall(r"\b[\w’'-]+\b", " ".join(spoken)))
    if words < 1100:
        raise ValueError(f"Story is too short: {words} spoken words; need at least 1,100.")
    story["estimated_spoken_words"] = words


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--channel", choices=["cartoon"], default="cartoon")
    parser.add_argument("--theme", default="")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    story = request_story(args.channel, args.theme)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(story, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Validated story draft: {output} ({story['estimated_spoken_words']} spoken words)")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"STORY GENERATION FAILED: {exc}", file=sys.stderr)
        raise SystemExit(1)
