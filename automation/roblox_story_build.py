#!/usr/bin/env python3
import json, sys, subprocess, re
from pathlib import Path
HERE=Path(__file__).resolve().parent
KIT=Path("vendor/claude-animation-skills/kit").resolve()
sys.path.insert(0,str(KIT))
import anim

def classify_location(location):
    q=location.lower()
    if any(x in q for x in ("aquarium","underwater","ocean","sea")): return "underwater"
    if any(x in q for x in ("forest","pine","village","park","street","motel","hotel","cliff","coast","desert","amusement")): return "outdoor"
    return "interior"

def scene_props(beat):
    q=(beat.get("visual_prompt","")+" "+beat.get("narration","")).lower()
    terms=["clock","key","box","ticket","envelope","badge","camera","mirror","monitor","archive","book","file","record","door","map","photograph","recorder","cassette","compass","window","light","alarm"]
    return " ".join(x for x in terms if x in q) or "clue"

def main():
    if len(sys.argv)<2: raise SystemExit("usage: roblox_story_build.py output/story.json [voice.wav]")
    story_path=Path(sys.argv[1]).resolve()
    audio=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else story_path.parent/"voice.wav"
    duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(audio)],text=True).strip())
    story=json.loads(story_path.read_text(encoding="utf-8"))
    beats=story.get("visual_beats",[])[:5]
    while len(beats)<5: beats.append({"visual_prompt":"","narration":""})
    spec={"story":story,"palette":["#d7e9ef","#b9d8e5","#d8c8ed","#e6d5bd","#c7e0d1"],"locationType":classify_location(story.get("location","")),"sceneProps":[scene_props(b) for b in beats],"heroColor":"#2878e8","out":"roblox-story.mp4"}
    spec_path=story_path.parent/"roblox-story-spec.json"
    spec_path.write_text(json.dumps(spec,ensure_ascii=False),encoding="utf-8")
    upstream=Path("vendor/claude-animation-skills/skills/roblox/template.html")
    html=upstream.read_text(encoding="utf-8")
    marker='// #  SCENE   "The floor is lava, at school". Replace everything below with your own story.'
    start=html.index(marker); end=html.index("</script>",start)
    scene=(HERE/"roblox_scene.js").read_text(encoding="utf-8")
    template=story_path.parent/"roblox-story-template.html"
    template.write_text(html[:start]+scene+"\n"+html[end:],encoding="utf-8")
    sys.argv=[sys.argv[0],str(spec_path)]
    anim.build(template,{},duration=lambda _:duration,three=True)
    (story_path.parent/"roblox-story.mp4").replace(story_path.parent/"animated-background.mp4")
    print(f"Story environment rendered: {story.get('location')} | {spec['locationType']} | {duration:.1f}s")
if __name__=="__main__": main()
