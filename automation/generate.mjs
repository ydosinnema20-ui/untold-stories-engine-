import fs from "node:fs";

const titleInput=(process.env.STORY_TITLE||"").trim();
const premiseInput=(process.env.STORY_PREMISE||"").trim();
const genre=process.env.STORY_GENRE||"Mystery";
const runKey=[process.env.GITHUB_RUN_ID||"",process.env.GITHUB_RUN_ATTEMPT||"",new Date().toISOString().slice(0,10)].join("|");
let seed=[...([genre,premiseInput,runKey].join("|"))].reduce((a,c)=>(Math.imul(a,31)+c.charCodeAt(0))|0,9187);
const choose=a=>{seed=(Math.imul(seed,1664525)+1013904223)|0;return a[Math.abs(seed)%a.length];};
const names=["Maya","Ethan","Lena","Noah","Iris","Daniel","Zara","Theo","Amara","Felix","Nina","Jules","Avery","Kai","Sofia","Miles"];
const places=[
 ["an abandoned aquarium","glass tunnels, drained tanks and blue emergency lights"],
 ["a mountain observatory","a rotating telescope dome above a sleeping valley"],
 ["a flooded underground car park","half-submerged cars and flickering level signs"],
 ["a remote lighthouse","salt-stained stairs and a lantern room above black water"],
 ["a closed amusement park","silent rides, prize booths and a Ferris wheel"],
 ["a desert roadside motel","a neon vacancy sign and a corridor of identical doors"],
 ["a forest research station","weather instruments and cabins surrounded by dense pines"],
 ["a museum after closing","display cases, marble halls and motion sensors"],
 ["a cargo ship","steel corridors, stacked containers and a silent bridge"],
 ["an underground archive","rolling shelves and boxes with dates from the future"],
 ["a snowbound village","empty streets, frozen windows and a stopped church clock"],
 ["a suburban shopping centre","dark shopfronts and escalators running by themselves"],
 ["a remote radio station","soundproof booths and a transmitter tower"],
 ["a botanical greenhouse","fogged glass, enormous leaves and automatic sprinklers"],
 ["a cliffside hotel","a glass lift and balconies above crashing waves"],
 ["a train maintenance depot","inspection pits, parked carriages and warning lamps"],
 ["a rural hospital wing","empty treatment rooms and a nurse call system"],
 ["a cinema projection booth","reels, dusty seats and a screen that lights up alone"],
 ["a storm drain beneath the city","concrete tunnels and water rushing in the dark"],
 ["a research laboratory","sealed chambers and equipment still running"]
];
const anomalies=[
 "every camera showed the same stranger standing behind the viewer",
 "the building's floor plan changed whenever the lights went out",
 "a voice on the intercom answered questions before anyone asked them",
 "all the clocks counted down instead of moving forward",
 "a locked room appeared on every map but nowhere in the building",
 "the same vehicle passed the entrance every eleven minutes, with a different driver",
 "every reflection continued moving several seconds after the person stopped",
 "a signal arrived from a device that had been disconnected for decades",
 "footsteps followed the protagonist, but the security footage showed nobody",
 "the public announcement used the protagonist's voice and described what happened next",
 "objects disappeared from one room and reappeared wet, warm or freshly damaged elsewhere",
 "a list of names updated itself, adding people who had not arrived yet",
 "the building repeated the same thirty seconds, except one detail changed each time",
 "a distant light blinked in a pattern matching a message on the protagonist's phone"
];
const clues=[
 "a brass key engraved with a date that has not happened yet",
 "a damaged voice recorder containing tomorrow's emergency call",
 "a hand-drawn map with one moving red mark",
 "a photograph showing the protagonist in a place they have never visited",
 "a maintenance log signed by someone officially declared missing",
 "a child's drawing that accurately shows the next room",
 "a ticket stamped with a destination that was removed from every timetable",
 "a small metal box that vibrates whenever someone tells a lie",
 "a security badge carrying a photograph of the protagonist, aged twenty years",
 "a sealed envelope that is warm and damp from the inside",
 "a compass needle pointing toward a person rather than north",
 "a cassette labelled with the exact time of the next power cut",
 "a set of footprints that begin in the middle of an empty ceiling",
 "a room number scratched into the back of the protagonist's watch"
];
const stakes=[
 "someone they love has been missing since childhood",
 "the protagonist has only one hour before the site is demolished",
 "the next name on the list belongs to the person investigating",
 "the only exit locks permanently when the alarm sounds",
 "a storm has cut every road and communication line",
 "the evidence will vanish when daylight reaches the building",
 "the protagonist's colleague insists they have never met",
 "the place is scheduled to be sealed with everyone still inside",
 "the voice on the recording belongs to the protagonist's future self",
 "the mystery is connected to a promise made by the protagonist's family"
];
const reveals=[
 "the apparent stranger is the protagonist, but from a version of events that has not happened",
 "the building is recreating the final moments of an incident that was deliberately erased",
 "the missing person has been leaving clues from a room that exists only during the power cuts",
 "the warning was not trying to keep the protagonist out; it was trying to stop something following them out",
 "the evidence proves the investigation itself has happened many times before",
 "the voice belongs to someone trapped inside the recording device, hearing the present live",
 "the supposed empty site has been occupied by an entire hidden shift working one day ahead",
 "the protagonist was not discovering the clues; the clues were quietly guiding them to a choice",
 "the person everyone remembers as a victim was the one who designed the mystery",
 "the strange signals are coming from the building's future demolition site"
];
const endings=[
 "the final clue appears on the protagonist's phone, sent from their own number with a timestamp one minute ahead",
 "the lights return, the room is normal, and every exit sign now points toward the protagonist",
 "the door opens onto the same location—but the world outside has changed completely",
 "the recording ends with a knock from the other side of the screen",
 "the protagonist escapes, only to see a new missing-person notice carrying their photograph",
 "the alarm stops, and a second set of footsteps begins walking in perfect sync",
 "the evidence is gone, except for one object now sitting in the protagonist's pocket",
 "the last camera feed shows the protagonist still inside, watching themselves leave",
 "the voice says thank you, then asks why the protagonist has come back so soon",
 "the building goes dark; in the silence, a lift arrives on a floor that does not exist"
];
const person=choose(names), place=choose(places), anomaly=choose(anomalies), clue=choose(clues), stake=choose(stakes), reveal=choose(reveals), ending=choose(endings);
const title=titleInput||choose([
 "The Signal Beneath "+place[0].replace(/^an? /,"").replace(/^the /,""),
 "The Last Shift at "+place[0].replace(/^an? /,"").replace(/^the /,""),
 "Nobody Was Supposed to Find "+clue.replace(/^a |^an /,""),
 "The Place That Remembered "+person,
 "The Recording from "+place[0].replace(/^an? /,"").replace(/^the /,""),
 "One Door Too Many"
]);
const parts=[
 `At 1:17 in the morning, ${person} entered ${place[0]}. ${place[1].charAt(0).toUpperCase()+place[1].slice(1)}. They expected an empty building, but something was already waiting.`,
 `Then ${anomaly}. At first, ${person} blamed exhaustion. But the pattern repeated, and every time it happened, it led deeper into the building.`,
 `Behind a locked service panel, ${person} discovered ${clue}. The discovery mattered because ${stake}. Suddenly, leaving was no longer the safest option.`,
 `The clues finally revealed that ${reveal}. The building fell silent. Somewhere below, a heavy mechanism started moving, although the power had been disconnected for years.`,
 ` ${person} ran toward the nearest exit. But ${ending}. By morning, the official report described the site as empty. Nobody could explain the new light in the highest window.`
];
if(premiseInput) parts[0]=premiseInput.replace(/[.!?]*$/,".")+" "+parts[0];
const narration=parts.join("\n\n");
const wordCount=narration.trim().split(/\s+/).length;
if(wordCount<95||wordCount>190) throw new Error("Story quality check failed: expected 95–190 words, got "+wordCount);
const scenePrompts=[
 {scene:"dynamic_establishing",narration:parts[0],visual_prompt:`Wide cinematic establishing shot inside ${place[0]}: show ${place[1]}, protagonist ${person} entering cautiously, distinctive architecture and atmospheric lighting.`,shot:"establishing"},
 {scene:"dynamic_anomaly",narration:parts[1],visual_prompt:`Medium dramatic shot in ${place[0]} visualizing this anomaly: ${anomaly}. Show ${person} reacting clearly; the strange event must be visible in frame.`,shot:"action"},
 {scene:"dynamic_clue",narration:parts[2],visual_prompt:`Close-up discovery scene inside ${place[0]}: ${person} finds ${clue}. Make the clue large and visually readable, with hands and reaction in frame.`,shot:"clue_closeup"},
 {scene:"dynamic_reveal",narration:parts[3],visual_prompt:`Reveal scene in ${place[0]} illustrating: ${reveal}. Use a new camera angle, new staging, visible secondary character or mechanism, and a strong visual reveal.`,shot:"reveal"},
 {scene:"dynamic_ending",narration:parts[4],visual_prompt:`Final suspense shot: ${person} tries to escape ${place[0]}, but ${ending}. Show a clear consequence and a memorable final image.`,shot:"final_reveal"}
];
let elapsed=0,srt="",idx=0;
const stamp=sec=>{const ms=Math.round(sec*1000),h=Math.floor(ms/3600000),m=Math.floor(ms%3600000/60000),s=Math.floor(ms%60000/1000),z=ms%1000;return `${String(h).padStart(2,"0")}:${String(m).padStart(2,"0")}:${String(s).padStart(2,"0")},${String(z).padStart(3,"0")}`;};
for(const sentence of (narration.match(/[^.!?]+[.!?]+/g)||[narration])){const duration=Math.max(2.2,sentence.trim().split(/\s+/).length/2.45);srt+=`${++idx}\n${stamp(elapsed)} --> ${stamp(elapsed+duration)}\n${sentence.trim()}\n\n`;elapsed+=duration;}
fs.mkdirSync("output",{recursive:true});
const story={title,genre,hook:parts[0],narration,story:narration,visual_beats:scenePrompts,twist:reveal,ending,wordCount,location:place[0],visual_identity:[place[0],anomaly,clue].join(" | "),hashtags:["#shorts","#mystery","#storytime","#untoldstories"],generatedAt:new Date().toISOString(),generationKey:runKey,voice:"Piper neural TTS, en_US-lessac-medium"};
fs.writeFileSync("output/narration.txt",narration);fs.writeFileSync("output/captions.srt",srt);fs.writeFileSync("output/story.json",JSON.stringify(story,null,2));fs.writeFileSync("output/title.txt",title);
console.log("Generated original episode:",title,"| words:",wordCount,"| location:",place[0],"| scene set: unique dynamic five-beat sequence");
