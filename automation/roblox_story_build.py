#!/usr/bin/env python3
import json, sys, subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
KIT=Path("vendor/claude-animation-skills/kit").resolve()
sys.path.insert(0,str(KIT))
import anim

def main():
    if len(sys.argv)<2: raise SystemExit("usage: roblox_story_build.py output/story.json")
    story_path=Path(sys.argv[1]).resolve()
    audio=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else story_path.parent/"voice.wav"
    duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(audio)],text=True).strip())
    story=json.loads(story_path.read_text(encoding="utf-8"))
    palette=["#d7e9ef","#b9d8e5","#d8c8ed","#e6d5bd","#c7e0d1"]
    kinds=[]
    for beat in story.get("visual_beats",[])[:5]:
        q=(beat.get("visual_prompt","")+" "+beat.get("narration","")).lower()
        if any(x in q for x in ("clock","time","countdown")): kind="clock"
        elif any(x in q for x in ("key","box","ticket","envelope","badge")): kind="box"
        elif any(x in q for x in ("camera","reflection","mirror","monitor")): kind="camera"
        elif any(x in q for x in ("archive","book","file","record")): kind="archive"
        else: kind="door"
        kinds.append(kind)
    while len(kinds)<5: kinds.append("door")
    spec={"story":story,"palette":palette,"propKinds":kinds,"heroColor":"#2878e8","out":"roblox-story.mp4"}
    spec_path=story_path.parent/"roblox-story-spec.json"
    spec_path.write_text(json.dumps(spec,ensure_ascii=False),encoding="utf-8")
    upstream=Path("vendor/claude-animation-skills/skills/roblox/template.html")
    html=upstream.read_text(encoding="utf-8")
    marker='// #  SCENE   "The floor is lava, at school". Replace everything below with your own story.'
    start=html.index(marker)
    end=html.index("</script>",start)
    scene=(HERE/"roblox_scene.js").read_text(encoding="utf-8")
    html=html[:start]+scene+"\n"+html[end:]
    template=story_path.parent/"roblox-story-template.html"
    template.write_text(html,encoding="utf-8")
    sys.argv=[sys.argv[0],str(spec_path)]
    anim.build(template,{},duration=lambda _:duration,three=True)
    (story_path.parent/"roblox-story.mp4").replace(story_path.parent/"animated-background.mp4")
    print(f"Original Roblox 3D animation ready: {story_path.parent/'animated-background.mp4'} ({duration:.1f}s)")
if __name__=="__main__": main()
