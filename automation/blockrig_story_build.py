#!/usr/bin/env python3
"""Convert UNTOLD STORIES story.json into a BlockRig project brief."""
import json, re, sys, os
from pathlib import Path

root = Path.cwd()
story_path = Path(sys.argv[1] if len(sys.argv) > 1 else "output/story.json")
story = json.loads(story_path.read_text(encoding="utf-8"))
beats = story.get("visual_beats") or []
if len(beats) < 4:
    raise SystemExit("Expected at least four story-specific visual beats")

def clean(s):
    return re.sub(r"\s+", " ", str(s or "")).strip()

def captions(text):
    words = re.findall(r"[A-Za-z0-9’'-]+", text.upper())
    chunks = [" ".join(words[i:i+4]) for i in range(0, len(words), 4)]
    return " | ".join(chunks[:8])

def emotion(text):
    t = text.lower()
    if any(w in t for w in ["ran", "chased", "storm", "alarm", "panic", "suddenly"]): return "scared"
    if any(w in t for w in ["discovered", "found", "revealed", "realized"]): return "shocked"
    if any(w in t for w in ["missing", "alone", "lost", "silence"]): return "sad"
    return "serious"

def camera(i, total):
    options = [
      "wide establishing shot, slow crane down",
      "medium over-the-shoulder tracking shot",
      "tight close-up, slow push in",
      "low angle reveal, short orbit",
      "wide final shot, slow pull back"
    ]
    return options[min(i, len(options)-1)]

title = clean(story.get("title")) or "Untold Story"
slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-") or "untold-story"
location = clean(story.get("location")) or "mysterious location"
genre = clean(story.get("genre")) or "Mystery"
shots = []
for i, beat in enumerate(beats[:5]):
    narration = clean(beat.get("narration"))
    prompt = clean(beat.get("visual_prompt"))
    scene = clean(beat.get("scene")) or f"story beat {i+1}"
    if not narration:
        narration = clean((story.get("narration") or "").split("\n\n")[min(i,4)])
    # Give each beat a distinct physical action and a camera instruction tied to its visual prompt.
    action = prompt or narration
    shots.extend([
      f"### s{i+1:02d} · {location}\n> {narration}\n\n- captions: {captions(narration)}\n- action: {action}\n- camera: {camera(i, len(beats))}\n- faces: hero={emotion(narration)}\n- mood: tense\n- time: night\n- min: 2.0\n"
    ])

story_md = f"""---
title: {title}
slug: {slug}
fps: 30
size: 1080x1920
---

# {title}

- **Hook:** {clean(story.get('hook'))}
- **Plot:** {clean(story.get('narration'))}
- **Genre:** {genre}
- **Length:** ~60 s, {len(shots)} story-specific shots, one primary location with beat-specific staging.

## Shots

""" + "\n".join(shots)
project = Path(os.environ.get("BLOCKRIG_PROJECT", str(root / "output" / "blockrig-project")))
project.mkdir(parents=True, exist_ok=True)
(project / "docs").mkdir(exist_ok=True)
(project / "docs" / "story.md").write_text(story_md, encoding="utf-8")
(project / "docs" / "visuals.md").write_text(f"""# Visual direction

This episode is set in {location}. Build a coherent, story-specific 3D environment rather than a generic room.
Use Roblox-proportioned characters, expressive faces, visible hand-held clue props, readable silhouettes,
cinematic lighting and soft contact shadows. Each shot must show the exact event described by its narration.
Vary wide, medium, close-up, low-angle and over-the-shoulder coverage. Keep the hero and important clue
inside the vertical safe area; reserve the lower third for captions. Use weather, time of day and lighting
to support the {genre.lower()} mood. Keep character wardrobe, scale and identity consistent between cuts.
""", encoding="utf-8")
(project / "docs" / "audio.md").write_text("""# Audio

- engine: chatterbox-js
- voice: af_bella
- expressive: 1
- tempo: 1
- gap: 0.12
- commaPause: 0.14
- stopPause: 0.25
- duckDb: 4

Use one consistent English narrator. Deliver suspense calmly at first, increase urgency through the reveal,
and leave a short pause before the final twist. Keep music and sound effects below narration.
""", encoding="utf-8")
(project / "docs" / "feedback.md").write_text("# Render review\n\n- First experimental render; inspect character consistency, scene/story match, action readability and pacing.\n", encoding="utf-8")
print(f"Created BlockRig story brief: {len(shots)} shots | {title} | {location}")
