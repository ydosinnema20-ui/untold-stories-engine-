import fs from "node:fs";
import path from "node:path";

const titleInput = (process.env.STORY_TITLE || "").trim();
const premise = (process.env.STORY_PREMISE || "").trim();
const genre = process.env.STORY_GENRE || "Mystery";
const seedText = [titleInput, premise, genre, new Date().toISOString().slice(0,10)].join(" ").toLowerCase();
let seed = [...seedText].reduce((a,c)=>(a*31+c.charCodeAt(0))|0, 7);
const choose = list => list[Math.abs(seed = (seed * 1664525 + 1013904223)|0) % list.length];
const person = choose(["Maya","Ethan","Lena","Noah","Iris","Daniel"]);
const places = ["an abandoned railway station","a quiet coastal town","a locked room in an old hotel","a remote village","an empty apartment building"];
const objects = ["a voicemail dated tomorrow","a photograph with one face scratched out","a key that fits no known door","a notebook filled with their handwriting","a clock that stops at the same minute"];
const twists = ["the messages were being sent by their future self","the town had been repeating the same day without noticing","the missing person had never left the building","every clue had been planted to protect someone they loved","the narrator was the only person who remembered what really happened"];
const place=choose(places), object=choose(objects), twist=choose(twists);
const title=titleInput || choose(["The Message That Arrived Tomorrow","The Room Nobody Could Find","The Photograph That Changed Overnight","The Last Train Home"]);
const opening = "The strangest part wasn't what "+person+" found. It was that someone had clearly been waiting for them to find it.";
const story = [
opening,
premise || person+" discovered "+object+" inside "+place+". At first, it seemed harmless. But every new clue raised a question that was harder to ignore. The lights flickered. A door that had always been locked stood open. Somewhere nearby, a familiar voice whispered a warning.",
person+" tried to leave, but every road led back to the same place. One detail finally stood out: "+object+". It connected every strange event, including the one "+person+" had spent years trying to forget.",
"Then the truth became impossible to deny. "+twist+". The danger had never been where "+person+" expected it. It had been hiding in plain sight.",
"And just when "+person+" thought it was over, one final message appeared. It said: You weren't supposed to remember."
].join("\n\n");
const sentences=story.match(/[^.!?]+[.!?]+/g)||[story];
let srt="", t=0, srtIndex=0;
for (const sentence of sentences) {
  const words=sentence.trim().split(/\s+/).length;
  const duration=Math.max(2.5, words/2.35);
  const stamp=n=>{const ms=Math.round(n*1000),h=Math.floor(ms/3600000),m=Math.floor(ms%3600000/60000),sec=Math.floor(ms%60000/1000),mill=ms%1000;return `${String(h).padStart(2,"0")}:${String(m).padStart(2,"0")}:${String(sec).padStart(2,"0")},${String(mill).padStart(3,"0")}`;};
  srt += `${++srtIndex}\n${stamp(t)} --> ${stamp(t+duration)}\n${sentence.trim()}\n\n`;
  t += duration;
}
fs.mkdirSync("output",{recursive:true});
fs.writeFileSync("output/narration.txt",story);
fs.writeFileSync("output/captions.srt",srt);
fs.writeFileSync("output/story.json",JSON.stringify({title,genre,story,hashtags:["#shorts","#mystery","#storytime","#untoldstories"],generatedAt:new Date().toISOString(),voice:"Piper neural TTS, en_US-lessac-medium"},null,2));
fs.writeFileSync("output/title.txt",title);
