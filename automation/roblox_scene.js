// Story-driven scenes using the supplied original Roblox-style Three.js rig.
// All five beats share one continuous set so the camera never looks through a
// closed room wall. Beat-specific props, character acting and camera framing change.
const story = SPEC.story || {};
const duration = Math.max(1, DUR || 60);
const palette = SPEC.palette || ['#d7e9ef','#b9d8e5','#d8c8ed','#e6d5bd','#c7e0d1'];
const stage = makeStage({
  sky: '#b8d5e8',
  sunFrom: [-8, 22, 17],
  sun: 1.8,
  hemi: 1.25,
  ground: '#c9b79e',
  glow: .38
});
const { scene, camera } = stage;

// One open, continuous room: the back wall is behind every story prop.
makeRoom(scene, {
  w: 20, d: 40, h: 12.5, back: -22,
  wall: '#d7e9ef', ceiling: '#eee8dc',
  floor: '#dca873', lamps: 2
});

const hero = makeKid({
  shirt: SPEC.heroColor || '#2878e8',
  hoodie: true, pants: '#34445f', shoes: '#f5f2e9',
  hair: ['curly', '#4b2d22'],
  pack: '#f0a43a',
  face: { freckles: true }
});
scene.add(hero.root);

const friend = makeKid({
  shirt: '#e65d85', pants: '#51416c', shoes: '#fff2d6',
  hair: ['bob', '#2a1b19'], face: { blush: true }
});
scene.add(friend.root);

// Each beat has its own story-relevant prop set. Only one set is shown at a time.
const propKinds = SPEC.propKinds || ['door','clock','books','box','window'];
const propSets = [];
for (let i = 0; i < 5; i++) {
  const holder = group(scene);
  const kind = propKinds[i] || 'door';
  const z = -7.5;
  if (kind === 'door') PROPS.door(holder, 4.8, z);
  else if (kind === 'clock') PROPS.clock(holder, -4.7, 7.4, z, 8, 42);
  else if (kind === 'archive') PROPS.shelf(holder, 4.8, z + 1.8, -90, 5);
  else if (kind === 'camera') PROPS.window(holder, -4.8, 6.4, z + 1.6, 90);
  else if (kind === 'box') PROPS.bigDesk(holder, 1.6, z + 2.0);
  else PROPS.books(holder, -3.8, 0.8, z);
  // A glowing clue marker changes colour with the beat.
  const marker = group(holder, 0, 0, 0);
  add(marker, block(1.05, 1.05, .28, { r: .16, n: 5 }),
      glowing(i === 3 ? '#ffc65a' : '#83cfff', 1.05),
      -1.6, 1.35, -4.6);
  add(marker, block(.14, 1.25, .14, { r: .05 }),
      plastic(palette[i % palette.length]), -1.6, .18, -4.6);
  propSets.push(holder);
}

function beatAt(t) {
  return Math.max(0, Math.min(4, Math.floor(Math.max(0, t) / duration * 5)));
}
function renderAt(t) {
  const safeT = Math.max(0, Math.min(duration, Number(t) || 0));
  const i = beatAt(safeT);
  const local = Math.max(0, Math.min(1, (safeT - duration * i / 5) / (duration / 5)));
  const walk = safeT * 8.2;

  let p;
  if (i === 0) {
    p = { ...POSES.run(walk), x: lerp(-1.5, -.2, easeOut(local)), y: 0,
      z: 2.7, yaw: 0, face: local < .65 ? 'focus' : 'shock' };
  } else if (i === 1) {
    p = { ...mix(POSES.crouch(), POSES.panic(safeT), smooth(.1, .45, local)),
      x: -.35, y: 0, z: 2.7, yaw: -12, face: local < .5 ? 'shock' : 'scared' };
  } else if (i === 2) {
    p = { ...mix(POSES.crouch(), POSES.point(safeT), smooth(.05, .6, local)),
      x: -.15, y: 0, z: 2.7, yaw: 8, face: 'focus' };
  } else if (i === 3) {
    p = { ...mix(POSES.run(walk), POSES.leap(local), smooth(.35, .8, local)),
      x: lerp(-1.1, 1.0, local),
      y: local > .35 ? Math.sin((local - .35) / .65 * Math.PI) * 1.15 : 0,
      z: 2.7, yaw: lerp(0, 22, local), face: 'shock' };
  } else {
    p = { ...mix(POSES.land(), POSES.cheer(safeT), smooth(.05, .42, local)),
      x: .35, y: 0, z: 2.7, yaw: 0, face: local < .5 ? 'worry' : 'happy' };
  }
  pose(hero, p);

  const showFriend = i === 1 || i === 3 || i === 4;
  friend.root.visible = showFriend;
  if (showFriend) {
    pose(friend, {
      ...(i === 3 ? POSES.yell(safeT) : POSES.stand(safeT)),
      x: 2.35, y: 0, z: .3, yaw: -24,
      face: i === 3 ? 'scared' : 'shock'
    });
  }

  for (let j = 0; j < propSets.length; j++) propSets[j].visible = j === i;

  // Keep the action in frame; subtle reframing distinguishes each story beat.
  camera.position.set(i === 2 ? .65 : i === 3 ? -.55 : 0,
    i === 3 ? 7.0 : 7.6,
    i === 1 ? 14.8 : i === 4 ? 13.2 : 13.8);
  camera.lookAt(i === 2 ? -.15 : .2, 3.0, -2.4);
  camera.rotateZ(Math.sin(safeT * 1.25) * .006);
  camera.updateMatrixWorld();
  stage.render();
}

window.addEventListener('hf-seek', (event) => {
  const time = event && event.detail ? event.detail.time : 0;
  renderAt(time);
});
renderAt(window.__hfThreeTime || 0);
