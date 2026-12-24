#!/usr/bin/env python3
"""Create four illustrated, gently animated vertical scenes for UNTOLD STORIES."""
from PIL import Image, ImageDraw, ImageFilter
import math, os, random, subprocess

W, H = 1080, 1920
os.makedirs("output/scenes", exist_ok=True)
random.seed(41)

def background(top, bottom):
    im = Image.new("RGB", (W, H))
    p = im.load()
    for y in range(H):
        f = y / H
        c = tuple(int(top[i]*(1-f)+bottom[i]*f) for i in range(3))
        for x in range(W): p[x,y] = c
    return im

def glow(im, x, y, radius, color, strength=150):
    layer = Image.new("RGBA", (W,H), (0,0,0,0))
    d=ImageDraw.Draw(layer)
    d.ellipse((x-radius,y-radius,x+radius,y+radius), fill=(*color,strength))
    layer=layer.filter(ImageFilter.GaussianBlur(radius//2))
    im.paste(Image.alpha_composite(im.convert("RGBA"),layer).convert("RGB"))

def city_scene():
    im=background((9,13,31),(28,24,52)); d=ImageDraw.Draw(im,"RGBA")
    glow(im,820,420,360,(110,88,255),105); d=ImageDraw.Draw(im,"RGBA")
    for x in range(-20,W,115):
        h=random.randint(240,680); y=H-350-h
        d.rectangle((x,y,x+90,H-350),fill=(8,12,25,255))
        for wy in range(y+35,H-380,65):
            for wx in range(x+18,x+82,32):
                if random.random()>.45: d.rectangle((wx,wy,wx+9,wy+18),fill=(164,158,225,random.randint(70,170)))
    d.rectangle((0,H-350,W,H),fill=(5,8,18,255))
    d.rectangle((115,550,965,1510),outline=(150,143,210,210),width=10)
    d.line((540,550,540,1510),fill=(150,143,210,180),width=7)
    d.line((115,1030,965,1030),fill=(150,143,210,180),width=7)
    # silhouette looking out of the window
    d.ellipse((440,880,640,1080),fill=(4,6,16,255))
    d.polygon([(360,1470),(390,1110),(500,1030),(590,1030),(700,1110),(735,1470)],fill=(4,6,16,255))
    return im

def phone_scene():
    im=background((10,12,29),(25,20,45)); glow(im,540,1000,470,(85,75,255),145)
    d=ImageDraw.Draw(im,"RGBA")
    d.rounded_rectangle((245,390,835,1510),radius=80,fill=(4,6,15,255),outline=(160,155,205,255),width=12)
    d.rounded_rectangle((275,440,805,1455),radius=45,fill=(17,22,43,255))
    d.rounded_rectangle((455,465,625,485),radius=10,fill=(100,105,130,255))
    d.rounded_rectangle((330,640,750,850),radius=32,fill=(55,65,100,255))
    d.text((370,690),"UNKNOWN NUMBER",fill=(185,190,220,255))
    d.text((370,755),"You need to come home.",fill=(255,255,255,255))
    d.rounded_rectangle((385,930,770,1135),radius=32,fill=(75,64,145,255))
    d.text((425,985),"I never left.",fill=(255,255,255,255))
    d.ellipse((500,1370,580,1450),outline=(180,180,210,220),width=5)
    return im

def hallway_scene():
    im=background((8,11,26),(35,25,48)); glow(im,540,700,400,(130,75,190),90)
    d=ImageDraw.Draw(im,"RGBA")
    # perspective corridor
    d.polygon([(0,0),(1080,0),(760,1920),(320,1920)],fill=(15,17,35,255))
    d.polygon([(0,0),(320,1920),(0,1920)],fill=(6,9,22,255))
    d.polygon([(1080,0),(760,1920),(1080,1920)],fill=(6,9,22,255))
    d.polygon([(320,1920),(760,1920),(640,760),(440,760)],fill=(30,27,51,255))
    d.rectangle((390,390,690,1040),fill=(8,10,23,255),outline=(120,105,160,255),width=12)
    d.ellipse((640,700,665,725),fill=(230,190,120,255))
    for y in range(200,1750,190):
        d.line((540,y,540,y+80),fill=(100,90,140,100),width=3)
    return im

def reveal_scene():
    im=background((12,10,28),(39,19,43)); glow(im,540,760,500,(160,65,115),125)
    d=ImageDraw.Draw(im,"RGBA")
    d.rectangle((0,1350,W,H),fill=(5,7,18,255))
    # half-open doorway and long shadow
    d.polygon([(290,300),(720,240),(720,1390),(290,1500)],fill=(4,6,17,255),outline=(150,125,170,255))
    d.polygon([(720,240),(820,320),(820,1460),(720,1390)],fill=(34,23,48,255))
    d.polygon([(420,1450),(730,1330),(1000,1920),(170,1920)],fill=(2,4,12,210))
    d.ellipse((505,610,585,690),fill=(3,5,14,255))
    d.polygon([(450,980),(470,700),(620,700),(690,1000)],fill=(3,5,14,255))
    d.text((95,1600),"SOME SECRETS",fill=(200,190,225,220))
    d.text((95,1670),"NEVER STAY BURIED",fill=(255,255,255,255))
    return im

scenes=[city_scene(),phone_scene(),hallway_scene(),reveal_scene()]
for i,im in enumerate(scenes,1):
    im.save(f"output/scenes/scene{i}.png")

duration=float(subprocess.check_output([
    "ffprobe","-v","error","-show_entries","format=duration",
    "-of","default=noprint_wrappers=1:nokey=1","output/voice.wav"
],text=True).strip())
segment=duration/len(scenes)
for i in range(1,5):
    out=f"output/scenes/clip{i}.mp4"
    cmd=[
      "ffmpeg","-y","-hide_banner","-loglevel","error",
      "-loop","1","-framerate","30","-i",f"output/scenes/scene{i}.png",
      "-t",f"{segment:.3f}",
      "-vf","zoompan=z='min(zoom+0.00045,1.07)':d=1:s=1080x1920:fps=30,noise=alls=5:allf=t,drawbox=x='mod(t*150\\,1300)-150':y=0:w=4:h=1920:color=0x9b8cff@0.14:t=fill,fade=t=in:st=0:d=0.7,fade=t=out:st="+f"{max(0,segment-0.7):.3f}"+":d=0.7",
      "-an","-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p","-r","30",out
    ]
    subprocess.run(cmd,check=True)
with open("output/scenes/list.txt","w") as f:
    for i in range(1,5): f.write(f"file 'clip{i}.mp4'\\n")
subprocess.run(["ffmpeg","-y","-hide_banner","-loglevel","error","-f","concat","-safe","0","-i","output/scenes/list.txt","-c","copy","output/animated-background.mp4"],check=True)
