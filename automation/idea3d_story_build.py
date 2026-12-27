#!/usr/bin/env python3
import json, os, shutil, subprocess, sys
from pathlib import Path
ROOT=Path.cwd()
ENGINE=ROOT/'vendor/idea-to-3d'
PROJECT=ROOT/'output/idea3d'
STORY_PATH=Path(sys.argv[1] if len(sys.argv)>1 else 'output/story.json')
story=json.loads(STORY_PATH.read_text(encoding='utf-8'))
if not (ENGINE/'skills/idea-to-3d/scripts/scaffold.mjs').exists():
    raise SystemExit('idea-to-3d engine checkout is missing')
if PROJECT.exists(): shutil.rmtree(PROJECT)
scene=(ROOT/'automation/idea3d_scene.template.js').read_text(encoding='utf-8')
duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1','output/voice.wav'],text=True).strip())
scene=scene.replace('__STORY_JSON__',json.dumps(story,ensure_ascii=False)).replace('__DURATION__',str(max(55.0,duration)))
scene_path=ROOT/'output/idea3d-scene.js'
scene_path.write_text(scene,encoding='utf-8')
subprocess.run(['node',str(ENGINE/'skills/idea-to-3d/scripts/scaffold.mjs'),str(PROJECT),'--scene',str(scene_path)],check=True)
subprocess.run(['npm','install','--no-audit','--no-fund','puppeteer@24.34.0'],cwd=PROJECT,check=True)
subprocess.run(['node',str(ENGINE/'skills/idea-to-3d/scripts/cine-qa.mjs'),str(PROJECT),'--fps','8','--video','30','--size','1080x1920','--out','qa'],cwd=ROOT,check=True,env={**os.environ,'CHROME_PATH':os.environ.get('CHROME_PATH','')})
report=json.loads((PROJECT/'qa/report.json').read_text())
if not report.get('ok'): raise SystemExit('idea-to-3d cinematography QA did not pass; refusing final render')
preview=PROJECT/'qa/preview.mp4'
if not preview.exists() or preview.stat().st_size<100000: raise SystemExit('QA preview missing or unexpectedly small')
shutil.copy2(preview,'output/animated-background.mp4')
shutil.copy2(PROJECT/'qa/report.json','output/idea3d-qa-report.json')
for p in sorted((PROJECT/'qa').glob('sheet-*.png')):
    if p.name=='sheet-00.png': shutil.copy2(p,'output/idea3d-contact-sheet.png')
print('idea-to-3d render and cinematography QA passed for:',story.get('location'))
