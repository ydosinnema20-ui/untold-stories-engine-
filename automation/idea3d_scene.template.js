// Story-specific 3D set, animated actors and directed camera shots.
// Generated for every episode from output/story.json using idea-to-3d (MIT) + CC0 Kenney assets.
import { Assets } from './assets.js';
import { buildCity } from './city.js';
const STORY = __STORY_JSON__;
const TXT = (x) => String(x || '').toLowerCase();
const DUR = __DURATION__;
const T = DUR / 55;
const at = (v) => v * T;
export default {
  title: STORY.title || 'UNTOLD STORIES',
  config: { mood: 'night', duration: DUR, fog: [45, 150], camera: { radius: 25, height: 10, target: [0,2,0] } },
  async build({ scene, kit, cine, THREE }) {
    const assets = new Assets();
    const loc = TXT(STORY.location);
    const beats = (STORY.visual_beats || []).slice(0,5);
    const outside = /forest|village|street|park|motel|hotel|cliff|coast|desert|amusement|mountain|beach|road|town/.test(loc);
    const underwater = /aquarium|underwater|ocean|sea/.test(loc);
    let focusPoint = [0,2,-5];
    if (outside) {
      const city = await buildCity({ scene, cine, assets, cell: 8, seed: 17, houses: 'bc', lamps: true, rows: ['abcdef', '------', 'hbhchb', 'tpttpt'] });
      const roadZ = city.laneZ(1), startX = city.laneX(0), endX = city.laneX(4);
      focusPoint = [city.laneX(2), 2, roadZ];
      if (/coast|cliff|beach|ocean|sea/.test(loc)) {
        const sea = kit.water(80, '#247ca0', 40); sea.position.set(0,-0.1,-28); scene.add(sea);
      }
      if (/forest|mountain/.test(loc)) {
        for (let z=-28; z<=20; z+=6) for (const x of [-15,15]) { const tr=kit.tree(5,'#286244'); tr.position.set(x,0,z); scene.add(tr); }
      }
      if (/desert|motel/.test(loc)) {
        const motel=kit.sign('MOTEL',{w:5,h:1.5,bg:'#263447',fg:'#ffd36a'}); motel.position.set(0,5,-18); scene.add(motel);
      }
    } else {
      const floorColor = underwater ? '#1d617a' : /archive|museum|library/.test(loc) ? '#72513c' : /hospital|laboratory|research/.test(loc) ? '#b9c9c9' : '#655d58';
      const wallColor = underwater ? '#164b70' : /archive|museum|library/.test(loc) ? '#9a795d' : /hospital|laboratory|research/.test(loc) ? '#d9e7e5' : '#405365';
      scene.background = new THREE.Color(underwater ? '#082d4a' : '#172638');
      scene.fog.color.set(wallColor);
      scene.add(kit.box(40,.4,42,floorColor,[0,-.2,0]));
      scene.add(kit.box(40,15,.5,wallColor,[0,7.5,-20]));
      scene.add(kit.box(.5,15,40,wallColor,[-20,7.5,0]));
      scene.add(kit.box(.5,15,40,wallColor,[20,7.5,0]));
      for (const x of [-12,0,12]) { const lamp=kit.lamp(underwater?'#62dfff':'#ffd27a'); lamp.position.set(x,10,-10); scene.add(lamp); }
      if (/radio|broadcast|transmitter|station/.test(loc)) {
        scene.add(kit.box(16,1,3,'#29343d',[0,1,-8]));
        for(let x=-6;x<=6;x+=2){scene.add(kit.box(1.3,1,.15,'#111923',[x,2.1,-9.6]));scene.add(kit.box(.9,.5,.08,'#49b6d2',[x,2.15,-9.48]));}
        scene.add(kit.box(5,7,.6,'#263b4b',[13,3.5,-16]));
        const aerial=kit.cyl(.16,.28,12,'#b4c3ce',[15,8,-18]);scene.add(aerial);
        const sign=kit.sign('ON AIR',{w:3,h:1,bg:'#39151b',fg:'#ff5e65'});sign.position.set(0,5,-19.5);scene.add(sign);
      } else if (/archive|museum|library/.test(loc)) {
        for(const x of [-13,-7,7,13]){scene.add(kit.box(2,10,10,'#4e382c',[x,5,-12]));for(let y=2;y<10;y+=1.6)scene.add(kit.box(2.2,.12,10,'#c29b64',[x,y,-12]));}
        const sign=kit.sign('RESTRICTED ARCHIVE',{w:7,h:1,bg:'#34261e',fg:'#f0d7a1'});sign.position.set(0,8,-19.5);scene.add(sign);
      } else if (/hospital|laboratory|research/.test(loc)) {
        for(const x of [-10,0,10]){scene.add(kit.box(6,2.5,3,'#e6eeee',[x,1.3,-10]));scene.add(kit.box(5.5,.18,2.7,'#9dcbd2',[x,2.6,-10]));}
        scene.add(kit.box(16,4,.3,'#d9e6e5',[0,5,-19.6]));
      } else if (underwater) {
        for(const x of [-12,0,12]){scene.add(kit.box(7,6,.35,'#58c2d9',[x,5,-16]));for(let j=0;j<4;j++){const fish=kit.ball(.3,['#f2b84b','#e87979','#6ed5bf'][j%3],[x-2+j,3+j%2,-15.7]);scene.add(fish);}}
        const water=kit.water(42,'#1b7899',36);water.position.set(0,-.05,-5);scene.add(water);
      } else if (/school|classroom/.test(loc)) {
        for(const x of [-10,-3,4,11])for(const z of [-5,3,11])scene.add(kit.box(3,1.5,1.8,'#9b704b',[x,1,z]));
        scene.add(kit.box(14,5,.25,'#25384b',[0,5,-19.5]));
      } else if (/motel|hotel|bedroom/.test(loc)) {
        for(const x of [-10,10]){scene.add(kit.box(7,1,4,'#e6e1d8',[x,1,-11]));scene.add(kit.box(7,.5,1.2,'#536c8a',[x,1.7,-12.1]));}
        scene.add(kit.box(14,4,.25,'#aab7bf',[0,4,-19.5]));
      } else {
        scene.add(kit.box(14,7,.3,'#26384b',[0,6,-19.5]));
        const label=kit.sign(String(STORY.location||'UNKNOWN LOCATION').toUpperCase().slice(0,25),{w:9,h:1.2,bg:'#24384a',fg:'#d6eaff'});label.position.set(0,9,-19.2);scene.add(label);
      }
    }
    const heroRig = await assets.character('kenney-mini-characters/character-male-a',{height:2.1});
    const secondRig = await assets.character('kenney-mini-characters/character-female-b',{height:2.1});
    const hero = cine.actor('lead',heroRig,{height:2.1,radius:.4,strideLen:1.7});
    const second = cine.actor('witness',secondRig,{height:2.1,radius:.4,strideLen:1.7});
    const groundZ = outside ? focusPoint[2]+3 : 3;
    cine.place(hero,[-5,0,groundZ],90);
    cine.place(second,[5,0,groundZ-4],-90);
    cine.path(hero,[[-5,0,groundZ],[-2,0,groundZ-2],[0,0,groundZ-5],[2,0,groundZ-8]],{t:at(1),dur:at(13),anim:'walk'});
    cine.act(hero,'startle',{t:at(14),dur:at(2)});
    cine.turn(hero,second,{t:at(15),dur:at(.6)});
    cine.path(second,[[5,0,groundZ-4],[3,0,groundZ-6],[1,0,groundZ-7]],{t:at(17),dur:at(8),anim:'walk'});
    cine.act(hero,'reach',{t:at(27),dur:at(2)});
    cine.act(second,'oops',{t:at(29),dur:at(2)});
    cine.path(hero,[[2,0,groundZ-8],[5,0,groundZ-12],[7,0,groundZ-15]],{t:at(33),dur:at(9),anim:'run'});
    cine.act(second,'startle',{t:at(34),dur:at(2)});
    cine.act(second,'wave',{t:at(45),dur:at(3)});
    const clue = await assets.model('kenney-car-kit/box',{size:1.1});
    const prop = cine.prop('story-clue',clue,{size:1});
    cine.keys(prop,[{t:at(0),pos:[0,.2,groundZ-5],scale:.01},{t:at(18),pos:[0,.2,groundZ-5],scale:.01},{t:at(22),pos:[0,.2,groundZ-5],scale:1},{t:at(28),pos:[1,1.5,groundZ-6],scale:1,rot:[0,220,0]},{t:at(34),pos:[3,.2,groundZ-9],scale:1}]);
    cine.shot({t:at(0),dur:at(8),type:'move',why:'Establish the exact story location and reveal the lead entering it',from:{focus:focusPoint,dist:45,azimuth:130,angle:0,elev:20},to:{focus:[hero,second],size:'wide',angle:'threequarter',elev:9}});
    cine.shot({t:at(8),dur:at(9),type:'track',focus:hero,size:'full',angle:'side',lead:.5,elev:5,smooth:.5,why:'Track the lead through the location as the mystery begins'});
    cine.shot({t:at(17),dur:at(10),type:'move',why:'Push toward the story clue as it becomes visible',from:{focus:hero,size:'medium',angle:'front',elev:5},to:{focus:prop,size:'close',angle:'threequarter',elev:3}});
    cine.shot({t:at(27),dur:at(10),type:'move',why:'Reveal the witness reacting to the discovery',from:{focus:[hero,second],size:'wide',angle:'threequarter',elev:7},to:{focus:second,size:'full',angle:'front',elev:4}});
    cine.shot({t:at(37),dur:at(18),type:'move',why:'Pull out to show the characters and the full story environment together',from:{focus:[hero,second],size:'medium',angle:'threequarter',elev:5},to:{focus:[hero,second],size:'wide',angle:'threequarter',elev:15}});
  }
};