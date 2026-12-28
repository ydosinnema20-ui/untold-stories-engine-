#!/usr/bin/env python3
"""Convert a fresh UNTOLD STORIES episode into five BlockRig cinematic shots."""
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
    return " | ".join(chunks)

def emotion(text):
    t = text.lower()
    if any(w in t for w in ["ran", "chased", "storm", "alarm", "panic", "suddenly", "screamed"]): return "scared"
    if any(w in t for w in ["discovered", "found", "revealed", "realized", "opened"]): return "shocked"
    if any(w in t for w in ["missing", "alone", "lost", "silence", "disappeared"]): return "sad"
    if any(w in t for w in ["smiled", "laughed", "relief", "safe"]): return "happy"
    return "determined"

def camera(i):
    options = [
      "wide establishing shot, slow crane down, reveal the full location",
      "medium over-the-shoulder tracking shot following the hero",
      "tight close-up on the clue, slow cinematic push in",
      "low angle reveal, short orbit as the discovery happens",
      "wide final shot, slow pull back after the twist"
    ]
    return options[min(i, len(options)-1)]

title = clean(story.get("title")) or "Untold Story"
if title in {"\\", "/", "|", "-"} or len(title) < 4:
    title = "The Last Signal at " + (location or "the unknown location")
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
    action = prompt or narration
    mood = "suspenseful"
    text = (scene + " " + narration + " " + action).lower()
    if any(w in text for w in ["storm", "rain", "thunder", "lightning"]):
        mood = "stormy suspense"
    elif any(w in text for w in ["escape", "chase", "run", "alarm"]):
        mood = "urgent"
    shots.append(
      f"### s{i+1:02d} · story{i+1:02d}\n"
      f"> {narration}\n\n"
      f"- captions: {captions(narration)}\n"
      f"- action: {action}\n"
      f"- camera: {camera(i)}\n"
      f"- faces: hero={emotion(narration)}\n"
      f"- mood: {mood}\n"
      f"- time: night\n"
      f"- min: 2.0\n"
    )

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
- **Length:** ~60 s, five individually staged 3D sets, one for each story beat.

## Shots

""" + "\n".join(shots)
project = Path(os.environ.get("BLOCKRIG_PROJECT", str(root / "output" / "blockrig-project")))
project.mkdir(parents=True, exist_ok=True)
(project / "docs").mkdir(exist_ok=True)
(project / "docs" / "story.md").write_text(story_md, encoding="utf-8")
scene_notes = []
for i, beat in enumerate(beats[:5]):
    scene_notes.append(f"- story{i+1:02d}: {clean(beat.get('scene'))}. {clean(beat.get('visual_prompt'))}")
(project / "docs" / "visuals.md").write_text(f"""# Visual direction

The source location is {location}. The render builds five separate 3D environments from the actual story beats,
not one reused room or generic background. Each shot receives its own set, lighting palette, location props,
and a clue object chosen from its narration and visual prompt.

Use Roblox-proportioned R15 characters, expressive faces, visible physical actions, readable silhouettes,
cinematic lighting, soft contact shadows and moving camera coverage. Keep the hero and important clue inside
the vertical safe area; reserve the lower third for captions. Keep character identity and wardrobe consistent.

## Story-specific sets

{chr(10).join(scene_notes)}

## Render look

- 1080x1920 vertical, 30 FPS, H.264.
- Saturated, polished game-world look; environment-specific colors and practical lights.
- Wide establishing coverage, tracking movement, clue close-ups, reveal angles and a final pull-back.
- Keep all key action above the caption band and away from the right-side Shorts controls.
""", encoding="utf-8")
(project / "docs" / "audio.md").write_text("""# Audio

## Voice

- engine: chatterbox-js
- voice: af_bella
- tempo: 1
- gap: 0.12
- commaPause: 0.14
- stopPause: 0.25
- duckDb: 4

Use one consistent English narrator. Deliver suspense calmly at first, increase urgency through the reveal,
and leave a short pause before the final twist. Keep music and sound effects below narration.
""", encoding="utf-8")
(project / "docs" / "feedback.md").write_text("# Render review\n\n- Verify each shot uses its own story-specific 3D environment, physical clue props, readable character action, camera movement and clear captions.\\n", encoding="utf-8")
print(f"Created BlockRig story brief: {len(shots)} shots | {title} | {location}")
