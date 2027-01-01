"""Generate four original BrambleBop Hindi stories sharing one fresh daily cast."""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from datetime import date

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
API_ROOT = "https://generativelanguage.googleapis.com/v1beta/models"

def words(text):
    return len(re.findall(r"[\w’'-]+", text, flags=re.UNICODE))

def validate(package, history):
    if not isinstance(package, dict):
        raise ValueError("Package must be a JSON object")
    cast = package.get("characters")
    stories = package.get("videos")
    if not isinstance(cast, list) or not 3 <= len(cast) <= 5:
        raise ValueError("Daily cast must contain 3–5 characters")
    names = [c.get("name", "").strip() for c in cast if isinstance(c, dict)]
    if len(names) != len(cast) or any(not n for n in names) or len(set(names)) != len(names):
        raise ValueError("Character names must be present and unique")
    old = {str(n).casefold() for n in history.get("previous_character_names", [])}
    reused = old.intersection(n.casefold() for n in names)
    if reused:
        raise ValueError("Today's cast reuses previous-day names: " + ", ".join(sorted(reused)))
    if not isinstance(stories, list) or len(stories) != 4:
        raise ValueError("Exactly four video scripts are required")
    expected = ["full", "short", "full", "short"]
    titles = []
    cast_names = set(names)
    for i, (story, kind) in enumerate(zip(stories, expected), 1):
        if story.get("format") != kind:
            raise ValueError(f"Video {i} must be format={kind}")
        title = str(story.get("title", "")).strip()
        if not title or title.casefold() in [x.casefold() for x in titles]:
            raise ValueError("All four video titles must be non-empty and unique")
        titles.append(title)
        scenes = story.get("scenes")
        low, high = (5, 5) if kind == "full" else (3, 3)
        if not isinstance(scenes, list) or not low <= len(scenes) <= high:
            raise ValueError(f"{title}: expected {low}–{high} scenes")
        spoken = []
        for scene in scenes:
            if not scene.get("location") or not scene.get("visual_description"):
                raise ValueError(f"{title}: scene needs location and visual action")
            lines = scene.get("dialogue")
            if not isinstance(lines, list) or not lines:
                raise ValueError(f"{title}: every scene needs dialogue")
            for line in lines:
                speaker, text = line.get("speaker"), line.get("text")
                if not speaker or not text:
                    raise ValueError(f"{title}: incomplete dialogue line")
                if speaker != "Narrator" and speaker not in cast_names:
                    raise ValueError(f"{title}: unknown speaker {speaker}")
                spoken.append(text)
        total = words(" ".join(spoken))
        minimum, maximum = (330, 440) if kind == "full" else (105, 145)
        if not minimum <= total <= maximum:
            raise ValueError(f"{title}: {total} spoken words; expected {minimum}–{maximum}")
        song = story.get("song")
        if not isinstance(song, dict) or not song.get("title") or not song.get("lyrics"):
            raise ValueError(f"{title}: an original song with title and lyrics is required")
        lyric_words = words(song["lyrics"])
        song_min, song_max = (60, 90) if kind == "full" else (25, 45)
        if not song_min <= lyric_words <= song_max:
            raise ValueError(f"{title}: song has {lyric_words} words; expected {song_min}–{song_max}")
        if not re.search(r"[\u0900-\u097F]", " ".join(spoken) + " " + song["lyrics"]):
            raise ValueError(f"{title}: dialogue and song must be in Hindi Devanagari")
        story["estimated_spoken_words"] = total
        story["estimated_song_words"] = lyric_words
        story["estimated_duration_minutes"] = "3–4" if kind == "full" else "1–1.2"
    package["date"] = package.get("date") or date.today().isoformat()
    package["characters"] = cast
    return package

def generate(theme, history, repair_feedback=""):
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY secret is missing")
    avoid = ", ".join(history.get("previous_character_names", [])) or "none recorded"
    prompt = f"""
Create a COMPLETE daily production package for BrambleBop, a Hindi children's cartoon channel for ages 4–9.
Date: {date.today().isoformat()}. Optional theme seed: {theme or "invent four distinct adventures"}.\n{("CORRECTION REQUIRED: The previous draft failed validation: " + repair_feedback + ". Regenerate the COMPLETE package and obey every numeric requirement exactly. Do not explain the correction.") if repair_feedback else ""}
Previous day's character names that MUST NOT be reused: {avoid}.
Create a fresh cast of 3–5 original animal characters with distinctive species, silhouettes, clothing, colours,
personalities, and voices. Use EXACTLY the same character designs and voices in all four scripts today.
Tomorrow must be able to use a new cast. No copyrighted characters or imitation of existing shows.

Create exactly FOUR ORIGINAL and DIFFERENT musical stories, in this order:
1. full episode: 3–4 minutes, exactly 5 scenes, 330–440 spoken Hindi words PLUS one original 60–90-word song.
2. Short: 1–1.2 minutes, exactly 3 scenes, 105–145 spoken Hindi words PLUS one original 25–45-word song.
3. full episode: 3–4 minutes, exactly 5 scenes, 330–440 spoken Hindi words PLUS one original 60–90-word song.
4. Short: 1–1.2 minutes, exactly 3 scenes, 105–145 spoken Hindi words PLUS one original 25–45-word song.

CRITICAL LENGTH AND STRUCTURE RULES:
- Full episodes need exactly 5 fully written scenes; Shorts exactly 3.
- Each scene needs natural, substantial Hindi dialogue and visible action.
- Every video must contain its own original, child-friendly Hindi rhyme/song with a repeated chorus.
- Include the complete song separately in a "song" object with title, lyrics, and musical_style.
- Make each song part of the story, with visible singing and character action.
- Full-episode dialogue must be 330–440 words; Short dialogue 105–145 words.
- Full songs must be 60–90 words; Short songs 25–45 words.
- Every scene needs substantial dialogue; never use one-line placeholder dialogue.
- Number scenes consecutively from 1. Never omit a scene.
- Internally count dialogue words for every video and expand or rewrite any story outside its required range.
Every story must have its own premise, conflict, actions, jokes, resolution and title. Do not recycle a story
or simply cut scenes from a full episode to make a Short. Dialogue, narration and lyrics must be natural Hindi in
Devanagari. Each scene must describe visible character actions, movement, expression, props and location.
Songs must be original, rhythmic, easy for ages 4–9 to sing, with no borrowed lyrics or melodies. Use simple
cause-and-effect that children can follow. Do not use long moral speeches.

Return ONLY valid JSON in this structure:
{{
 "date":"YYYY-MM-DD",
 "characters":[{{"name":"...","species":"...","visual_description":"...","personality":"...","voice_description":"..."}}],
 "videos":[
  {{
   "slot":1,"format":"full","title":"...","logline":"...","ending_message":"...",
   "song":{{"title":"...","lyrics":"...","musical_style":"..."}},
   "scenes":[{{"scene_number":1,"location":"...","time_of_day":"...","visual_description":"...","dialogue":[{{"speaker":"Narrator or exact character name","text":"..."}}],"sound_cues":["..."]}}]
  }},
  {{"slot":2,"format":"short","title":"...","logline":"...","ending_message":"...","song":{{"title":"...","lyrics":"...","musical_style":"..."}},"scenes":[...]}},
  {{"slot":3,"format":"full","title":"...","logline":"...","ending_message":"...","song":{{"title":"...","lyrics":"...","musical_style":"..."}},"scenes":[...]}},
  {{"slot":4,"format":"short","title":"...","logline":"...","ending_message":"...","song":{{"title":"...","lyrics":"...","musical_style":"..."}},"scenes":[...]}}
 ]
}}
Do not omit dialogue or shorten stories. Return complete JSON only.
"""
    body={"contents":[{"parts":[{"text":prompt}]}],
          "generationConfig":{"temperature":0.9,"responseMimeType":"application/json","maxOutputTokens":24576}}
    req=urllib.request.Request(f"{API_ROOT}/{MODEL}:generateContent?key={key}",
        data=json.dumps(body).encode(),headers={"Content-Type":"application/json"},method="POST")
    last=None
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req,timeout=240) as response:
                payload=json.loads(response.read().decode())
            return json.loads(payload["candidates"][0]["content"]["parts"][0]["text"])
        except urllib.error.HTTPError as exc:
            last=f"HTTP {exc.code}: {exc.read().decode(errors='replace')[:1000]}"
            if exc.code not in (429,500,502,503,504) or attempt==4: break
        except (urllib.error.URLError, KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
            last=str(exc)
            if attempt==4: break
        time.sleep(min(45,6*2**attempt))
    raise RuntimeError(f"Gemini package generation failed: {last}")

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--theme",default="")
    p.add_argument("--history",default="automation/cast_history.json")
    p.add_argument("--output",required=True)
    a=p.parse_args()
    history_path=Path(a.history)
    history=json.loads(history_path.read_text(encoding="utf-8")) if history_path.exists() else {}
    package = None
    last_error = None
    for attempt in range(1, 6):
        try:
            draft = generate(a.theme, history, str(last_error) if last_error else "")
            package = validate(draft, history)
            break
        except (ValueError, RuntimeError, KeyError, TypeError, AttributeError) as exc:
            last_error = exc
            print(f"DAILY_PACKAGE_ATTEMPT_{attempt}_FAILED: {exc}", file=sys.stderr, flush=True)
            if attempt == 5:
                raise RuntimeError(f"Could not generate a valid daily package after {attempt} complete attempts: {exc}") from exc
    if package is None:
        raise RuntimeError("Daily package generation ended without a validated package")
    out=Path(a.output); out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(package,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    history_path.parent.mkdir(parents=True,exist_ok=True)
    history_path.write_text(json.dumps({"previous_character_names":[c["name"] for c in package["characters"]],
        "last_package_date":package["date"]},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("DAILY_PACKAGE_VALIDATION=PASS")
    for i,v in enumerate(package["videos"],1):
        print(f"VIDEO_{i}={v['format']} | {v['title']} | {v['estimated_spoken_words']} words")
    print("DAILY_CAST="+", ".join(c["name"] for c in package["characters"]))

if __name__=="__main__":
    try: main()
    except Exception as exc:
        print(f"DAILY_PACKAGE_FAILED: {exc}",file=sys.stderr)
        raise SystemExit(1)
