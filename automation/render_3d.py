import bpy, math, json, os, subprocess
from mathutils import Vector
W,H,FPS=480,854,30
os.makedirs("output/scenes",exist_ok=True)
story=json.load(open("output/story.json",encoding="utf-8"))
t=story.get("title","").lower()
theme=next((k for words,k in [(("room","hotel"),"hotel"),(("message","voicemail"),"phone"),(("photograph","photo"),"photo"),(("train",),"train"),(("apartment",),"apartment"),(("minute","clock"),"clock")] if any(w in t for w in words)),"mystery")
dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1","output/voice.wav"],text=True))
frames=max(60,math.ceil(dur/5*FPS))
def material(n,c,glow=0):
 m=bpy.data.materials.new(n);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get("Principled BSDF")
 if p:
  p.inputs["Base Color"].default_value=(*c,1);p.inputs["Roughness"].default_value=.48
  if glow:
   if "Emission Color" in p.inputs:p.inputs["Emission Color"].default_value=(*c,1)
   if "Emission Strength" in p.inputs:p.inputs["Emission Strength"].default_value=glow
 return m
navy=material("Midnight",(0.018,.027,.07)); wall=material("Wall",(.055,.075,.13)); floor=material("Floor",(.035,.045,.075)); violet=material("Violet",(.22,.10,.72),.7); skin=material("Skin",(.82,.58,.40)); hair=material("Hair",(.035,.025,.04)); shirt=material("Jacket",(.20,.25,.72)); pants=material("Trousers",(.055,.07,.13)); white=material("Eyes",(.95,.95,1)); black=material("Black",(.008,.01,.02)); amber=material("Warm light",(1,.42,.08),1.8)
def cube(n,loc,scale,mat,bev=.025):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=n;o.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat)
 if bev:
  b=o.modifiers.new("Soft block edges","BEVEL");b.width=bev;b.segments=2;o.modifiers.new("Normals","WEIGHTED_NORMAL")
 return o
def actor(x,y,coat=shirt):
 root=bpy.data.objects.new("Animated character rig",None);bpy.context.collection.objects.link(root);root.location=(x,y,0)
 def part(n,loc,scale,mat,parent=root):
  o=cube(n,(0,0,0),scale,mat);o.parent=parent;o.location=loc;return o
 part("Torso",(0,0,1.48),(.78,.42,.88),coat)
 part("Jacket front",(0,-.218,1.48),(.34,.025,.70),violet)
 head=bpy.data.objects.new("Head swivel",None);bpy.context.collection.objects.link(head);head.parent=root;head.location=(0,0,2.18)
 part("Square head",(0,0,0),(.62,.58,.62),skin,head)
 part("Hair cap",(0,.01,.31),(.68,.60,.20),hair,head)
 part("Hair fringe",(0,-.285,.22),(.46,.045,.18),hair,head)
 part("Hair left",(-.29,.02,.17),(.10,.56,.27),hair,head);part("Hair right",(.29,.02,.17),(.10,.56,.27),hair,head)
 for ex in (-.14,.14):
  part("Eye",(ex,-.30,.04),(.075,.025,.085),white,head)
  part("Pupil",(ex,-.32,.04),(.03,.012,.04),black,head)
  part("Eyebrow",(ex,-.305,.14),(.12,.035,.035),hair,head)
 part("Nose",(0,-.34,-.04),(.07,.07,.07),skin,head)
 part("Mouth",(0,-.315,-.12),(.16,.025,.035),black,head)
 for side in (-1,1):
  shoulder=bpy.data.objects.new("Shoulder joint",None);bpy.context.collection.objects.link(shoulder);shoulder.parent=root;shoulder.location=(side*.43,0,1.84)
  part("Upper arm",(0,0,-.19),(.25,.36,.42),coat,shoulder)
  elbow=bpy.data.objects.new("Elbow joint",None);bpy.context.collection.objects.link(elbow);elbow.parent=shoulder;elbow.location=(0,0,-.39)
  part("Forearm",(0,0,-.17),(.23,.34,.38),coat,elbow)
  part("Hand",(0,-.015,-.39),(.22,.25,.18),skin,elbow)
  hip=bpy.data.objects.new("Hip joint",None);bpy.context.collection.objects.link(hip);hip.parent=root;hip.location=(side*.20,0,1.02)
  part("Thigh",(0,0,-.14),(.28,.38,.34),pants,hip)
  knee=bpy.data.objects.new("Knee joint",None);bpy.context.collection.objects.link(knee);knee.parent=hip;knee.location=(0,0,-.31)
  part("Shin",(0,0,-.17),(.25,.34,.38),pants,knee)
  part("Sneaker",(0,-.12,-.39),(.33,.56,.20),black,knee)
  for joint in (shoulder,elbow,hip,knee):joint.rotation_mode="XYZ"
  for f in range(1,frames+1):
   phase=(f/max(1,frames-1))*math.pi*4
   swing=math.sin(phase)
   shoulder.rotation_euler.x=-side*swing*.48
   elbow.rotation_euler.x=.12+.12*(1+math.cos(phase))
   hip.rotation_euler.x=side*swing*.48
   knee.rotation_euler.x=max(0,math.cos(phase))*-.42
   for joint in (shoulder,elbow,hip,knee):joint.keyframe_insert(data_path="rotation_euler",frame=f)
 for f in range(1,frames+1):
  phase=(f/max(1,frames-1))*math.pi*4
  root.location=(x+.08*math.sin(phase*.5),y-.28*(f/max(1,frames-1)),.025+.035*(1+math.cos(phase*2)))
  root.rotation_euler.z=.035*math.sin(phase*.5)
  root.keyframe_insert(data_path="location",frame=f);root.keyframe_insert(data_path="rotation_euler",frame=f)
  head.rotation_euler.z=.10*math.sin(phase*.5)
  head.rotation_euler.x=.035*math.cos(phase)
  head.keyframe_insert(data_path="rotation_euler",frame=f)
 return root
def camera(target=(0,0,1.4),loc=(3.6,-8,3.2)):
 bpy.ops.object.camera_add(location=loc);c=bpy.context.object;c.data.lens=48;s=bpy.context.scene
 shots=[(1,1.28,-.85,.38,42),(frames//3,1.02,.55,.12,52),(2*frames//3,.86,.82,.48,62),(frames,1.12,-.42,.22,48)]
 for f,fac,side,lift,lens in shots:
  c.location=(loc[0]*fac+side,loc[1]*fac,loc[2]+lift)
  c.rotation_euler=(Vector(target)-c.location).to_track_quat("-Z","Y").to_euler()
  c.keyframe_insert(data_path="location",frame=f);c.keyframe_insert(data_path="rotation_euler",frame=f)
  c.data.lens=lens;c.data.keyframe_insert(data_path="lens",frame=f)
 s.camera=c
def setup():
 bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
 s=bpy.context.scene;s.render.engine="BLENDER_EEVEE_NEXT";s.render.resolution_x=W;s.render.resolution_y=H;s.render.resolution_percentage=100;s.render.fps=FPS;s.frame_start=1;s.frame_end=frames
 s.render.image_settings.file_format="PNG";s.render.image_settings.color_mode="RGB"
 s.display.shading.light="STUDIO";s.display.shading.studiolight_rotate_z=0.45;s.display.shading.color_type="MATERIAL";s.display.shading.show_shadows=True;s.display.shading.show_cavity=True;s.display.shading.cavity_type='BOTH';s.display.shading.curvature_ridge_factor=1.35;s.display.shading.curvature_valley_factor=1.1;s.display.shading.shadow_intensity=0.7;s.view_settings.view_transform="Standard"
 s.world.color=(.012,.016,.04)
 s.world.use_nodes=True;s.world.node_tree.nodes["Background"].inputs[0].default_value=(.012,.016,.04,1);s.world.node_tree.nodes["Background"].inputs[1].default_value=.22
 cube("Floor",(0,0,-.18),(14,14,.3),floor)
 def area(name,loc,power,color,size,target):
  bpy.ops.object.light_add(type="AREA",location=loc);l=bpy.context.object;l.name=name;l.data.energy=power;l.data.color=color;l.data.shape="DISK";l.data.size=size;l.rotation_euler=(Vector(target)-l.location).to_track_quat("-Z","Y").to_euler()
 area("Cool cinematic key",(-3,-4,5),850,(.42,.52,1),5,(0,0,1))
 area("Warm story rim",(3,1,4),1100,(1,.48,.20),3,(0,0,1.3))
 area("Soft front fill",(0,-5,2.8),350,(.62,.68,1),4,(0,0,1.2))
 cube("Back wall",(0,2.7,2.3),(9,.3,5),wall);cube("Left wall",(-4.5,0,2.3),(.3,5,5),navy);cube("Right wall",(4.5,0,2.3),(.3,5,5),navy)
 cube("Door frame",(0,2.48,1.35),(1.6,.12,2.7),violet);cube("Dark doorway",(0,2.38,1.35),(1.3,.08,2.4),navy)
 camera()
def build(i):
 setup()
 if theme=="hotel":
  cube("Suitcase",(-1,.1,.45),(.7,.4,.8),pants);cube("Handle",(-1,.1,.9),(.3,.08,.08),amber)
  if i>1:cube("Guest book",(.8,-.4,.1),(.65,.48,.1),violet)
  actor(-.8,-1.0); 
  if i>=2:actor(.8,.5,hair)
 elif theme=="phone":
  cube("Phone",(0,-.65,1.05),(.48,.12,.85),black);cube("Glowing screen",(0,-.73,1.05),(.4,.02,.7),violet)
  if i>=2:
   for j in range(3):cube("Footstep",(.35+j*.18,.7-j*.5,.03),(.14,.28,.04),amber)
  actor(-.9,-1.2)
 elif theme=="photo":
  cube("Photo frame",(0,2.28,1.8),(2,.14,1.5),amber);cube("Photo",(0,2.18,1.8),(1.8,.04,1.3),violet);actor(-.9,-1.2)
  if i>=2:actor(.2,1.8,hair)
 elif theme=="train":
  for x in (-2.4,-1.2,0,1.2,2.4):cube("Train window",(x,2.48,2),(.8,.08,1),violet)
  cube("Platform line",(0,-.5,.02),(8,.16,.04),amber);actor(-.9,-1)
  if i>=2:actor(1,1,hair)
 elif theme=="apartment":
  cube("Wall panel",(0,2.48,1.5),(1.1,.08,1),amber);actor(-.9,-1.1)
  if i>=2:cube("Phone",(.6,-.6,.5),(.45,.12,.8),violet)
 else:
  bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=.9,depth=.12,location=(0,2.45,2.3),rotation=(math.pi/2,0,0));bpy.context.object.data.materials.append(amber)
  cube("Clock hand",(0,2.35,2.55),(.05,.05,.55),violet);actor(-.9,-1.1)
 cube("Brand accent",(2.7,2.45,.12),(.8,.06,.08),violet)
 # Every story prop receives subtle, continuous motion instead of remaining a still backdrop.
 for obj in list(bpy.context.scene.objects):
  if obj.type=="MESH" and obj.parent is None and obj.name not in ("Floor","Back wall","Left wall","Right wall","Door frame","Dark doorway"):
   base=obj.location.copy();rot=obj.rotation_euler.copy()
   for f,offset,angle in ((1,0,0),(frames//2,.055,.045),(frames,.0,0)):
    obj.location=base+Vector((0,0,offset));obj.rotation_euler=rot;obj.rotation_euler.z+=angle
    obj.keyframe_insert(data_path="location",frame=f);obj.keyframe_insert(data_path="rotation_euler",frame=f)
 # Fine floating dust catches the key light and adds depth to the vertical frame.
 dustmat=material("Floating warm dust",(1,.55,.20),1.2)
 for j in range(12):
  x=-2.2+(j%4)*1.35;y=-1.8+(j//4)*1.35;z=.45+(j%3)*.65
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.025+(j%3)*.008,location=(x,y,z))
  mote=bpy.context.object;mote.name="Atmospheric dust";mote.data.materials.append(dustmat)
  for f,dx,dz in ((1,0,0),(frames//2,.12,.18),(frames,.24,0)):
   mote.location=(x+dx,y,z+dz);mote.keyframe_insert(data_path="location",frame=f)
 s=bpy.context.scene;s.frame_set(1);folder=f"output/scenes/scene{i+1}";os.makedirs(folder,exist_ok=True);s.render.filepath=folder+"/frame_";
 for frame in range(1,frames+1):
  s.frame_set(frame);s.render.filepath=f"{folder}/frame_{frame:04d}.png";bpy.ops.render.render(write_still=True)
 mp4=f"output/scenes/scene{i+1}.mp4"
 subprocess.run(["ffmpeg","-y","-hide_banner","-loglevel","error","-framerate",str(FPS),"-i",folder+"/frame_%04d.png","-c:v","libx264","-pix_fmt","yuv420p","-r",str(FPS),mp4],check=True)
 bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False);bpy.context.scene.camera=None
 return mp4
clips=[build(i) for i in range(5)]
with open("output/scenes/list.txt","w") as f:
 for c in clips:f.write("file '"+os.path.basename(c)+"'\n")
subprocess.run(["ffmpeg","-y","-hide_banner","-loglevel","error","-f","concat","-safe","0","-i","output/scenes/list.txt","-c","copy","output/animated-background.mp4"],check=True)
print("3D animation ready:",clips)
