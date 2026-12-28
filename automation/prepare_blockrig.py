#!/usr/bin/env python3
"""Prepare a fresh BlockRig project with story-specific sets and resilient CC0 assets."""
import json, re, shutil, sys
from pathlib import Path

story_path = Path(sys.argv[1] if len(sys.argv) > 1 else "output/story.json")
project = Path(sys.argv[2] if len(sys.argv) > 2 else "vendor/blockrig/episodes/untold-stories")
story = json.loads(story_path.read_text(encoding="utf-8"))
beats = (story.get("visual_beats") or [])[:5]
if len(beats) < 4:
    raise SystemExit("Expected at least four story beats for the 3D set builder")

def clean(value):
    return re.sub(r"\s+", " ", str(value or "")).strip()

def classify(text):
    t = text.lower()
    rules = [
        ("aquarium", r"aquarium|underwater|ocean|sea life|fish tank|submarine"),
        ("forest", r"forest|woods|woodland|jungle|treehouse|wilderness|campground"),
        ("space", r"space station|spaceship|spacecraft|planet|galaxy|moon base|alien"),
        ("observatory", r"observatory|planetarium|telescope|astronomy|stargazing"),
        ("cinema", r"cinema|movie theater|movie theatre|projection booth|screening room|film theater|film theatre"),
        ("amusement", r"amusement park|theme park|carnival|fairground|roller coaster|funfair"),
        ("hospital", r"hospital|clinic|emergency room|medical|patient|ward|ambulance"),
        ("laboratory", r"laboratory|lab |research station|science lab|experiment|reactor|control room"),
        ("archive", r"archive|library|museum|records room|vault|basement|storage room"),
        ("school", r"school|classroom|university|college|campus|student"),
        ("ship", r"ship|boat|harbor|port|lighthouse|submarine|deck"),
        ("warehouse", r"warehouse|factory|industrial|workshop|loading dock|garage"),
        ("desert", r"desert|motel|roadside|canyon|dunes|arid"),
        ("castle", r"castle|fortress|dungeon|medieval|palace"),
        ("city", r"city|town|street|downtown|apartment|building|hotel|train station|subway"),
    ]
    for name, pattern in rules:
        if re.search(pattern, t):
            return name
    return "generic"

indoor_envs = {"aquarium", "space", "observatory", "cinema", "hospital", "laboratory", "archive", "school", "ship", "warehouse", "castle", "generic"}
location = clean(story.get("location")) or "mysterious location"
specs = []
for i, beat in enumerate(beats):
    scene = clean(beat.get("scene")) or f"Story beat {i+1}"
    narration = clean(beat.get("narration"))
    prompt = clean(beat.get("visual_prompt"))
    env = classify(location + " " + scene + " " + prompt)
    specs.append({
        "id": f"story{i+1:02d}",
        "environment": env,
        "indoor": env in indoor_envs,
        "location": location,
        "scene": scene,
        "narration": narration,
        "prompt": prompt,
    })

# Approve only the reviewed native install scripts required by the render toolchain.
package_path = project / "package.json"
package_json = json.loads(package_path.read_text(encoding="utf-8"))
package_json["allowScripts"] = {
    "bun": True,
    "esbuild": True,
    "onnxruntime-node": True,
    "sharp": True,
    "protobufjs": True,
}
package_path.write_text(json.dumps(package_json, indent=2) + "\n", encoding="utf-8")

# Replace fragile Poly Pizza fetches with local-project Kenney CC0 GLBs.
manifest_path = project / "assets" / "manifest.json"
manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
manifest.pop("polypizza", None)
manifest.setdefault("github", {})["kenney-animals"] = {
    "base": "https://raw.githubusercontent.com/Hidencod/tge-assets/main/packs/cube-pets/",
    "files": ["animal-dog.glb", "animal-parrot.glb"],
    "licence": "CC0 1.0",
    "author": "Kenney (kenney.nl)",
    "page": "https://github.com/Hidencod/tge-assets",
}
manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

assets_path = project / "src" / "world" / "assets.ts"
assets = assets_path.read_text(encoding="utf-8")
assets = assets.replace('"polypizza/bird.glb"', '"github/kenney-animals/animal-parrot.glb"')
assets = assets.replace('"polypizza/shiba.glb"', '"github/kenney-animals/animal-dog.glb"')
if "polypizza/" in assets:
    raise SystemExit("Unexpected Poly Pizza asset reference remains in src/world/assets.ts")
assets_path.write_text(assets, encoding="utf-8")

performance_path = project / "src" / "direction" / "performance.ts"
performance = performance_path.read_text(encoding="utf-8")
performance = performance.replace(' world.lib.pose(world.dog, "Walk", local);', ' // Kenney CC0 dog is a static mesh; position is animated by the shot path.')
performance_path.write_text(performance, encoding="utf-8")

# Use a small Piper-generated reference sample for Chatterbox instead of loading Kokoro's
# worker-based phonemizer at render time. Chatterbox still creates and scores the final speech.
engine_root = project.parents[1]
voice_path = engine_root / "src" / "cli" / "voice-js" / "make_voice.mjs"
voice = voice_path.read_text(encoding="utf-8")
def replace_voice_once(old, new, label):
    global voice
    if old not in voice:
        raise SystemExit("BlockRig voice template changed; cannot safely patch " + label)
    voice = voice.replace(old, new, 1)
replace_voice_once(
    'const { KokoroTTS } = useQwen?{}:await fromProject("kokoro-js");',
    'const externalVoiceSample = process.env.BLOCKRIG_VOICE_SAMPLE || null;\nconst { KokoroTTS } = useQwen || externalVoiceSample ? {} : await fromProject("kokoro-js");',
    "external reference voice import",
)
replace_voice_once(
    'const kokoro = useQwen?null:await KokoroTTS.from_pretrained("onnx-community/Kokoro-82M-v1.0-ONNX", { dtype: "fp32", device: "cpu" });',
    'const kokoro = useQwen || externalVoiceSample ? null : await KokoroTTS.from_pretrained("onnx-community/Kokoro-82M-v1.0-ONNX", { dtype: "fp32", device: "cpu" });',
    "skip Kokoro model when external reference exists",
)
old_use_voice = """async function useVoice(who) {
  if(useQwen||refs.has(who))return;
  const v = who === "narrator" ? { voice: cfg.voice, pitch: cfg.pitch } : VOICES[who];
  const k = await kokoro.generate(cfg.prompt, { voice: v.voice, speed: 0.95 });
  fs.writeFileSync(`${tmp}/k.wav`, Buffer.from(k.toWav()));
  const file=useFish?path.join(tmp,"ref-"+refs.size+".wav"):path.join(tmp,"prompt.wav");
  ff(`${tmp}/k.wav`, file, Math.abs(v.pitch - 1) > 1e-3 ? `rubberband=pitch=${v.pitch}:formant=shifted` : "anull", useFish?24000:chatter.SR);
  if(useFish)refs.set(who,file);
  else await cb.setVoice(readPcm(file,chatter.SR));
}"""
new_use_voice = """async function useVoice(who) {
  if(useQwen||refs.has(who))return;
  const v = who === "narrator" ? { voice: cfg.voice, pitch: cfg.pitch } : VOICES[who];
  const file=useFish?path.join(tmp,"ref-"+refs.size+".wav"):path.join(tmp,"prompt.wav");
  const filter = Math.abs((v.pitch ?? 1) - 1) > 1e-3 ? `rubberband=pitch=${v.pitch}:formant=shifted` : "anull";
  if (externalVoiceSample) {
    if (!fs.existsSync(externalVoiceSample)) throw new Error("BLOCKRIG_VOICE_SAMPLE not found: " + externalVoiceSample);
    ff(externalVoiceSample, file, filter, useFish?24000:chatter.SR);
  } else {
    const k = await kokoro.generate(cfg.prompt, { voice: v.voice, speed: 0.95 });
    fs.writeFileSync(`${tmp}/k.wav`, Buffer.from(k.toWav()));
    ff(`${tmp}/k.wav`, file, filter, useFish?24000:chatter.SR);
  }
  if(useFish)refs.set(who,file);
  else await cb.setVoice(readPcm(file,chatter.SR));
}"""
replace_voice_once(old_use_voice, new_use_voice, "external reference voice sample")
voice_path.write_text(voice, encoding="utf-8")

# GitHub-hosted runners do not expose a compatible physical GPU. Remotion 4's
# ANGLE backend fails there; SwANGLE uses SwiftShader through ANGLE and supports
# WebGL/Three.js in software. Patch both preview QA and final shot rendering.
renderer_patches = [
    (engine_root / "src" / "cli" / "cinematic.mjs",
     'const common={serveUrl,browserExecutable,chromiumOptions:{gl:"angle"}};',
     'const common={serveUrl,browserExecutable,chromiumOptions:{gl:"swangle"}};'),
    (engine_root / "src" / "cli" / "render.mjs",
     'const chromiumOptions = { gl: "angle" };',
     'const chromiumOptions = { gl: "swangle" };'),
]
for renderer_path, old_renderer, new_renderer in renderer_patches:
    renderer_source = renderer_path.read_text(encoding="utf-8")
    if old_renderer in renderer_source:
        renderer_source = renderer_source.replace(old_renderer, new_renderer, 1)
        renderer_path.write_text(renderer_source, encoding="utf-8")
    elif new_renderer not in renderer_source:
        raise SystemExit("BlockRig renderer template changed; cannot safely select software WebGL in " + str(renderer_path))
print("Configured SwANGLE software WebGL for preview and final rendering.")

# Install the shared story-set builder and the generated per-shot scene manifest.
source_builder = Path(__file__).with_name("blockrig_story_environments.ts")
target_builder = project / "src" / "world" / "storyEnvironments.ts"
shutil.copyfile(source_builder, target_builder)
(project / "src" / "world" / "storyWorld.json").write_text(json.dumps(specs, indent=2) + "\n", encoding="utf-8")

world_path = project / "src" / "world" / "World.ts"
world = world_path.read_text(encoding="utf-8")
def replace_once(old, new, label):
    global world
    if old not in world:
        raise SystemExit("BlockRig template changed; cannot safely patch " + label)
    world = world.replace(old, new, 1)

replace_once(
    'import type { RobloxCast } from "../cast/roblox";',
    'import type { RobloxCast } from "../cast/roblox";\nimport storySpecs from "./storyWorld.json";\nimport { buildStoryEnvironments } from "./storyEnvironments";',
    "story-world imports",
)
replace_once(
    '  const roomMap = rb?.maps[ROBLOX_ROOM.map];',
    '  let bedroomRoot: THREE.Group | null = null;\n  const roomMap = rb?.maps[ROBLOX_ROOM.map];',
    "bedroom root reference",
)
replace_once(
    '    const room = new THREE.Group(); room.position.copy(B); root.add(room);',
    '    const room = new THREE.Group(); bedroomRoot = room; room.position.copy(B); root.add(room);',
    "bedroom root assignment",
)
replace_once(
    '  const dog = lib.model("dog", { height: 2.6 }); dog.userData.noCollide = true; root.add(dog); // moving things: not colliders',
    '  const dog = lib.model("dog", { height: 2.6 }); dog.userData.noCollide = true; root.add(dog); // Kenney CC0 fallback model\n  const storySets = buildStoryEnvironments(root, lib, lawn, storySpecs as any[]);\n  for (const [id, point] of Object.entries(storySets.locations)) (LOCATIONS as any)[id] = point;',
    "story environment creation",
)
replace_once(
    '      const inside = o.location === "bedroom";',
    '      for (const [id, group] of Object.entries(storySets.groups)) group.visible = id === o.location;\n      const storyMode = !!storySets.groups[o.location];\n      street.visible = !storyMode && o.location !== "bedroom";\n      if (bedroomRoot) bedroomRoot.visible = !storyMode && o.location === "bedroom";\n      const inside = o.location === "bedroom" || storySets.indoor.has(o.location);',
    "story environment visibility",
)
world_path.write_text(world, encoding="utf-8")

print("Prepared " + str(len(specs)) + " unique 3D sets: " + ", ".join(s["environment"] for s in specs))
print("Removed Poly Pizza network dependency; replaced with Kenney CC0 dog/parrot assets.")
