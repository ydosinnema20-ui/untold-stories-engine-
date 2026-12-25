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

# Match the illustrated scenes to the selected story blueprint. These are original
# Pillow illustrations (not stock images); the existing zoom, grain and light sweep
# below animate each scene.
import json
with open("output/story.json", encoding="utf-8") as f:
    story_data = json.load(f)
story_title = story_data.get("title", "").lower()

if "room that wasn't" in story_title or "room that was not" in story_title:
    theme = "hotel"
elif "message that arrived" in story_title:
    theme = "voicemail"
elif "photograph" in story_title:
    theme = "photo"
elif "last train" in story_title:
    theme = "train"
elif "apartment next door" in story_title:
    theme = "apartment"
elif "minute nobody" in story_title:
    theme = "minute"
else:
    theme = "mystery"

def story_scene(theme, stage):
    palettes = {
        "hotel": ((8, 12, 27), (42, 27, 57), (174, 143, 220)),
        "voicemail": ((8, 13, 30), (28, 23, 48), (105, 150, 255)),
        "photo": ((17, 12, 24), (52, 29, 43), (225, 175, 130)),
        "train": ((7, 14, 25), (28, 37, 54), (130, 185, 225)),
        "apartment": ((10, 13, 25), (40, 27, 48), (175, 125, 210)),
        "minute": ((6, 12, 27), (25, 30, 48), (145, 170, 230)),
        "mystery": ((9, 13, 31), (28, 24, 52), (150, 130, 230))
    }
    top, bottom, accent = palettes[theme]
    im = background(top, bottom)
    glow(im, 820 if stage % 2 == 0 else 300, 560, 390, accent, 95)
    d = ImageDraw.Draw(im, "RGBA")
    # A consistent cinematic frame keeps the series recognisable.
    d.rectangle((42, 42, W-42, H-42), outline=(*accent, 45), width=3)

    if theme == "hotel":
        # Receding hotel corridor, numbered door, suitcase, guestbook, then lift.
        d.polygon([(0,0),(W,0),(760,H),(320,H)], fill=(12,15,32,255))
        d.polygon([(0,0),(320,H),(0,H)], fill=(5,8,20,255))
        d.polygon([(W,0),(760,H),(W,H)], fill=(5,8,20,255))
        if stage == 0:
            for x in (140, 770):
                d.rectangle((x,360,x+210,1320), fill=(8,10,23,255), outline=(*accent,220), width=10)
                d.ellipse((x+165,830,x+185,850), fill=(230,190,130,255))
            d.text((420,220),"FLOOR 13",fill=(245,235,255,255))
        elif stage == 1:
            d.rounded_rectangle((280,920,800,1430),radius=55,fill=(16,18,35,255),outline=(*accent,255),width=12)
            d.rectangle((360,1000,720,1300),fill=(34,27,48,255))
            d.line((430,1080,650,1080),fill=(230,220,245,230),width=8)
            d.line((430,1140,630,1140),fill=(230,220,245,180),width=7)
            d.text((340,700),"ROOM 13",fill=(255,245,255,255))
        elif stage == 2:
            d.rounded_rectangle((300,540,780,1420),radius=30,fill=(6,8,18,255),outline=(*accent,255),width=12)
            d.rectangle((365,620,715,1320),fill=(25,22,42,255))
            d.line((420,760,660,760),fill=(235,220,250,220),width=7)
            d.line((420,830,640,830),fill=(235,220,250,180),width=7)
            d.ellipse((675,960,700,985),fill=(240,205,140,255))
        else:
            d.rectangle((220,250,860,1530),fill=(5,7,17,255),outline=(*accent,255),width=14)
            d.rectangle((270,300,810,1480),fill=(22,18,39,255))
            d.ellipse((505,600,575,670),fill=(3,5,12,255))
            d.polygon([(410,1280),(435,760),(645,760),(690,1280)],fill=(3,5,12,255))
    elif theme == "voicemail":
        if stage == 0:
            d.rounded_rectangle((260,330,820,1510),radius=75,fill=(3,6,16,255),outline=(*accent,255),width=14)
            d.rounded_rectangle((300,400,780,1420),radius=45,fill=(20,28,52,255))
            d.text((390,650),"VOICEMAIL",fill=(245,245,255,255))
            d.ellipse((470,850,610,990),outline=(*accent,255),width=12)
            d.polygon([(520,880),(520,960),(585,920)],fill=(245,245,255,255))
        elif stage == 1:
            d.rectangle((180,250,900,1650),fill=(5,8,18,255),outline=(*accent,255),width=18)
            d.ellipse((780,950,820,990),fill=(230,190,130,255))
            d.line((540,300,540,1600),fill=(65,70,95,255),width=8)
        elif stage == 2:
            d.rectangle((180,250,900,1650),fill=(5,8,18,255),outline=(*accent,255),width=18)
            for x,y in ((340,1500),(460,1400),(580,1300)):
                d.ellipse((x-35,y-55,x+35,y+55),fill=(2,4,10,230))
            d.rounded_rectangle((600,650,850,1150),radius=35,fill=(3,6,15,255),outline=(*accent,255),width=8)
        else:
            d.polygon([(180,250),(900,250),(780,1650),(300,1650)],fill=(3,5,14,255),outline=(*accent,255))
            d.ellipse((475,500,605,630),fill=(2,4,10,255))
            d.polygon([(360,1450),(400,700),(680,700),(730,1450)],fill=(2,4,10,255))
    elif theme == "photo":
        if stage == 0:
            d.rectangle((160,340,920,1430),fill=(5,7,15,255),outline=(*accent,255),width=28)
            d.rectangle((205,385,875,1385),fill=(36,27,36,255))
            for x in (370,540,700):
                d.ellipse((x-55,700,x+55,810),fill=(5,6,12,255))
                d.polygon([(x-100,1210),(x-75,820),(x+75,820),(x+100,1210)],fill=(5,6,12,255))
        elif stage == 1:
            d.rounded_rectangle((250,420,830,1460),radius=45,fill=(5,7,15,255),outline=(*accent,255),width=16)
            d.ellipse((430,650,650,870),outline=(220,215,205,255),width=18)
            d.rectangle((500,520,590,650),fill=(5,7,15,255))
            d.ellipse((480,720,600,840),fill=(2,4,10,255))
        elif stage == 2:
            d.rectangle((120,280,960,1530),fill=(5,7,15,255),outline=(*accent,255),width=24)
            d.ellipse((610,600,760,750),fill=(2,4,10,255))
            d.polygon([(560,1330),(580,760),(800,760),(840,1330)],fill=(2,4,10,255))
            d.line((170,450,900,1370),fill=(*accent,110),width=8)
        else:
            d.rectangle((140,280,940,1540),fill=(3,5,12,255),outline=(*accent,255),width=22)
            d.ellipse((465,560,615,710),fill=(2,4,10,255))
            d.polygon([(340,1400),(380,730),(700,730),(750,1400)],fill=(2,4,10,255))
            d.ellipse((800,1550,840,1590),fill=(*accent,255))
    elif theme == "train":
        if stage == 0:
            d.ellipse((420,230,660,470),outline=(*accent,255),width=18)
            d.line((540,350,540,260),fill=(245,245,255,255),width=12)
            d.line((540,350,610,390),fill=(245,245,255,255),width=12)
            d.line((0,1450,W,1450),fill=(*accent,180),width=10)
            d.line((120,1540,960,1540),fill=(*accent,110),width=6)
        elif stage == 1:
            d.polygon([(250,520),(830,520),(950,1500),(130,1500)],fill=(4,8,17,255),outline=(*accent,255))
            for x in (300,500,700):
                d.rectangle((x,700,x+130,980),fill=(115,160,205,190))
            d.ellipse((430,1190,650,1410),fill=(230,195,135,255))
        elif stage == 2:
            d.rounded_rectangle((300,560,780,1390),radius=35,fill=(3,6,15,255),outline=(*accent,255),width=12)
            d.rectangle((360,640,720,1030),fill=(23,34,52,255))
            d.text((405,1110),"ONE WAY",fill=(245,245,255,255))
        else:
            d.ellipse((445,400,635,590),fill=(2,4,10,255))
            d.polygon([(300,1450),(360,590),(720,590),(780,1450)],fill=(2,4,10,255))
            d.rectangle((0,1500,W,1550),fill=(*accent,120))
    elif theme == "apartment":
        if stage == 0:
            d.rectangle((100,260,980,1600),fill=(12,14,28,255),outline=(*accent,220),width=10)
            d.line((540,260,540,1600),fill=(*accent,130),width=8)
            for y in (700,900,1100):
                d.arc((420,y-70,660,y+70),0,360,fill=(*accent,180),width=8)
        elif stage == 1:
            d.rectangle((190,300,890,1600),fill=(4,7,17,255),outline=(*accent,255),width=16)
            d.rectangle((300,900,780,1370),fill=(30,26,43,255))
            d.ellipse((470,1010,610,1150),outline=(220,220,235,255),width=14)
            d.line((540,1150,540,1280),fill=(220,220,235,255),width=12)
        elif stage == 2:
            d.rectangle((130,350,950,1500),fill=(4,7,17,255),outline=(*accent,255),width=12)
            d.rectangle((280,680,800,1250),fill=(22,20,36,255))
            d.line((340,760,740,1160),fill=(*accent,255),width=12)
            d.line((740,760,340,1160),fill=(*accent,255),width=12)
            d.rounded_rectangle((430,1280,650,1500),radius=25,fill=(3,5,12,255),outline=(*accent,255),width=8)
        else:
            d.rectangle((200,280,880,1610),fill=(4,6,15,255),outline=(*accent,255),width=16)
            d.ellipse((490,600,590,700),fill=(2,4,10,255))
            d.polygon([(390,1450),(410,720),(670,720),(700,1450)],fill=(2,4,10,255))
    else:
        if stage == 0:
            d.ellipse((330,250,750,670),outline=(*accent,255),width=18)
            d.line((540,460,540,310),fill=(245,245,255,255),width=12)
            d.line((540,460,660,520),fill=(245,245,255,255),width=12)
            for x in range(100,1000,180):
                d.rectangle((x,1050,x+120,1580),fill=(4,7,18,255))
        elif stage == 1:
            d.polygon([(160,350),(920,350),(720,1600),(360,1600)],fill=(5,8,18,255),outline=(*accent,255))
            d.line((540,450,540,1500),fill=(*accent,170),width=8)
        elif stage == 2:
            for x,y in ((220,430),(560,620),(340,1050),(760,1250)):
                d.rectangle((x,y,x+220,y+280),fill=(5,7,16,255),outline=(*accent,220),width=8)
                d.ellipse((x+70,y+40,x+150,y+120),fill=(2,4,10,255))
        else:
            d.rectangle((170,300,910,1560),fill=(4,6,15,255),outline=(*accent,255),width=14)
            d.text((290,430),"MISSING",fill=(245,235,255,255))
            d.ellipse((450,600,630,780),fill=(2,4,10,255))
            d.polygon([(340,1400),(390,790),(690,790),(740,1400)],fill=(2,4,10,255))
    return im

scenes = [story_scene(theme, stage) for stage in range(4)]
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
    for i in range(1,5): f.write(f"file 'clip{i}.mp4'\n")
subprocess.run(["ffmpeg","-y","-hide_banner","-loglevel","error","-f","concat","-safe","0","-i","output/scenes/list.txt","-c","copy","output/animated-background.mp4"],check=True)
