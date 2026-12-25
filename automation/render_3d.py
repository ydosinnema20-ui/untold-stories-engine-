import bpy, math, json, os, subprocess
from mathutils import Vector
W,H,FPS=270,480,8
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
 # Original Roblox-inspired R6 avatar: clean block proportions, layered outfit and readable face.
 part("Classic block torso",(0,0,1.48),(.78,.42,.88),coat)
 part("Hoodie front panel",(0,-.218,1.48),(.34,.025,.70),violet)
 part("Hoodie pocket",(0,-.245,1.25),(.34,.035,.19),pants)
 for sx in (-.19,.19):
  part("Hoodie drawstring",(sx,-.25,1.70),(.025,.025,.20),white)
 part("Neck",(0,0,1.98),(.22,.25,.18),skin)
 head=bpy.data.objects.new("Expressive avatar head",None);bpy.context.collection.objects.link(head);head.parent=root;head.location=(0,0,2.18)
 part("Classic square avatar head",(0,0,0),(.66,.62,.66),skin,head)
 # Distinct hairstyle with layered angular locks, not a featureless cube.
 part("Hair cap",(0,.015,.32),(.72,.64,.20),hair,head)
 part("Hair fringe",(0,-.302,.22),(.48,.045,.18),hair,head)
 part("Hair side lock L",(-.31,-.02,.12),(.12,.52,.34),hair,head)
 part("Hair side lock R",(.31,-.02,.12),(.12,.52,.34),hair,head)
 part("Hair swept spike",(.18,.02,.47),(.22,.30,.18),hair,head)
 # Large readable cartoon eyes and eyebrows for emotion at phone-screen size.
 for ex in (-.155,.155):
  part("Cartoon eye",(ex,-.316,.055),(.105,.026,.13),white,head)
  part("Eye pupil",(ex,-.337,.045),(.052,.018,.075),black,head)
  part("Expressive eyebrow",(ex,-.326,.17),(.15,.035,.045),hair,head)
 part("Small nose",(0,-.345,-.035),(.065,.055,.065),skin,head)
 part("Friendly curved smile",(0,-.333,-.145),(.20,.022,.045),black,head)
 # Backpack and shoulder straps make the silhouette feel like a game avatar.
 part("Adventure backpack",(0,.285,1.48),(.48,.22,.62),pants)
 for sx in (-.25,.25):
  part("Backpack strap",(sx,-.226,1.54),(.09,.035,.72),amber)
 # Outfit accents and wrist bands help distinguish the hero from background actors.
 for sx in (-.43,.43):
  part("Sleeve cuff",(sx,-.015,1.57),(.27,.37,.12),amber)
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
   shoulder.rotation_euler.x=-side*swing*.72
   elbow.rotation_euler.x=.12+.12*(1+math.cos(phase))
   hip.rotation_euler.x=side*swing*.66
   knee.rotation_euler.x=max(0,math.cos(phase))*-.42
   for joint in (shoulder,elbow,hip,knee):joint.keyframe_insert(data_path="rotation_euler",frame=f)
 for f in range(1,frames+1):
  phase=(f/max(1,frames-1))*math.pi*4
  root.location=(x+.16*math.sin(phase*.5),y-.82*(f/max(1,frames-1)),.025+.055*(1+math.cos(phase*2)))
  root.rotation_euler.z=.035*math.sin(phase*.5)
  root.keyframe_insert(data_path="location",frame=f);root.keyframe_insert(data_path="rotation_euler",frame=f)
  head.rotation_euler.z=.10*math.sin(phase*.5)
  head.rotation_euler.x=.035*math.cos(phase)
  head.keyframe_insert(data_path="rotation_euler",frame=f)
 return root
def camera(target=(0,0,1.4),loc=(3.6,-8,3.2)):
 bpy.ops.object.camera_add(location=loc);c=bpy.context.object;c.data.lens=48;s=bpy.context.scene
 # Animated cinematic coverage: establishing wide, character push-in, reveal close-up, dramatic pullback.
 shots=[(1,1.42,-1.05,.48,38),(frames//3,1.02,.55,.18,52),(2*frames//3,.78,.92,.62,68),(frames,1.18,-.55,.28,46)]
 for f,fac,side,lift,lens in shots:
  c.location=(loc[0]*fac+side,loc[1]*fac,loc[2]+lift)
  c.rotation_euler=(Vector(target)-c.location).to_track_quat("-Z","Y").to_euler()
  c.keyframe_insert(data_path="location",frame=f);c.keyframe_insert(data_path="rotation_euler",frame=f)
  c.data.lens=lens;c.data.keyframe_insert(data_path="lens",frame=f)
 s.camera=c
def setup():
 bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
 s=bpy.context.scene;s.render.engine="BLENDER_EEVEE";s.render.resolution_x=W;s.render.resolution_y=H;s.render.resolution_percentage=100;s.render.fps=FPS;s.frame_start=1;s.frame_end=frames
 s.render.image_settings.file_format="PNG";s.render.image_settings.color_mode="RGB"
 s.eevee.taa_render_samples=12
 s.display.shading.light="STUDIO";s.display.shading.studiolight_rotate_z=0.45;s.display.shading.color_type="MATERIAL";s.display.shading.show_shadows=True;s.display.shading.show_cavity=True;s.display.shading.cavity_type="BOTH";s.display.shading.curvature_ridge_factor=1.2;s.display.shading.curvature_valley_factor=1.0;s.view_settings.view_transform="Standard";s.view_settings.look="Medium High Contrast";s.view_settings.exposure=0;s.view_settings.gamma=1
 s.world.color=(.012,.016,.04)
 s.world.use_nodes=True;s.world.node_tree.nodes["Background"].inputs[0].default_value=(.012,.016,.04,1);s.world.node_tree.nodes["Background"].inputs[1].default_value=.22
 cube("Floor",(0,0,-.18),(14,14,.3),floor)
 def area(name,loc,power,color,size,target):
  bpy.ops.object.light_add(type="AREA",location=loc);l=bpy.context.object;l.name=name;l.data.energy=power;l.data.color=color;l.data.shape="DISK";l.data.size=size;l.rotation_euler=(Vector(target)-l.location).to_track_quat("-Z","Y").to_euler()
 area("Cool cinematic key",(-3,-4,5),850,(.42,.52,1),5,(0,0,1))
 area("Warm story rim",(3,1,4),1100,(1,.48,.20),3,(0,0,1.3))
 area("Soft front fill",(0,-5,2.8),350,(.62,.68,1),4,(0,0,1.2))
 camera()
def build(i):
 setup()
 scene=story.get("visual_beats",[{}]*5)[i].get("scene","")
 # Each narration beat gets its own location, clue props and character staging.
 if scene=="hotel_lift":
  cube("Elevator doors",(-.9,2.25,1.4),(1.6,.12,2.8),violet);cube("Floor display",(1.0,2.18,2.35),(.55,.08,.32),black);cube("Impossible floor glow",(1.0,2.12,2.35),(.35,.03,.15),amber);actor(-.7,-1.0)
 elif scene=="impossible_hotel_corridor":
  for x in (-3,-1.5,0,1.5,3):
   cube("Corridor door",(x,2.48,1.25),(1.0,.10,2.5),pants)
   cube("Door light",(x,2.40,2.35),(.55,.04,.08),amber if x==1.5 else violet)
  cube("Lit destination doorway",(1.5,2.25,1.25),(1.1,.08,2.3),amber);actor(-.8,-1.3)
 elif scene=="guestbook_tomorrow":
  cube("Suitcase",(-1,.2,.48),(.9,.48,.85),pants);cube("Suitcase handle",(-1,.2,.95),(.36,.08,.08),amber)
  cube("Guestbook desk",(.8,.5,.75),(1.5,.75,.14),pants);cube("Open guestbook",(.8,.05,.86),(.85,.55,.06),white)
  cube("Tomorrow entry",(.8,-.25,.90),(.34,.025,.02),amber);actor(-1.3,-1.0)
 elif scene=="phone_warning":
  cube("Hotel bedside table",(.65,.25,.5),(.9,.65,.9),pants);cube("Old telephone",(.65,-.18,1.02),(.5,.36,.25),black)
  cube("Telephone indicator",(.65,-.38,1.05),(.12,.03,.06),amber);actor(-.8,-1.2)
 elif scene=="double_in_lift":
  cube("Elevator doors",(0,2.25,1.4),(2.0,.12,2.8),violet);actor(-.8,-1.0);actor(.8,1.0,hair)
 elif scene=="phone_voicemail":
  cube("Phone",(.2,-.55,1.0),(.55,.12,.95),black);cube("Glowing voicemail screen",(.2,-.63,1.0),(.44,.025,.75),violet)
  cube("Voicemail alert",(.2,-.66,1.3),(.22,.025,.08),amber);actor(-.9,-1.1)
 elif scene=="front_door_warning":
  cube("Front door",(0,2.3,1.35),(1.65,.18,2.7),pants);cube("Door lock",(.58,2.17,1.2),(.16,.10,.2),amber)
  actor(-.8,-1.2)
 elif scene=="empty_doorbell_camera":
  cube("Doorbell monitor",(.3,-.55,1.25),(1.35,.10,.85),black);cube("Empty porch feed",(.3,-.62,1.25),(1.18,.025,.65),violet)
  actor(-1.1,-1.0)
 elif scene=="door_closing":
  door=cube("Closing front door",(.1,2.0,1.35),(1.65,.16,2.7),pants);door.rotation_euler.z=-.42
  cube("Door latch",(.7,1.87,1.2),(.13,.08,.18),amber);actor(-.9,-1.2)
 elif scene=="wet_footprint":
  for j in range(4):cube("Wet footprint",(0.5-j*.24,-.8+j*.5,.015),(.18,.34,.025),violet)
  actor(-.8,-1.2)
 elif scene=="attic_photo_discovery":
  for x in (-2.2,-1.1,0,1.1,2.2):cube("Attic roof beam",(x,1.9,2.8),(.18,1.8,.18),pants)
  cube("Old photograph frame",(0,2.15,1.8),(1.8,.16,1.35),amber);cube("Old family photo",(0,2.04,1.8),(1.55,.04,1.1),violet);actor(-.9,-1.1)
 elif scene=="figure_in_photo":
  cube("Photo frame",(0,2.15,1.8),(2.0,.14,1.5),amber);cube("Photo image",(0,2.04,1.8),(1.75,.04,1.25),navy)
  actor(-.35,1.65,hair);actor(-.9,-1.1)
 elif scene=="photo_reflection":
  cube("Dark mirror",(0,2.35,1.8),(2.1,.10,1.65),black);cube("Photo reflection",(0,2.27,1.8),(1.8,.03,1.35),violet)
  actor(-.9,-1.1);actor(.6,1.6,hair)
 elif scene=="camera_reveal":
  cube("Photo frame",(0,2.15,1.8),(2.0,.14,1.5),amber);cube("Tiny camera in photo",(.3,2.0,1.8),(.35,.08,.22),black)
  cube("Camera lens",(.3,1.94,1.8),(.12,.03,.12),amber);actor(-.9,-1.1)
 elif scene=="person_inside_photo":
  cube("Oversized photo frame",(0,2.15,1.8),(2.3,.14,1.8),amber);cube("Glass photograph",(0,2.04,1.8),(2.05,.03,1.55),violet);actor(0,1.8)
 elif scene=="closed_station":
  for x in (-2.4,-1.2,0,1.2,2.4):cube("Station sign",(x,2.35,2.6),(.9,.12,.38),violet)
  cube("Departure board",(0,2.18,2.7),(1.7,.06,.32),black);cube("Last train display",(0,2.12,2.7),(.7,.025,.12),amber);actor(-1,-1)
 elif scene=="empty_train":
  cube("Train body",(0,2.25,1.45),(5.5,.45,2.3),pants)
  for x in (-2,-.7,.7,2):cube("Dark train window",(x,1.99,1.9),(.75,.05,.8),black)
  cube("Platform safety line",(0,-.8,.02),(7,.14,.04),amber);actor(-1,-1.2)
 elif scene=="named_ticket":
  cube("Ticket closeup",(0,-.4,1.2),(1.45,.08,.8),white);cube("Printed name strip",(0,-.46,1.3),(.9,.025,.07),violet)
  cube("Old address strip",(0,-.46,1.12),(1.05,.025,.06),amber);actor(-.9,-1.3)
 elif scene=="ghost_passengers":
  cube("Train interior bench",(0,.4,.7),(3.8,.65,.3),pants)
  for x in (-1.3,0,1.3):actor(x,.2,hair)
  actor(-.8,-1.2)
 elif scene=="train_departure":
  cube("Train doorway",(0,2.25,1.4),(1.6,.12,2.8),violet);actor(-.8,-1.1);actor(.8,1.1,hair)
 elif scene=="apartment_wall":
  cube("Shared apartment wall",(0,2.25,1.5),(5,.18,3),wall);cube("Knocking wall panel",(1,2.12,1.5),(.8,.05,.9),amber);actor(-.9,-1.2)
 elif scene=="empty_neighbor_room":
  cube("Bare apartment door",(0,2.25,1.35),(1.8,.12,2.7),pants)
  for x in (-1.7,1.7):cube("Empty wall socket",(x,2.08,.65),(.25,.04,.18),black)
  actor(-.9,-1.1)
 elif scene=="hidden_handset":
  cube("Broken wall panel",(0,2.15,1.5),(1.5,.08,1.1),pants);cube("Hidden telephone",(0,1.95,1.45),(.45,.14,.72),black)
  cube("Telephone cord",(.35,1.92,1.1),(.55,.035,.035),amber);actor(-.9,-1.1)
 elif scene=="voice_through_wall":
  cube("Wall panel",(0,2.15,1.5),(1.7,.08,1.3),wall);cube("Handset",(0,-.6,1.35),(.42,.14,.7),black)
  actor(-.9,-1.1)
 elif scene=="phone_in_bedroom":
  cube("Bedroom bed",(0,.7,.42),(2.7,1.5,.45),pants);cube("Bedroom phone",(.4,-.5,.65),(.48,.12,.85),black)
  cube("Ringing phone glow",(.4,-.58,.65),(.35,.025,.65),amber);actor(-.9,-1.1)
 elif scene=="clock_skip":
  cube("Microwave",(0,-.1,1.1),(1.5,.55,.85),black);cube("Digital clock display",(0,-.39,1.25),(.7,.03,.18),amber);actor(-.9,-1.1)
 elif scene=="street_time_gap":
  for x in (-2,-.7,.7,2):cube("Frozen pedestrian",(x,1.0,1.0),(.38,.38,1.8),pants)
  actor(-.9,-1.2)
 elif scene=="security_camera_alley":
  cube("Security monitor",(0,-.55,1.25),(1.5,.10,.95),black);cube("Alley camera feed",(0,-.62,1.25),(1.3,.025,.75),violet)
  actor(-.9,-1.1)
 elif scene=="missing_person_posters":
  for x in (-1.5,0,1.5):
   cube("Missing person poster",(x,2.15,1.8),(.9,.06,1.3),white)
   cube("Poster portrait",(x,2.10,1.95),(.45,.025,.5),violet)
  actor(0,-1.1)
 elif scene=="vanishing_alley":
  for x in (-2.4,2.4):cube("Alley wall",(x,1.2,1.8),(.25,4,3.6),wall)
  cube("Glowing 8:41 clock",(0,2.05,2.7),(1.1,.06,.35),amber);actor(0,-1.1)
 else:
  beat=story.get("visual_beats",[{}]*5)[i]
  prompt=(beat.get("visual_prompt","")+" "+story.get("location","")).lower()
  location=story.get("location","mysterious location").lower()
  # Build a different physical environment from the actual story location.
  if "aquarium" in location:
   for x in (-2.8,-1.4,0,1.4,2.8):
    cube("Aquarium glass tank",(x,2.0,1.8),(.95,.12,2.7),violet);cube("Tank glow",(x,1.9,.8),(.7,.04,.08),amber)
  elif "observatory" in location:
   bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=2.2,location=(0,2.2,2.4));dome=bpy.context.object;dome.name="Observatory dome";dome.scale=(1.8,.22,1.2);dome.data.materials.append(wall)
   cube("Telescope tube",(0,1.7,1.8),(2.5,.28,.28),amber)
  elif "car park" in location:
   for x in (-3,-1.5,1.5,3):cube("Parking pillar",(x,1.8,1.7),(.35,.35,3.4),wall)
   for x in (-1.8,1.6):cube("Parked car",(x,.8,.55),(1.3,2.2,.65),pants)
  elif "lighthouse" in location:
   bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=1.35,depth=4,location=(0,2,2));bpy.context.object.name="Lighthouse tower";bpy.context.object.data.materials.append(wall)
   cube("Lantern light",(0,.5,3.3),(1.5,.3,.2),amber)
  elif "amusement" in location:
   for x in (-2,-1,0,1,2):cube("Ferris wheel support",(x,2,1.8),(.12,.12,3.6),violet)
   bpy.ops.mesh.primitive_torus_add(major_radius=1.35,minor_radius=.07,location=(0,2,2.2),rotation=(math.pi/2,0,0));bpy.context.object.name="Ferris wheel";bpy.context.object.data.materials.append(amber)
  elif "motel" in location or "hotel" in location:
   for x in (-3,-1.5,0,1.5,3):
    cube("Motel room door",(x,2,1.3),(1.05,.12,2.6),pants);cube("Neon room sign",(x,1.9,2.2),(.55,.04,.12),amber)
  elif "forest" in location:
   for x in (-3,-2,-1,1,2,3):
    bpy.ops.mesh.primitive_cylinder_add(vertices=8,radius=.22,depth=4,location=(x,2,2));bpy.context.object.name="Pine tree trunk";bpy.context.object.data.materials.append(pants)
    bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=.9,radius2=.08,depth=1.8,location=(x,2,3.5));bpy.context.object.name="Pine canopy";bpy.context.object.data.materials.append(violet)
  elif "museum" in location:
   for x in (-2,0,2):cube("Museum plinth",(x,1.8,.65),(.9,.9,1.3),pants);cube("Glass exhibit",(x,1.8,1.7),(.8,.8,.8),violet)
  elif "ship" in location:
   for x in (-2.5,-1.3,0,1.3,2.5):cube("Cargo container",(x,2,1.2),(1.15,.9,2.4),violet if x%2 else pants)
  elif "archive" in location:
   for x in (-2.5,-1.2,1.2,2.5):
    cube("Archive shelf",(x,2,1.8),(.18,.5,3.6),pants)
    for z in (.6,1.2,1.8,2.4,3.0):cube("Archive box",(x,1.65,z),(.75,.35,.38),amber if z==1.8 else wall)
  elif "snowbound" in location or "village" in location:
   for x in (-2.5,0,2.5):
    cube("Village house",(x,2,1.3),(1.8,.9,2.6),wall);cube("Snow roof",(x,2,2.75),(2.1,1.1,.35),white)
  elif "shopping" in location:
   for x in (-2,2):cube("Shopfront",(x,2,1.5),(1.7,.15,3),violet)
   for z in (.5,1.0,1.5,2.0):cube("Escalator step",(0,-.2+z*.3,z),(2.2,.65,.14),amber)
  elif "radio" in location:
   for z in (.5,1.2,1.9,2.6,3.3):cube("Radio rack",(0,2,z),(2.8,.35,.5),pants)
   cube("Transmitter mast",(2.5,2,2.3),(.12,.12,4.6),amber)
  elif "greenhouse" in location:
   for x in (-2,-1,1,2):
    cube("Greenhouse glass",(x,2,1.9),(.08,3.5,3.8),violet)
    bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=.45,radius2=.08,depth=1.5,location=(x*.8,1.2,1.0));bpy.context.object.name="Oversized plant";bpy.context.object.data.materials.append(amber)
  elif "cliffside" in location:
   cube("Glass balcony rail",(0,2,1.4),(6,.12,1.4),violet);cube("Ocean horizon",(0,3.5,2.1),(8,.2,1.5),navy)
  elif "depot" in location or "train" in location:
   for x in (-1.5,-.5,.5,1.5):cube("Rail track",(x,1,.05),(.12,6,.12),pants)
   cube("Maintenance carriage",(0,2,1.4),(4,.9,2.3),wall)
  elif "hospital" in location:
   for x in (-2,0,2):
    cube("Hospital bed",(x,1,.55),(1.5,2,.4),white);cube("Monitor",(x,1.6,1.5),(.55,.3,.8),black)
  elif "cinema" in location:
   for row in range(3):
    for x in (-2,-1,0,1,2):cube("Cinema seat",(x,1.5-row,.65),(.65,.65,.9),violet)
   cube("Cinema screen",(0,2.7,2.2),(5,.12,2.4),white)
  elif "storm drain" in location:
   for x in (-2.5,2.5):cube("Concrete drain wall",(x,2,1.6),(.35,6,3.2),wall)
   for z in (.6,1.1,1.6,2.1):cube("Drain pipe",(0,2,z),(4,.22,.22),pants)
  elif "laboratory" in location:
   for x in (-2,0,2):
    cube("Lab workbench",(x,1,.75),(1.7,.8,.15),white);cube("Sealed specimen chamber",(x,1.1,1.7),(.85,.65,1.5),violet)
  else:
   for x in (-2.4,2.4):cube("Distinctive location wall",(x,2,1.7),(.25,4,3.4),wall)
  # Story-specific staging: each narration beat gets its own visible action.
  hero=actor(-.95,-1.25)
  if "lighthouse" in location:
   # Spiral stair, lantern room windows and the rotating beacon make the setting unmistakable.
   for j in range(7):
    step=cube("ACTION_lighthouse_stair",(0.9-j*.18,.35-j*.34,.18+j*.32),(1.35,.72,.12),violet)
    step.rotation_euler.y=-.10
   for x in (-1.25,1.25):
    cube("Lantern room window",(x,2.03,3.05),(.10,.12,.95),amber)
   beacon=bpy.data.objects.new("ACTION_rotating_lighthouse_beam",None);bpy.context.collection.objects.link(beacon);beacon.location=(0,1.85,3.05)
   for f,a in ((1,0),(frames//2,math.pi),(frames,math.pi*2)):
    beacon.rotation_euler.z=a;beacon.keyframe_insert(data_path="rotation_euler",frame=f)
   if i==0:
    door=cube("ACTION_entry_door",(1.25,.1,1.25),(.12,1.1,2.5),amber)
    for f,a in ((1,0),(frames//2,-.55),(frames,.05)):
     door.rotation_euler.z=a;door.keyframe_insert(data_path="rotation_euler",frame=f)
    for joint in [o for o in hero.children if "Shoulder joint" in o.name]:
     joint.rotation_euler.x=-.8;joint.keyframe_insert(data_path="rotation_euler",frame=frames//2)
   elif i==1:
    speaker=cube("ACTION_intercom_speaker",(.75,.35,1.8),(.65,.12,.55),black)
    for j in range(4):
     bar=cube("ACTION_voice_wave",(.35+j*.25,.26,1.8),(.07,.035,.16),amber)
     for f,z in ((1,.12),(frames//2,.42 if j%2 else .28),(frames,.12)):
      bar.scale.z=z/.16;bar.keyframe_insert(data_path="scale",frame=f)
    for joint in [o for o in hero.children if "Shoulder joint" in o.name]:
     joint.rotation_euler.x=-1.05;joint.keyframe_insert(data_path="rotation_euler",frame=frames//2)
   elif i==2:
    panel=cube("ACTION_service_panel",(.8,.25,1.45),(.95,.12,1.25),pants)
    cassette=cube("ACTION_cassette",(.8,-.05,1.35),(.55,.12,.32),amber)
    for f,a in ((1,0),(frames//2,-1.0),(frames,-1.0)):
     panel.rotation_euler.z=a;panel.keyframe_insert(data_path="rotation_euler",frame=f)
    for f,z in ((1,.95),(frames//2,1.35),(frames,1.35)):
     cassette.location.z=z;cassette.keyframe_insert(data_path="location",frame=f)
    for joint in [o for o in hero.children if "Shoulder joint" in o.name]:
     joint.rotation_euler.x=-1.2;joint.keyframe_insert(data_path="rotation_euler",frame=frames//2)
   elif i==3:
    gear=bpy.data.objects.new("ACTION_ancient_mechanism",None);bpy.context.collection.objects.link(gear);gear.location=(.8,1.35,1.75)
    for rad in (.72,.42):
     bpy.ops.mesh.primitive_torus_add(major_radius=rad,minor_radius=.09,major_segments=32,minor_segments=8,location=gear.location)
     part=bpy.context.object;part.name="ACTION_gear_ring";part.data.materials.append(amber);part.parent=gear;part.location=(0,0,0)
    for f,a in ((1,0),(frames//2,math.pi),(frames,math.pi*2)):
     gear.rotation_euler.y=a;gear.keyframe_insert(data_path="rotation_euler",frame=f)
    shadow=actor(1.35,1.35,hair)
    shadow.scale=(1.35,1.35,1.35)
    shadow.keyframe_insert(data_path="scale",frame=1);shadow.scale=(1.8,1.8,1.8);shadow.keyframe_insert(data_path="scale",frame=frames)
   else:
    exitdoor=cube("ACTION_escape_door",(1.25,.2,1.35),(.14,1.3,2.7),amber)
    for f,a in ((1,0),(frames//2,-1.15),(frames,-1.35)):
     exitdoor.rotation_euler.z=a;exitdoor.keyframe_insert(data_path="rotation_euler",frame=f)
    hero.location=(-.95,-1.25,0);hero.keyframe_insert(data_path="location",frame=1)
    hero.location=(.35,.25,0);hero.keyframe_insert(data_path="location",frame=frames)
  else:
   if i==0:
    cube("Story entrance",(1.0,1.0,1.25),(1.15,.16,2.5),amber)
   elif i==1:
    if "camera" in prompt or "reflection" in prompt:
     cube("Anomaly monitor",(.8,-.4,1.35),(1.25,.12,.9),black);cube("Impossible image",(.8,-.48,1.35),(1.05,.03,.7),violet)
    elif "clock" in prompt or "countdown" in prompt:
     cube("Anomalous clock",(.8,1.6,2.2),(1.0,.12,.4),amber)
    else:
     cube("Anomaly evidence",(.8,.4,1.25),(.9,.9,1.5),violet);actor(1.0,1.4,hair)
   elif i==2:
    cube("Discovered clue",(.8,-.2,1.0),(.95,.12,.7),amber);cube("Clue pedestal",(.8,.1,.5),(1.15,.8,.15),pants)
   elif i==3:
    cube("Reveal structure",(.8,1.5,1.7),(1.7,.18,2.6),violet);actor(1.05,1.0,hair)
   else:
    cube("Final escape route",(1.1,1.6,1.5),(1.5,.12,2.8),amber);actor(1.0,1.2,hair)
  print("Dynamic scene",i+1,"for",location,":",beat.get("visual_prompt",""))
 cube("Brand accent",(2.7,2.45,.12),(.8,.06,.08),violet)
 # Every story prop receives subtle, continuous motion instead of remaining a still backdrop.
 for obj in list(bpy.context.scene.objects):
  if obj.type=="MESH" and obj.parent is None and not obj.name.startswith("ACTION_") and obj.name not in ("Floor","Back wall","Left wall","Right wall","Door frame","Dark doorway"):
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
