// Story-specific environments and character acting on the supplied Roblox-style Three.js rig.
const story = SPEC.story || {};
const duration = Math.max(1, DUR || 60);
const place = String(story.location || "").toLowerCase();
const kind = SPEC.locationType || "interior";
const palette = SPEC.palette || ["#d7e9ef","#b9d8e5","#d8c8ed","#e6d5bd","#c7e0d1"];
const stage = makeStage({
  sky: kind === "outdoor" ? "#8fc9ef" : kind === "underwater" ? "#164b70" : "#b8c5d5",
  sunFrom: [-8, 22, 17], sun: kind === "underwater" ? .75 : 1.8,
  hemi: kind === "underwater" ? 1.65 : 1.25,
  ground: kind === "outdoor" ? "#82a86b" : "#c9b79e", glow: .38
});
const { scene, camera } = stage;
const hero = makeKid({shirt:SPEC.heroColor || "#2878e8",hoodie:true,pants:"#34445f",shoes:"#f5f2e9",hair:["curly","#4b2d22"],pack:"#f0a43a",face:{freckles:true}});
scene.add(hero.root);
const friend = makeKid({shirt:"#e65d85",pants:"#51416c",shoes:"#fff2d6",hair:["bob","#2a1b19"],face:{blush:true}});
scene.add(friend.root);

function box(parent,w,h,d,color,x,y,z,opacity=1){
  const material = opacity < 1 ? new THREE.MeshStandardMaterial({color,transparent:true,opacity,roughness:.22,metalness:.08}) : plastic(color);
  return add(parent,block(w,h,d,{r:.08}),material,x,y,z);
}
function makeEnvironment(i){
  const holder=group(scene);
  const beat=story.visual_beats?.[i] || {};
  const words=(String(beat.visual_prompt||"")+" "+String(beat.narration||"")).toLowerCase();
  const outdoor=kind==="outdoor";
  if(outdoor){
    makeStreet(holder,{road:kind==="outdoor" && /village|street|shopping|motel|hotel|amusement|park/.test(place)?12:7,length:100});
    if(/forest|pine|village|research station/.test(place)){
      for(let z=-25;z<=20;z+=7){PROPS.tree(holder,-11+(z%3),z,1.35);PROPS.tree(holder,11-(z%2),z+2,1.5);}
      for(let z=-18;z<=18;z+=9){PROPS.bush(holder,-6,z,.9);PROPS.bush(holder,6,z+3,1);}
    } else if(/desert|motel/.test(place)){
      for(let z=-18;z<=18;z+=12){PROPS.bush(holder,-12,z,.65,"#a9a05b");PROPS.bush(holder,12,z+4,.7,"#a9a05b");}
      PROPS.house(holder,-9,-18,0,"#d7b16b","#8b4937");
      PROPS.house(holder,9,-25,0,"#e4c28a","#8b4937");
    } else if(/amusement|park/.test(place)){
      PROPS.bunting(holder,-9,9,10,-10,18);
      const wheel=group(holder,0,0,-18);
      add(wheel,new THREE.TorusGeometry(5,.22,10,64),plastic("#e65d85"),0,9,0,Math.PI/2);
      for(let a=0;a<Math.PI*2;a+=Math.PI/4){
        add(wheel,block(.16,10,.16,{r:.04}),"#f3d16b",Math.cos(a)*5,9+Math.sin(a)*5,0,0,0,-a*180/Math.PI);
      }
    } else if(/cliff|lighthouse|coast|waves/.test(place)){
      for(let z=-22;z<=18;z+=8){box(holder,8,1,1.5,"#276b86",-13,1,z);box(holder,8,1,1.5,"#276b86",13,1,z+2);}
      PROPS.house(holder,0,-25,0,"#e9dfc7","#bd5542");
    } else {
      PROPS.house(holder,-10,-20,0,"#e6c58b","#8c3b3b");
      PROPS.house(holder,10,-28,0,"#c7d8e8","#52617d");
      for(let z=-15;z<20;z+=12){PROPS.tree(holder,-9,z,.8);PROPS.tree(holder,9,z+4,.8);}
    }
    for(let x=-15;x<=15;x+=10) PROPS.cloud(holder,x,17,-28+(x%2)*4,.9);
  } else {
    let wall="#d7e9ef", floor="#dca873", ceiling="#eee8dc";
    if(kind==="underwater"){wall="#174e70";floor="#246b83";ceiling="#153c59";}
    else if(/hospital|laboratory|research|radio station/.test(place)){wall="#c8d9dc";floor="#9caeb2";ceiling="#edf2ed";}
    else if(/archive|museum|library/.test(place)){wall="#b99b78";floor="#70533f";ceiling="#e1d3bd";}
    else if(/ship|train|car park|drain/.test(place)){wall="#647784";floor="#59636c";ceiling="#9baab0";}
    else if(/snow|ice/.test(place)){wall="#d9e7ef";floor="#a6c5d6";ceiling="#f2f6fa";}
    else if(/desert|motel/.test(place)){wall="#dfbd91";floor="#bd8c5d";}
    makeRoom(holder,{w:22,d:42,h:13,back:-23,wall,ceiling,floor,lamps:2});
    if(kind==="underwater"){
      for(let x=-7;x<=7;x+=7){
        box(holder,5.2,5.2,.55,"#9be3f2",x,5.2,-17,.2);
        box(holder,4.7,4.7,.12,"#4bbbd5",x,5.2,-16.65,.42);
        for(let b=0;b<3;b++) add(holder,ball(.22+b*.06),glowing(["#ffc65a","#f18db4","#8be2c7"][b],1),x-1.2+b*1.1,2.4+b*.7,-16.35);
      }
    } else if(/observatory/.test(place)){
      const dome=group(holder,0,0,-19);
      add(dome,new THREE.TorusGeometry(7,.35,12,64,Math.PI),plastic("#788b9d"),0,10,0,Math.PI/2);
      box(dome,1,8,1,"#596b7d",0,5,0);
      add(dome,new THREE.TorusGeometry(1.7,.16,10,32),plastic("#d9e7ef"),0,9,0,Math.PI/2);
    } else if(/lighthouse/.test(place)){
      for(let y=2;y<12;y+=3) box(holder,5,.25,5,"#e6d5bd",0,y,-18);
      box(holder,4,3,4,"#e6d5bd",0,12,-18);
      const beacon=new THREE.PointLight("#ffe7a0",24,18); beacon.position.set(0,11,-18); holder.add(beacon);
    } else if(/archive|museum|library/.test(place)){
      PROPS.shelf(holder,-6,-17,0,6); PROPS.shelf(holder,6,-17,0,6);
      PROPS.poster(holder,0,7,-22,0,(c)=>{c.fillStyle="#f4e7ca";c.fillRect(0,0,256,320);c.fillStyle="#6a4934";c.font="bold 34px sans-serif";c.fillText("ARCHIVE",28,160);});
    } else if(/hospital|laboratory|research/.test(place)){
      for(let x=-7;x<=7;x+=7){box(holder,4.8,3.8,.22,"#edf5f5",x,4,-18);box(holder,4.2,3.1,.08,"#9dcbd2",x,4,-17.85,.35);}
      PROPS.desk(holder,0,-12,0,{paper:true});
    } else if(/ship|train|car park|drain/.test(place)){
      for(let x=-8;x<=8;x+=8){box(holder,5,4,5,"#536b7b",x,2,-17);box(holder,5,.22,5,"#a8b7bd",x,4.1,-17);}
      for(let z=-18;z<10;z+=9) box(holder,20,.12,.12,"#f0c65e",0,.08,z);
    } else if(/greenhouse|botanical/.test(place)){
      for(let x=-8;x<=8;x+=4){box(holder,.18,12,.18,"#789b82",x,6,-18);box(holder,3.8,.15,.15,"#789b82",x,11.8,-18);}
      for(let x=-7;x<=7;x+=4){PROPS.tree(holder,x,-15,.6,"#52a85a");PROPS.bush(holder,x+1,-9,.9,"#3d9b61");}
    } else if(/cinema/.test(place)){
      box(holder,14,8,.35,"#191b2b",0,7,-20);
      box(holder,12,6,.12,"#e7d9b9",0,7,-19.75);
      for(let z=-5;z<10;z+=4)for(let x=-6;x<=6;x+=3)PROPS.chair(holder,x,z,0,"#8d263e");
    } else {
      PROPS.door(holder,0,-19);
      PROPS.poster(holder,-7,7,-22,0,(c)=>{c.fillStyle="#e9e2d4";c.fillRect(0,0,256,320);c.fillStyle="#354d62";c.font="bold 28px sans-serif";c.fillText(place.slice(0,18).toUpperCase(),15,160);});
    }
  }
  // Beat-specific objects make each location visually tell the current story beat.
  const clues=SPEC.sceneProps?.[i] || "clue";
  if(/clock|time|countdown/.test(words+" "+clues)) PROPS.clock(holder,-4.8,8,-14,11,57);
  if(/key|box|ticket|envelope|badge|recorder|cassette|compass|photograph|map/.test(words+" "+clues)){
    const c=group(holder,2,0,-10);
    box(c,2.1,.35,1.5,"#a66a3c",0,1.4,0);
    box(c,1.8,.12,1.2,"#e8c879",0,1.65,0);
    add(c,ball(.24),glowing("#ffd36a",1.3),.45,2,0);
  }
  if(/camera|reflection|mirror|monitor|screen|footage/.test(words)) {
    box(holder,2.7,2,.25,"#252b37",4,5,-15);
    box(holder,2.35,1.65,.08,"#5ba9d5",4,5,-14.82,.9);
  }
  if(/door|exit|locked|room/.test(words)) PROPS.door(holder,7,-16);
  if(/book|file|record|log|paper|document|drawing/.test(words)) PROPS.books(holder,-4,2,-11);
  return holder;
}
const environments=[0,1,2,3,4].map(makeEnvironment);
function beatAt(t){return Math.max(0,Math.min(4,Math.floor(Math.max(0,t)/duration*5)));}
function renderAt(t){
  const safeT=Math.max(0,Math.min(duration,Number(t)||0));
  const i=beatAt(safeT),local=Math.max(0,Math.min(1,(safeT-duration*i/5)/(duration/5)));
  const walk=safeT*8.2;
  environments.forEach((g,j)=>g.visible=j===i);
  let p;
  if(i===0)p={...POSES.run(walk),x:lerp(-1.5,-.2,easeOut(local)),y:0,z:2.7,yaw:0,face:local<.65?"focus":"shock"};
  else if(i===1)p={...mix(POSES.crouch(),POSES.panic(safeT),smooth(.1,.45,local)),x:-.35,y:0,z:2.7,yaw:-12,face:local<.5?"shock":"scared"};
  else if(i===2)p={...mix(POSES.crouch(),POSES.point(safeT),smooth(.05,.6,local)),x:-.15,y:0,z:2.7,yaw:8,face:"focus"};
  else if(i===3)p={...mix(POSES.run(walk),POSES.leap(local),smooth(.35,.8,local)),x:lerp(-1.1,1,local),y:local>.35?Math.sin((local-.35)/.65*Math.PI)*1.15:0,z:2.7,yaw:lerp(0,22,local),face:"shock"};
  else p={...mix(POSES.land(),POSES.cheer(safeT),smooth(.05,.42,local)),x:.35,y:0,z:2.7,yaw:0,face:local<.5?"worry":"happy"};
  pose(hero,p);
  const showFriend=i===1||i===3||i===4;
  friend.root.visible=showFriend;
  if(showFriend)pose(friend,{...(i===3?POSES.yell(safeT):POSES.stand(safeT)),x:2.35,y:0,z:.3,yaw:-24,face:i===3?"scared":"shock"});
  camera.position.set(i===2?.65:i===3?-.55:0,i===3?7:7.6,i===1?14.8:i===4?13.2:13.8);
  camera.lookAt(i===2?-.15:.2,3,-2.4);
  camera.rotateZ(Math.sin(safeT*1.25)*.006);
  camera.updateMatrixWorld();stage.render();
}
window.addEventListener("hf-seek",e=>renderAt(e?.detail?.time||0));
renderAt(window.__hfThreeTime||0);
