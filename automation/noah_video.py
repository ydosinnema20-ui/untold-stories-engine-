#!/usr/bin/env python3
"""Story-driven 2.5D Roblox-inspired renderer adapted from the supplied Noah 03:17 script.
Reads the five dynamic visual beats from output/story.json and renders a silent animated
background; the workflow adds the existing Piper voice-over and timed captions.
"""
import argparse, json, math, os, subprocess
from multiprocessing import Pool, cpu_count
import numpy as np
from PIL import Image, ImageDraw, ImageFont

p = argparse.ArgumentParser()
p.add_argument("--story", default="output/story.json")
p.add_argument("--audio", default="output/voice.wav")
p.add_argument("--res", type=int, default=540, choices=(270, 360, 540, 720, 1080))
p.add_argument("--fps", type=int, default=12, choices=(8, 12, 15, 24, 30, 60))
p.add_argument("--crf", type=int, default=18)
p.add_argument("--preset", default="veryfast")
p.add_argument("--out", default="output/animated-background.mp4")
p.add_argument("--workers", type=int, default=min(4, max(1, cpu_count()-1)))
a = p.parse_args()
S=a.res/540; W=a.res; H=W*16//9; F=620*S; PI=math.pi
story=json.load(open(a.story,encoding="utf-8"))
beats=story.get("visual_beats",[])
if len(beats)!=5: raise SystemExit(f"Expected 5 visual beats, got {len(beats)}")
location=story.get("location","mysterious location").lower()
def duration():
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",a.audio],text=True).strip())
D=duration()
weights=[max(1,len(x.get("narration","").split())) for x in beats]
bounds=[0.0]
for w in weights: bounds.append(bounds[-1]+D*w/sum(weights))
N=max(1,math.ceil(D*a.fps))
def font(n):
    for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"):
        try: return ImageFont.truetype(f,max(8,int(n*S)))
        except OSError: pass
    return ImageFont.load_default()
def shade(c,k): return tuple(max(0,min(255,int(v*k))) for v in c)
class Scene:
    def __init__(self,cam,bg=(9,12,28),zoom=1):
        self.cam=cam; self.bg=bg; self.zoom=zoom; self.polys=[]
    def project(self,p):
        x,y,z=(p[i]-self.cam[i] for i in range(3)); z=max(.15,z)
        return (W/2+F*self.zoom*x/z,H*.46-F*self.zoom*y/z)
    def poly(self,pts,c,glow=False,bias=0):
        if min(q[2] for q in pts)-self.cam[2]<.2:return
        mid=[sum(q[i] for q in pts)/len(pts) for i in range(3)]
        dist=math.dist(mid,self.cam)
        if not glow:
            k=min(.92,dist/72); c=tuple(int(c[i]*(1-k)+self.bg[i]*k) for i in range(3))
        self.polys.append((dist+bias,[self.project(q) for q in pts],c))
    def box(self,x,y,z,w,h,d,c,glow=False,bias=0,T=None):
        v=[(x+i*w/2,y+j*h,z+k*d/2) for i in (-1,1) for j in (0,1) for k in (-1,1)]
        if T:v=[T(q) for q in v]
        faces=((0,1,3,2),(4,5,7,6),(0,1,5,4),(2,3,7,6),(0,2,6,4),(1,3,7,5))
        mid=np.mean(v,axis=0)
        for f in faces:
            pts=[v[i] for i in f]; fc=np.mean(pts,axis=0)
            n=np.cross(np.subtract(pts[1],pts[0]),np.subtract(pts[2],pts[0]))
            if np.dot(n,fc-mid)<0:n=-n
            if np.dot(n,np.array(self.cam)-fc)<=0:continue
            n=n/(np.linalg.norm(n)+1e-9); k=.66+.34*max(0,float(np.dot(n,(-.4,.65,-.65))))
            self.poly(pts,c if glow else shade(c,k*1.1),glow,bias)
    def draw(self,img):
        d=ImageDraw.Draw(img)
        for _,pts,c in sorted(self.polys,key=lambda z:-z[0]):d.polygon(pts,fill=c)
def rot(p,pivot,ang):
    x,y,z=p; y-=pivot
    return (x,pivot+y*math.cos(ang)+z*math.sin(ang),-y*math.sin(ang)+z*math.cos(ang))
def avatar(s,x,z,yaw=0,girl=False,walk=None,t=0,arm=0,head=0,scared=False,light=1):
    """Rounded faceted head, separate elbow/knee motion, blinking eyes and head turns."""
    skin=(245,205,160); shirt=(225,225,232) if girl else (35,105,200)
    pants=(95,65,125) if girl else (40,48,70); hair=(35,20,18) if girl else (115,68,30)
    bob=abs(math.sin(walk))*.07 if walk is not None else math.sin(t*2)*.02
    swing=math.sin(walk)*.58 if walk is not None else math.sin(t*1.6)*.035
    def world(q,ang=yaw+head):
        px,py,pz=q
        return (x+px*math.cos(ang)+pz*math.sin(ang),py+bob,z-px*math.sin(ang)+pz*math.cos(ang))
    if walk is not None:
        for side,sg in ((-1,1),(1,-1)):
            bend=-max(0,math.cos(walk)*sg)*.72
            limb(s,world,side*.25,1.15,1.12,.48,swing*sg,bend,pants,shade(pants,.82),.52)
    s.box(0,1.12,0,1.02,1.08,.54,shade(shirt,light),T=world)
    for side,sg in ((-1,-1),(1,1)):
        ang=arm if side==1 and arm else swing*sg
        limb(s,world,side*.74,2.16,1.1,.42,ang,.38 if arm else .14,shirt,skin,.66)
    ring=[(.43*math.cos(i*PI/8),.43*math.sin(i*PI/8)) for i in range(16)]
    v=[world((px,y,pz)) for y in (2.24,3.02) for px,pz in ring]
    mid=np.mean(v,axis=0); faces=[(i,(i+1)%16,16+(i+1)%16,16+i) for i in range(16)]+[tuple(range(16,32))]
    for f in faces:
        pts=[v[i] for i in f]; fc=np.mean(pts,axis=0)
        n=np.cross(np.subtract(pts[1],pts[0]),np.subtract(pts[2],pts[0]))
        if np.dot(n,fc-mid)<0:n=-n
        if np.dot(n,np.array(s.cam)-fc)>0:s.poly(pts,shade(skin,light),False,-.2)
    front=np.array(world((0,2.65,-.45))); back=np.array(world((0,2.65,.45)))
    if np.linalg.norm(front-s.cam)<np.linalg.norm(back-s.cam):
        blink=t%3.1<.12
        for ex in (-.16,.16):
            h=.012 if blink else (.11 if scared else .075)
            s.poly([world((ex+.055*math.cos(i*PI/5),2.7+h*math.sin(i*PI/5),-.46)) for i in range(10)],(15,12,16),True,-.9)
        s.poly([world((px,py,-.47)) for px,py in ((-.17,2.48),(-.08,2.43),(0,2.42),(.08,2.43),(.17,2.48))],(30,15,15),True,-.9)
    s.box(0,2.92,0,.92,.22,.9,shade(hair,light),T=world,bias=-.5)
    s.box(0,2.5,.36,.88,.48,.2,shade(hair,light),T=world,bias=-.4)
    if girl:
        for sx in (-.44,.44):s.box(sx,1.75,.08,.15,1.2,.55,shade(hair,light),T=world)
def limb(s,world,x,top,length,w,ang,bend,c1,c2,split):
    upper=lambda q:rot(q,top,ang)
    lower=lambda q:upper(rot(q,top-length*split,bend))
    s.box(x,top-length*split,0,w,length*split,.46,c1,T=lambda q:world(upper(q)))
    s.box(x,top-length,0,w*.96,length*(1-split),.45,c2,T=lambda q:world(lower(q)))
def environment(s,t,stage):
    z=9.8; blue=(55,115,210); violet=(115,70,210); amber=(255,185,80); dark=(35,43,68)
    if "aquarium" in location:
        for x in (-3,-1.5,0,1.5,3):
            s.box(x,.15,z,1,3,.12,blue,True); s.box(x,.3,z-.1,.75,.08,.08,amber,True)
            s.box(x+.2*math.sin(t+x),1+.4*math.sin(t*2+x),z-.2,.3,.14,.08,amber,True)
    elif "observatory" in location:
        s.box(0,.8,z,4,2.6,.3,dark); s.box(0,3.2,z,3.3,.14,.14,violet,True)
        s.box(0,2,z-1,2.6,.2,.2,amber); s.box(.7,2.3,z-1,.25,1,.25,blue)
    elif "car park" in location:
        for x in (-3,-1.2,1.2,3):s.box(x,0,z,.3,4,.35,dark)
        for x in (-1.8,1.8):s.box(x,.2,z-1,1.5,.6,2.4,blue)
    elif "lighthouse" in location:
        for i in range(5):s.box(0,i*.65,z,1.7-i*.12,.72,1.5-i*.12,dark)
        s.box(0,3.7,z-1.2,2,.18,.18,amber,True);s.box(0,4,z,.75,.45,.75,violet,True)
    elif "amusement" in location:
        for i in range(16):
            q=i*2*PI/16+t*.18;s.box(2*math.cos(q),2.1+2*math.sin(q),z,.15,.15,.15,amber,True)
        s.box(0,0,z,.12,4.2,.12,violet)
    elif "motel" in location or "hotel" in location:
        for x in (-3,-1.5,0,1.5,3):
            s.box(x,0,z,1,2.8,.12,dark);s.box(x,2.3,z-.1,.55,.08,.08,amber,True)
    elif "forest" in location:
        for x in (-3,-2,-1,1,2,3):
            s.box(x,0,z,.25,4,.3,dark);s.box(x,2.5+.08*math.sin(t+x),z,1.2,1.6,1,violet)
    elif "museum" in location or "archive" in location:
        for x in (-2.5,-1.3,1.3,2.5):
            s.box(x,0,z,.16,3.8,.5,dark)
            for y in (.7,1.4,2.1,2.8):s.box(x,y,z-.3,.8,.3,.25,amber if y==2.1 else violet)
    elif "ship" in location:
        for x in (-2.5,-1.2,0,1.2,2.5):s.box(x,.2,z,1.1,2.6,1.1,violet if x==0 else dark)
    elif "snow" in location or "village" in location:
        for x in (-2.5,0,2.5):
            s.box(x,.1,z,1.8,2.1,1.4,dark)
            s.poly([(x-1,2.2,z-.8),(x,3.2,z-.8),(x+1,2.2,z-.8)],(205,220,245),True)
    elif "shopping" in location:
        for x in (-2,2):s.box(x,.1,z,1.8,3,.3,violet);s.box(x,1,z-.2,1.3,.8,.08,blue,True)
        for i in range(6):s.box(-.5+i*.2,.3+i*.35,z-1,2,.12,.7,amber)
    elif "radio" in location or "laboratory" in location:
        for y in (.6,1.3,2,2.7):
            s.box(0,y,z,2.5,.48,.5,dark);s.box(.7,y+.1,z-.3,.22,.12,.08,amber,True)
    elif "greenhouse" in location:
        for x in (-2.5,-1,1,2.5):s.box(x,0,z,.08,3.8,.08,blue,True);s.box(x,.6,z-.4,.65,1.2,.5,violet)
    elif "train" in location or "depot" in location:
        for x in (-1.7,-.55,.55,1.7):s.box(x,.02,z,.12,.08,6,amber)
        s.box(0,.7,z+.5,4.5,1.8,1.8,dark)
    elif "hospital" in location:
        for x in (-2.2,0,2.2):s.box(x,.55,z,1.7,.18,2,blue);s.box(x,1.8,z,.5,.9,.5,dark)
    elif "cinema" in location:
        s.box(0,1.7,z+1,6,2.5,.15,violet,True)
        for row in range(3):
            for x in (-2,-1,0,1,2):s.box(x,.1+row*.25,z-1+row,.65,.9,.55,dark)
    elif "storm drain" in location:
        for x in (-2.8,2.8):s.box(x,0,z,.35,3.8,6,dark)
        for y in (.6,1.3,2,2.7):s.box(0,y,z,5.4,.12,.12,blue)
    else:
        for x in (-2.6,2.6):s.box(x,0,z,.25,3.8,.3,dark)
        s.box(0,3.1,z,5.4,.12,.12,violet)
def story_prop(s,text,t,stage):
    v=(255,int(130+60*(.5+.5*math.sin(t*4))),65); blue=(65,120,230); x,z=1,6.8
    q=text.lower()
    if stage==1:
        if any(k in q for k in ("clock","countdown","time")):
            s.box(x,2,z,1.15,.8,.14,(18,22,38));s.box(x,2,z-.1,.85,.5,.04,v,True)
            s.box(x+.2*math.sin(t*2),2.15,z-.16,.06,.38,.04,blue,True)
        elif any(k in q for k in ("camera","footage","monitor","reflection","mirror")):
            s.box(x,1.7,z,1.3,.9,.14,(18,22,38));s.box(x,1.7,z-.1,1.05,.67,.04,blue,True)
            s.box(x+.2*math.sin(t*2),1.25,z-.18,.24,.5,.05,v,True)
        elif any(k in q for k in ("voice","intercom","announcement")):
            s.box(x,1.8,z,.85,.6,.16,(18,22,38))
            for i in range(4):s.box(x-.3+i*.2,1.35,z-.15,.07,.15+.3*abs(math.sin(t*5+i)),.05,v,True)
        else:
            s.box(x,1.2,z,1,1.5,.25,blue,True);s.box(x,2.1+.18*math.sin(t*2),z-.2,.55,.12,.1,v,True)
    if stage==2:
        if any(k in q for k in ("key","ticket","badge","envelope")):
            s.box(x,.8,z,.85,.13,.12,v,True);s.box(x+.36,.66,z,.13,.35,.12,v,True)
        elif any(k in q for k in ("recorder","cassette","box")):
            s.box(x,.8,z,.8,.5,.4,blue,True);s.box(x,.95,z-.23,.42,.12,.05,v,True)
        else:
            s.box(x,.8,z,.95,.68,.06,(225,220,195),True)
            s.box(x,.9,z-.05,.58,.08,.025,blue)
        s.box(x,1.42+.06*math.sin(t*3),z+.08,1.4,.035,.035,v,True)
def make_frame(t):
    stage=next((i for i in range(5) if bounds[i]<=t<bounds[i+1]),4)
    u=(t-bounds[stage])/max(.1,bounds[stage+1]-bounds[stage]); u=max(0,min(1,u)); e=u*u*(3-2*u)
    prompt=(beats[stage].get("visual_prompt","")+" "+beats[stage].get("narration","")).lower()
    cam=((.25*math.sin(t*.2),2.9,-4.7) if stage in (0,1) else
         ((.4,2.8,-3.2) if stage==2 else ((-.8+.2*math.sin(t),3.2,-5.2) if stage==3 else (.4*math.sin(t*.6),3,-4.5))))
    zoom=(1.15,1.22,1.45,1.18,1.25)[stage]
    s=Scene(cam,(8,11,26),zoom)
    s.poly([(-8,0,-1),(8,0,-1),(8,0,36),(-8,0,36)],(42,46,65))
    s.poly([(-8,0,18),(8,0,18),(8,8,18),(-8,8,18)],(35,42,72))
    environment(s,t,stage)
    z=5.0
    if stage==0:
        avatar(s,-.65,z+.9*e,yaw=PI*.78-.2*e,walk=(t-bounds[0])*4.2,t=t,head=.12*math.sin(t),light=1.05)
        s.box(1.9,.1,7.8,.9,2.8,.12,(145,90,215),True)
    elif stage==1:
        avatar(s,-.65,z,yaw=PI*.88,t=t,arm=.45+.22*math.sin(t*2),head=.35*math.sin(t),scared=e>.25,light=1.05)
        story_prop(s,prompt,t,stage)
        if any(k in prompt for k in ("stranger","person","figure","someone","shadow")):avatar(s,1.25,9.2,girl=True,t=t+1.2,light=.8)
    elif stage==2:
        avatar(s,-.55,z,yaw=PI*(.78-.58*e),t=t,arm=.82*e,head=.25,scared=True,light=1.08)
        story_prop(s,story.get("visual_identity","")+" "+prompt,t,stage)
    elif stage==3:
        avatar(s,-.85,z-.1,yaw=PI*(.65-.28*e),t=t,arm=.8,head=.55*math.sin(t),scared=True)
        if any(k in prompt for k in ("person","stranger","missing","victim","shift","someone","self")):
            avatar(s,1.05,9.0-.9*e,girl=True,t=t+1.6,head=-.2,light=1.12)
        else:
            s.box(1,.4,7.8,1.6,2.6,.35,(105,65,205),True)
            s.box(1,2.9+.2*math.sin(t*3),7.6,.9,.12,.12,(255,170,70),True)
    else:
        avatar(s,-.8+.7*e,z-.2+.8*e,yaw=PI*(1-.5*e),walk=(t-bounds[4])*6,t=t,arm=.95,head=-.55*e,scared=True)
        s.box(1.55,.1,8.5,1.15,2.8,.16,(255,165,65),True)
        if any(k in prompt for k in ("girl","woman","stranger","person","figure","shadow")):avatar(s,1,7.2,girl=True,t=t+1,light=.9)
    for j in range(9):
        x=-2.6+(j%5)*1.3+.1*math.sin(t+j); y=.5+(j%3)*.7+.13*math.sin(t*1.6+j*2)
        s.box(x,y,5.5+(j%4)*1.2,.035,.035,.035,(255,185,90),True,bias=-.5)
    img=Image.new("RGB",(W,H),s.bg);s.draw(img)
    d=ImageDraw.Draw(img);d.ellipse((W*.78,H*.075,W*.86,H*.12),fill=(125,145,185))
    d.text((W/2,H*.055),"UNTOLD STORIES",font=font(17),fill=(225,230,245),anchor="mm",
           stroke_width=max(1,int(S)),stroke_fill=(0,0,0))
    return img
def render(i):return make_frame(i/a.fps).tobytes()
if __name__=="__main__":
    os.makedirs(os.path.dirname(a.out) or ".",exist_ok=True)
    cmd=["ffmpeg","-y","-hide_banner","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(a.fps),"-i","-","-an","-c:v","libx264","-preset",a.preset,"-crf",str(a.crf),"-pix_fmt","yuv420p","-movflags","+faststart",a.out]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        workers=max(1,min(a.workers,cpu_count()))
        if workers==1:
            for frame in map(render,range(N)):proc.stdin.write(frame)
        else:
            with Pool(workers) as pool:
                for frame in pool.imap(render,range(N),chunksize=2):proc.stdin.write(frame)
        proc.stdin.close(); code=proc.wait()
        if code:raise SystemExit(f"ffmpeg renderer failed: {code}")
    except Exception:
        if proc.stdin and not proc.stdin.closed:proc.stdin.close()
        proc.kill();raise
    print(f"Animated background ready: {a.out} ({W}x{H}, {a.fps} fps, {D:.1f}s)")
