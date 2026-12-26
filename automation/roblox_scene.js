// Dynamic scene built on the supplied original Roblox-style Three.js rig and renderer.
const stage = makeStage({ sky: '#8eb8dc', sun: 1.65, hemi: 1.25, ground: '#b7a58d', glow: .42 });
const { scene, camera } = stage;
const story = SPEC.story || {};
const duration = DUR;
const hero = makeKid({ shirt: SPEC.heroColor || '#2878e8', hoodie: true, pants: '#34445f', shoes: '#f5f2e9', hair: ['curly', '#4b2d22'], pack: '#f0a43a', face: { freckles: true } });
scene.add(hero.root);
const friend = makeKid({ shirt: '#e65d85', pants: '#51416c', shoes: '#fff2d6', hair: ['bob', '#2a1b19'], face: { blush: true } });
scene.add(friend.root);
const palette = SPEC.palette || ['#d7e9ef','#b9d8e5','#d8c8ed','#e6d5bd','#c7e0d1'];
const propKinds = SPEC.propKinds || ['door','clock','books','box','window'];
const propGroups = [];
for (let i=0;i<5;i++) {
  const z = -i*13;
  makeRoom(scene, { w: 20, d: 12, back: z-8, floor: '#dca873', wall: palette[i%palette.length], lamps: 2 });
  const g = group(scene,0,0,z);
  if (propKinds[i] === 'door') PROPS.door(scene, 4.8, z-7.8);
  if (propKinds[i] === 'clock') PROPS.clock(scene, -4.7, 7.4, z-7.8, 8, 42);
  if (propKinds[i] === 'archive') PROPS.shelf(scene, 4.8, z-5.8, -90, 5);
  if (propKinds[i] === 'camera') PROPS.window(scene, -4.8, 6.4, z-6.2, 90);
  if (propKinds[i] === 'box') PROPS.bigDesk(scene, 1.6, z-4.3);
  const col = palette[i%palette.length];
  add(g, block(1.25,1.25,.32,{r:.18,n:5}), glowing(i===3?'#ffc65a':'#83cfff', i===3?1.35:1.05), 1.55,1.25,-4.2);
  add(g, block(.18,1.75,.18,{r:.06,n:4}), plastic(col), 1.55,.15,-4.2);
  propGroups.push(g);
  for(let j=0;j<5;j++) add(scene,block(1.6,.08,1.6,{r:.05,n:2}),plastic(j%2?'#e7e2d9':'#c8d3d8'),-3.2+j*1.6,.06,z-2.2);
}
function beatAt(t){ return Math.min(4,Math.floor(clamp(t/duration)*5)); }
function renderAt(t){
  const i=beatAt(t), local=clamp((t-duration*i/5)/(duration/5)), z=-i*13;
  const walkPhase=t*8.2;
  let p;
  if(i===0) p={...POSES.run(walkPhase),x:lerp(-2.2,-.3,easeOut(local)),y:0,z:z+2.8-1.6*local,yaw:0,face:local<.65?'focus':'shock'};
  else if(i===1) p={...mix(POSES.crouch(),POSES.panic(t),smooth(.1,.45,local)),x:-.4,y:0,z:z+1.3,yaw:-12,face:local<.5?'shock':'scared'};
  else if(i===2) p={...mix(POSES.crouch(),POSES.point(t),smooth(.05,.6,local)),x:-.2,y:0,z:z+1.1,yaw:8,face:'focus'};
  else if(i===3) p={...mix(POSES.run(walkPhase),POSES.leap(local),smooth(.35,.8,local)),x:lerp(-1.3,1.2,local),y:local>.35?Math.sin((local-.35)/.65*Math.PI)*1.5:0,z:z+1.2,yaw:lerp(0,22,local),face:'shock'};
  else p={...mix(POSES.land(),POSES.cheer(t),smooth(.05,.42,local)),x:.5,y:0,z:z+1.2,yaw:180*smooth(.55,1,local),face:local<.5?'worry':'happy'};
  pose(hero,p);
  const showFriend=(i===1||i===3||i===4); friend.root.visible=showFriend;
  if(showFriend) pose(friend,{...(i===3?POSES.yell(t):POSES.stand(t)),x:2.4,y:0,z:z-1.3,yaw:-24,face:i===3?'scared':'shock'});
  for(let j=0;j<5;j++) propGroups[j].visible=(j===i);
  camera.position.set(i===2?.4:0,i===3?7.2:7.6,z+13.8-1.8*local);
  camera.lookAt(.2,3.0,z-2.4);
  camera.rotateZ(Math.sin(t*1.25)*.008);
  camera.updateMatrixWorld();
  stage.render();
}
window.addEventListener('hf-seek',(e)=>renderAt(e.detail.time));
renderAt(window.__hfThreeTime||0);
