import * as THREE from "three";

export type StorySetSpec = {
  id: string;
  environment: string;
  indoor: boolean;
  location: string;
  scene: string;
  narration: string;
  prompt: string;
};

const material = (color: string, roughness = 0.78, metalness = 0) =>
  new THREE.MeshStandardMaterial({ color, roughness, metalness });
const glass = (color = "#69d5ed") =>
  new THREE.MeshStandardMaterial({ color, roughness: 0.12, metalness: 0.12, transparent: true, opacity: 0.23, side: THREE.DoubleSide });
const box = (g: THREE.Group, x: number, y: number, z: number, w: number, h: number, d: number, m: THREE.Material, bevel = false) => {
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
  mesh.position.set(x, y, z); mesh.castShadow = true; mesh.receiveShadow = true; g.add(mesh); return mesh;
};
const sphere = (g: THREE.Group, x: number, y: number, z: number, sx: number, sy: number, sz: number, m: THREE.Material) => {
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(1, 16, 12), m);
  mesh.position.set(x, y, z); mesh.scale.set(sx, sy, sz); mesh.castShadow = true; mesh.receiveShadow = true; g.add(mesh); return mesh;
};
const cylinder = (g: THREE.Group, x: number, y: number, z: number, r1: number, r2: number, h: number, m: THREE.Material) => {
  const mesh = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, h, 16), m);
  mesh.position.set(x, y, z); mesh.castShadow = true; mesh.receiveShadow = true; g.add(mesh); return mesh;
};
function model(g: THREE.Group, lib: any, name: string, x: number, y: number, z: number, opts: any = {}) {
  const m = lib.model(name, opts); m.position.set(x, y, z); g.add(m); return m;
}
function fish(g: THREE.Group, x: number, y: number, z: number, color: string, scale = 1) {
  const body = sphere(g, x, y, z, .8 * scale, .42 * scale, .28 * scale, material(color, .36, .12));
  const tail = new THREE.Mesh(new THREE.ConeGeometry(.34 * scale, .62 * scale, 3), material(color, .4));
  tail.position.set(x - .83 * scale, y, z); tail.rotation.z = Math.PI / 2; g.add(tail);
  sphere(g, x + .28 * scale, y + .09 * scale, z + .24 * scale, .07 * scale, .07 * scale, .045 * scale, material("#ffffff"));
  return body;
}
function addClue(g: THREE.Group, text: string, lib: any) {
  const t = text.toLowerCase();
  const base = box(g, 0, .72, -2.6, 3.2, .22, 1.65, material("#303944", .48, .3));
  base.userData.noCollide = true;
  if (/record|cassette|tape|audio|voice|sound/.test(t)) {
    box(g, 0, 1.02, -2.6, 1.25, .24, .82, material("#202a36", .42, .25));
    cylinder(g, -.34, 1.16, -2.6, .18, .18, .06, material("#e7e9ed", .3, .65)).rotation.x = Math.PI / 2;
    cylinder(g, .34, 1.16, -2.6, .18, .18, .06, material("#e7e9ed", .3, .65)).rotation.x = Math.PI / 2;
    sphere(g, .48, 1.19, -2.98, .055, .055, .055, material("#ff3d4f", .25, .1));
  } else if (/phone|message|call|text/.test(t)) {
    box(g, 0, 1.05, -2.6, .55, .9, .12, material("#151b24", .25, .5));
    box(g, 0, 1.07, -2.52, .45, .68, .025, material("#4bc8e8", .25, .15));
  } else if (/key|unlock|locked/.test(t)) {
    cylinder(g, -.38, 1.04, -2.6, .23, .23, .07, material("#e8b94f", .22, .82)).rotation.x = Math.PI / 2;
    box(g, .18, 1.03, -2.6, .95, .09, .11, material("#e8b94f", .22, .82));
    box(g, .58, .92, -2.6, .12, .2, .11, material("#e8b94f", .22, .82));
  } else if (/clock|time|minute|hour/.test(t)) {
    cylinder(g, 0, 1.12, -2.6, .48, .48, .08, material("#e8e4d8", .4));
    box(g, 0, 1.42, -2.6, .035, .34, .05, material("#242b35"));
    box(g, .14, 1.28, -2.6, .28, .035, .05, material("#242b35"));
  } else if (/photo|picture|portrait|image/.test(t)) {
    box(g, 0, 1.28, -2.6, .9, .72, .12, material("#7b573b", .55));
    box(g, 0, 1.28, -2.52, .72, .54, .025, material("#b9d8e3", .5));
    sphere(g, -.12, 1.3, -2.48, .13, .17, .03, material("#d4a47d"));
  } else if (/letter|note|envelope|paper|ticket|map|document|file/.test(t)) {
    box(g, 0, 1.02, -2.6, 1.1, .055, .78, material("#e9dfc5", .9));
    for (let i = 0; i < 3; i++) box(g, -.1, 1.055, -2.83 + i * .2, .62, .012, .018, material("#66717b"));
  } else if (/mirror|reflection/.test(t)) {
    box(g, 0, 1.35, -2.6, 1.1, 1.4, .12, material("#657f91", .08, .85));
    box(g, 0, 1.35, -2.52, .9, 1.2, .025, glass("#b6e3f0"));
  } else if (/box|crate|package|container/.test(t)) {
    box(g, 0, 1.2, -2.6, .9, .8, .8, material("#9a7048", .9));
    box(g, 0, 1.62, -2.6, .95, .07, .85, material("#c89a5f", .8));
  } else {
    box(g, 0, 1.02, -2.6, .95, .16, .7, material("#d3d9dc", .55, .22));
    sphere(g, .28, 1.17, -2.55, .09, .09, .09, material("#ffba42", .25, .2));
  }
  if (/signal|radio|transmitter|frequency|static|beacon/.test(t)) {\n    box(g, -.2, 1.12, -2.6, 1.25, .48, .85, material("#202b38", .32, .5));\n    cylinder(g, .45, 1.65, -2.6, .045, .045, .9, material("#c8d6df", .25, .7));\n    sphere(g, -.45, 1.38, -2.95, .09, .09, .09, material("#ff3f54", .2, .2));\n  }\n  if (/flashlight|torch|beam|light/.test(t)) {
    cylinder(g, 1.1, 1.08, -2.5, .12, .17, .72, material("#333c4b", .32, .7)).rotation.z = Math.PI / 2;
    sphere(g, 1.48, 1.08, -2.5, .15, .15, .15, material("#fff0b0", .22, .1)).userData.noCollide = true;
  }
  if (/alarm|warning|emergency|red light/.test(t)) {
    cylinder(g, -1.1, 1.24, -2.6, .18, .18, .32, material("#c51f32", .2, .25));
    const glow = new THREE.PointLight("#ff3344", 3.5, 8); glow.position.set(-1.1, 1.7, -2.6); g.add(glow);
  }
  if (/door|exit|entrance|gate/.test(t)) {
    box(g, 0, 4.1, -14.5, 3.5, 7.8, .42, material("#634a3c", .72));
    box(g, 1.12, 3.9, -14.2, .12, .12, .12, material("#e6bc62", .22, .8));
  }
  if (/glass|shatter|broken|crack/.test(t)) {
    for (let i = 0; i < 7; i++) {
      const shard = new THREE.Mesh(new THREE.ConeGeometry(.18 + i * .015, .42 + i * .025, 3), glass("#a8dbe5"));
      shard.position.set(-2.2 + i * .65, .25 + (i % 2) * .1, -1.8 + (i % 3) * .32); shard.rotation.z = .5 + i * .22; g.add(shard);
    }
  }
}
function buildSet(root: THREE.Group, lib: any, origin: THREE.Vector3, spec: StorySetSpec) {
  const g = new THREE.Group(); g.name = "StorySet_" + spec.id; g.position.copy(origin); g.userData.noCollide = true; root.add(g);
  const env = spec.environment;
  const indoor = spec.indoor;
  const floorColor: Record<string, string> = {
    aquarium: "#123e55", forest: "#526c3c", laboratory: "#303b4b", hospital: "#9db4b7",
    archive: "#594331", school: "#88775e", space: "#171e35", observatory: "#263449", cinema: "#241b2b", amusement: "#4b394b", ship: "#34434d",
    warehouse: "#5b5147", desert: "#c5a16b", city: "#555d66", castle: "#635a52", generic: "#4b5360"
  };
  box(g, 0, -.18, -1, 54, .36, 48, material(floorColor[env] || floorColor.generic, .9));
  if (indoor) {
    box(g, 0, 6, -17.5, 54, 12, .45, material(env === "space" ? "#202944" : "#59616a", .78));
    box(g, -26.5, 4.8, -1, .45, 9.6, 33, material("#424b56", .82));
    box(g, 26.5, 4.8, -1, .45, 9.6, 33, material("#424b56", .82));
    for (let i = 0; i < 5; i++) {
      box(g, -18 + i * 9, 10.1, -17.1, 2.8, .13, .35, material(env === "space" ? "#47d7ff" : "#f2dfb6", .25, .25));
    }
  }
  const addTree = (x: number, z: number, tall = false) => {
    model(g, lib, tall ? "treeLarge" : "treeSmall", x, 0, z, { height: tall ? 10 : 5 });
  };
  const desk = (x: number, z: number) => {
    model(g, lib, "desk", x, 0, z, { scale: 5.2 });
    model(g, lib, "monitor", x, 2.1, z - .4, { scale: 4.5 });
    model(g, lib, "chair", x, 0, z + 2.2, { scale: 5.0 });
  };
  if (env === "aquarium") {
    for (const x of [-14, 14]) {
      box(g, x, 4.2, -9, 10, 8.2, .45, material("#16354a", .4, .25));
      box(g, x, 4.2, -8.7, 9.5, 7.7, .14, glass("#52cce8"));
      box(g, x, .5, -8.5, 9.3, .35, 1.1, material("#183b4e", .35, .2));
      fish(g, x - 2, 4.4, -8.2, "#f6b84a", .85); fish(g, x + 1.5, 5.4, -8.1, "#f36e69", .72);
      for (let b = 0; b < 8; b++) sphere(g, x - 3 + b * .8, 1.5 + (b % 4) * .6, -8.1, .07, .07, .07, glass("#b9f4ff"));
      for (let c = 0; c < 4; c++) cylinder(g, x - 3 + c * 1.8, 1.1, -7.9, .28, .06, 1.5, material(c % 2 ? "#c86b56" : "#5c9e8a"));
    }
    box(g, 0, 7.4, -16.9, 14, .25, .3, material("#4ce0ff", .2, .2));
    const glow = new THREE.PointLight("#1b9cc9", 38, 42); glow.position.set(0, 8, -5); g.add(glow);
  } else if (env === "forest") {
    for (const [x, z, tall] of [[-19,-13,true],[-12,-18,true],[13,-16,true],[20,-8,true],[-20,8,true],[18,10,true],[-10,16,false],[10,17,false]] as any) addTree(x, z, tall);
    for (let i = 0; i < 12; i++) sphere(g, -17 + (i * 3.1) % 35, .35, -14 + (i * 5.7) % 29, .9, .55, .8, material(i % 2 ? "#536e3d" : "#718a4b"));
    const mist = new THREE.PointLight("#9ac8a4", 18, 38); mist.position.set(0, 6, -7); g.add(mist);
  } else if (env === "laboratory" || env === "hospital" || env === "school" || env === "archive" || env === "generic") {
    if (env === "hospital") {
      model(g, lib, "bed", -9, 0, -7, { scale: 5.5 });
      model(g, lib, "monitor", -7, 2.8, -10, { scale: 4.5 });
      model(g, lib, "chair", 11, 0, -6, { scale: 5 });
      for (let i = 0; i < 3; i++) box(g, 8 + i * 2.2, 4.3, -16.9, .08, 7, .08, material("#d9e3e3"));
    } else if (env === "archive") {
      for (const x of [-18, -9, 9, 18]) model(g, lib, "bookcase", x, 0, -13, { scale: 5.3 });
      model(g, lib, "books", -15, 5, -12, { scale: 4.7 }); desk(0, -5);
    } else if (env === "school") {
      box(g, 0, 4.6, -16.9, 13, 4.5, .22, material("#1c3e3a"));
      for (const x of [-13, -5, 5, 13]) { desk(x, -6); desk(x, 3); }
    } else {
      desk(-11, -7); desk(11, -7); desk(0, 3);
      for (const x of [-20, 20]) box(g, x, 4.4, -16.9, 2.2, 6.8, .18, material("#43536a", .35, .4));
    }
    const fill = new THREE.PointLight(env === "hospital" ? "#d9f3ff" : "#c5e7ff", 24, 35); fill.position.set(0, 8, -3); g.add(fill);
  } else if (env === "space") {
    for (let i = 0; i < 8; i++) {
      box(g, -19 + i * 5.4, 3.2, -16.9, 3.2, 3.2, .18, material(i % 2 ? "#263b5d" : "#26304b", .28, .6));
      box(g, -19 + i * 5.4, 3.2, -16.75, 2.5, 2.5, .035, material(i % 2 ? "#1c7d9d" : "#6b4c91", .25, .35));
    }
    for (let i = 0; i < 14; i++) sphere(g, -24 + (i * 13 % 49), 7 + (i % 4) * 1.7, -17.8, .09, .09, .09, material("#e7f6ff", .2, .2));
    desk(-11, -4); desk(11, -4);
    const blue = new THREE.PointLight("#4bc8ff", 35, 48); blue.position.set(0, 6, -4); g.add(blue);
  } else if (env === "amusement") {
    const wheelMat = material("#9aa9b9", .32, .7);
    const wheel = new THREE.Mesh(new THREE.TorusGeometry(9, .28, 12, 64), wheelMat);
    wheel.position.set(0, 10, -14); g.add(wheel);
    cylinder(g, 0, 4.7, -14, .22, .22, 9.4, wheelMat);
    for (let i = 0; i < 8; i++) {
      const a = i * Math.PI / 4;
      const spoke = cylinder(g, Math.cos(a) * 4.5, 10 + Math.sin(a) * 4.5, -14, .095, .095, 9, wheelMat);
      spoke.rotation.z = -a;
      const colors = ["#d94c64", "#e7b54e", "#4b9fc5", "#7dba79"];
      box(g, Math.cos(a) * 9, 10 + Math.sin(a) * 9 - .8, -14, 1.45, 1.35, 1.25, material(colors[i % colors.length], .55));
      sphere(g, Math.cos(a) * 9, 10 + Math.sin(a) * 9 + .05, -13.3, .11, .11, .11, material("#f5e8b6"));
    }
    const coasterPath = new THREE.CatmullRomCurve3([
      new THREE.Vector3(-22, 2.2, -4), new THREE.Vector3(-17, 7.5, -7),
      new THREE.Vector3(-10, 11.5, -8), new THREE.Vector3(-3, 5, -7),
      new THREE.Vector3(5, 3.2, -6), new THREE.Vector3(13, 9, -8),
      new THREE.Vector3(21, 2.2, -5)
    ]);
    const track = new THREE.Mesh(new THREE.TubeGeometry(coasterPath, 80, .22, 8, false), material("#c94b55", .35, .6));
    g.add(track);
    for (let i = 0; i < 9; i++) {
      const p = coasterPath.getPoint(i / 8);
      cylinder(g, p.x, p.y / 2, p.z, .12, .12, p.y, material("#68747d", .45, .6));
    }
    box(g, -17, 2.4, 3, 5.2, 4.8, 3.6, material("#8a3949", .65));
    box(g, -17, 5, 3, 5.7, .35, 4.1, material("#d6b66e", .45, .45));
    box(g, -17, 2.8, 1.12, 2.4, 1.5, .12, glass("#8dd6e8"));
    for (let i = 0; i < 6; i++) {
      const pole = cylinder(g, -24 + i * 9.5, 4.2, 13, .12, .12, 8.4, material("#3f4b59", .4, .55));
      const lamp = new THREE.PointLight(i % 2 ? "#e5a84c" : "#62b8db", 4, 13);
      lamp.position.set(-24 + i * 9.5, 8.4, 13); g.add(lamp);
    }
    for (let i = 0; i < 8; i++) {
      box(g, -22 + i * 6.2, .9, 17, 4.2, 1.8, .25, material("#424b56", .65));
      box(g, -22 + i * 6.2, 2.05, 17, 4.2, .18, .3, material(i % 2 ? "#c65b61" : "#d4b86e", .5));
    }
    const parkGlow = new THREE.PointLight("#b94c75", 18, 38); parkGlow.position.set(0, 9, -5); g.add(parkGlow);
  } else if (env === "observatory") {
    const domeMat = new THREE.MeshStandardMaterial({ color: "#41556e", roughness: .25, metalness: .35, transparent: true, opacity: .2, side: THREE.DoubleSide });
    const dome = new THREE.Mesh(new THREE.SphereGeometry(22, 32, 18, 0, Math.PI * 2, 0, Math.PI / 2), domeMat);
    dome.position.set(0, 0, -8); g.add(dome);
    cylinder(g, 0, 4.5, -8, 21.8, 21.8, .28, material("#8799a9", .25, .75));
    for (let i = 0; i < 32; i++) {
      const a = i * 2.399, x = Math.cos(a) * (5 + (i % 5) * 2.4), z = -8 + Math.sin(a) * (5 + (i % 5) * 2.4);
      sphere(g, x, 7 + (i % 4) * 1.5, z, .055 + (i % 3) * .025, .055 + (i % 3) * .025, .055, material("#e8f4ff", .18, .2));
    }
    const scope = cylinder(g, -10, 4.1, -3, .48, .62, 5.2, material("#65788d", .24, .72));
    scope.rotation.x = Math.PI / 2.6; scope.rotation.z = -.16;
    cylinder(g, -10, 1.45, -3, .12, .12, 2.8, material("#8998a7", .3, .7));
    for (const x of [-11.2, -8.8]) {
      const leg = cylinder(g, x, .85, -3, .075, .075, 2.1, material("#8798a7", .3, .7));
      leg.rotation.z = x < -10 ? -.35 : .35;
    }
    box(g, 0, 7.6, -16.9, 15, .16, .2, material("#b9d8f4", .2, .4));
    for (const x of [-18, 18]) sphere(g, x, 1.2, -12, 4, 2.6, 3.2, material("#303d4e", .95));
    desk(10, -5);
    const starGlow = new THREE.PointLight("#9cc9ff", 28, 42); starGlow.position.set(0, 9, -6); g.add(starGlow);
  } else if (env === "cinema") {
    box(g, 0, 6.1, -16.9, 24, 12, .22, material("#10141e", .5));
    box(g, 0, 6.1, -16.72, 21, 9.2, .035, material("#d7e2ee", .75));
    for (let row = 0; row < 3; row++) {
      for (let col = 0; col < 7; col++) {
        const x = -17 + col * 5.6, z = 9 - row * 5.5;
        box(g, x, 1.25, z, 2.6, 1.25, 1.7, material("#7b263e", .7));
        box(g, x, 2.25, z + .55, 2.6, 1.5, .48, material("#9a3451", .68));
        box(g, x, .65, z - .25, .22, .9, .22, material("#393b45", .4, .45));
      }
    }
    box(g, 0, 1.6, 14, 3.8, 2.1, 2.6, material("#343b49", .35, .5));
    box(g, 0, 2.8, 14, 1.8, .12, 1.1, material("#b9d4e7", .25, .4));
    const projector = new THREE.SpotLight("#d8eaff", 95, 55, Math.PI / 9, .4, 1.2);
    projector.position.set(0, 4.2, 13); projector.target.position.set(0, 6, -16); g.add(projector, projector.target);
    const aisle = new THREE.PointLight("#d34d69", 9, 28); aisle.position.set(0, 1.2, 4); g.add(aisle);
  } else if (env === "ship") {
    for (const x of [-20, -10, 0, 10, 20]) {
      cylinder(g, x, 2.8, -14, .12, .12, 5.6, material("#a6b1b8", .35, .75));
      box(g, x, 5.5, -14, 1.8, .12, .12, material("#b6c0c5", .35, .75));
    }
    for (let i = 0; i < 4; i++) box(g, -16 + i * 10, 4.8, -17, 5, 2.7, .2, glass("#7ab9cf"));
    box(g, 0, .35, -1, 40, .15, 22, material("#44535d", .5, .6));
  } else if (env === "warehouse" || env === "castle") {
    for (const x of [-18, -10, 10, 18]) {
      box(g, x, 3.2, -12, 3.4, 6.4, 3.4, material(env === "castle" ? "#77716a" : "#9b7955"));
      box(g, x, 6.5, -12, 3.8, .18, 3.8, material("#403f42", .7));
    }
    if (env === "castle") {
      for (const x of [-20, -10, 0, 10, 20]) box(g, x, 8.2, -17, 1.2, 8, 1.2, material("#77716a"));
    }
  } else if (env === "desert") {
    for (let i = 0; i < 9; i++) sphere(g, -22 + i * 5.5, -1, -18 - (i % 3) * 4, 4.2, 2.1, 3.4, material(i % 2 ? "#c99b5e" : "#d6b77c"));
    model(g, lib, "building-type-a", 0, 0, -13, { height: 12 });
    box(g, 0, 4.8, -6.1, 8, .4, .2, material("#d34d37"));
  } else {
    for (const x of [-18, 18]) model(g, lib, "building-type-b", x, 0, -14, { height: 17 });
    model(g, lib, "sedan", 10, 0, 5, { width: 5 });
    box(g, 0, 5.5, -17, 20, 11, .35, material("#58616c"));
  }
  const text = (spec.scene + " " + spec.narration + " " + spec.prompt).toLowerCase();
  addClue(g, text, lib);
  if (/plant|flower|garden|greenhouse/.test(text)) model(g, lib, "plant", 13, 0, -3, { scale: 5 });
  if (/book|diary|journal|archive|library|record/.test(text)) model(g, lib, "books", -13, 0, -5, { scale: 4.5 });
  if (/vehicle|car|drive|road|taxi/.test(text)) model(g, lib, "sedan", -13, 0, 7, { width: 4.6 });
  if (/computer|monitor|screen|terminal|camera/.test(text)) model(g, lib, "monitor", 12, 1.8, -2, { scale: 4.6 });
  if (/rain|storm|thunder|lightning/.test(text)) {
    const bolt = new THREE.PointLight("#7aaeff", 18, 28); bolt.position.set(-8, 8, -7); g.add(bolt);
  }
  return g;
}

export function buildStoryEnvironments(root: THREE.Group, lib: any, origin: THREE.Vector3, specs: StorySetSpec[]) {
  const groups: Record<string, THREE.Group> = {};
  const locations: Record<string, THREE.Vector3> = {};
  const indoor = new Set<string>();
  for (const spec of specs) {
    const g = buildSet(root, lib, origin, spec);
    g.visible = false;
    groups[spec.id] = g;
    locations[spec.id] = origin.clone();
    if (spec.indoor) indoor.add(spec.id);
  }
  return { groups, locations, indoor };
}
