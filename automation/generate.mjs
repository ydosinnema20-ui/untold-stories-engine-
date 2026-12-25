import fs from "node:fs";

const titleInput = (process.env.STORY_TITLE || "").trim();
const premiseInput = (process.env.STORY_PREMISE || "").trim();
const genre = process.env.STORY_GENRE || "Mystery";

// A date-based seed keeps each scheduled episode reproducible while changing the
// story blueprint, character, details and ending from day to day.
const seedText = [titleInput, premiseInput, genre, new Date().toISOString().slice(0, 10)].join("|");
let seed = [...seedText].reduce((a, c) => (a * 31 + c.charCodeAt(0)) | 0, 7);
const choose = list => {
  seed = (Math.imul(seed, 1664525) + 1013904223) | 0;
  return list[Math.abs(seed) % list.length];
};

const person = choose(["Maya", "Ethan", "Lena", "Noah", "Iris", "Daniel"]);
const storyBlueprints = [
  {
    title: "The Room That Wasn't on the Map",
    hook: "At 2:13 a.m., the hotel lift opened onto a floor that did not exist.",
    setup: person + " stepped out expecting a storage corridor. Instead, there was one lit room, with a suitcase bearing " + person + "'s name.",
    escalation: "Inside, the guestbook listed every person who had stayed there. The final entry was dated tomorrow. The signature was " + person + "'s, but the checkout box was empty.",
    reveal: "A voice came through the room phone. It was " + person + ", whispering from the other side of the line: “Do not get in the lift. It brought you here once already.”",
    ending: "The lift bell rang behind them. The doors opened. Inside stood the same hotel corridor, and someone wearing " + person + "'s coat was waiting."
  },
  {
    title: "The Message That Arrived Tomorrow",
    hook: "The voicemail on " + person + "'s phone was dated tomorrow—and it was in their own voice.",
    setup: "It said, “When the doorbell rings, do not open the door.” Then the message ended with three quiet knocks.",
    escalation: "At midnight, the doorbell rang. " + person + " checked the camera. Nobody was outside. Then the phone buzzed again: a second voicemail, recorded one minute in the future.",
    reveal: "This time the voice said, “You already opened it.” Behind " + person + ", the front door slowly clicked shut.",
    ending: "They turned toward the hallway. The door was locked from the inside. On the floor lay a wet footprint—and it was pointing toward them."
  },
  {
    title: "The Photograph Changed Overnight",
    hook: "Every night, someone in the old family photograph moved one step closer to the camera.",
    setup: person + " found the picture in a box after the house had been empty for years. At first, the change was tiny: a figure in the background had turned its head.",
    escalation: "They marked the frame and checked again the next morning. The figure was closer. In the glass, " + person + " noticed a reflection that was not in the room.",
    reveal: "The person in the photograph was holding the same camera " + person + " had used to take a picture of the frame.",
    ending: "They dropped the camera and ran. The next morning, the photograph showed an empty room—and " + person + " standing behind the glass."
  },
  {
    title: "The Last Train Home",
    hook: "The station had been closed for twenty years. So why did the departure board show one train left?",
    setup: person + " heard the platform announcement from the street and followed the sound downstairs. A train waited with every window dark.",
    escalation: "A conductor handed over a ticket already printed with " + person + "'s name. The destination was their childhood address, a house that had burned down years earlier.",
    reveal: "Through the window, " + person + " saw the passengers. Every seat was filled with people from the old neighborhood—including the conductor, who had disappeared on the night the station closed.",
    ending: "The doors began to shut. The conductor looked straight at " + person + " and said, “You are the last one we're waiting for.”"
  },
  {
    title: "The Apartment Next Door Was Empty",
    hook: "For six nights, " + person + " heard someone knocking from inside the apartment next door.",
    setup: "The landlord insisted it had been empty for months. There was no furniture, no electricity, and no name on the mailbox.",
    escalation: "On the seventh night, the knocking stopped. A phone began ringing behind the shared wall. " + person + " removed one loose panel and found an old handset still connected.",
    reveal: "A voice answered before they could speak. It said, “Thank you. I thought nobody could hear me anymore.” Then it described the room " + person + " was standing in—down to the cracked ceiling.",
    ending: "The landlord arrived the next morning and sealed the wall. The phone rang again from inside " + person + "'s own bedroom."
  },
  {
    title: "The Minute Nobody Remembered",
    hook: "At exactly 8:41, every clock in town skipped the same minute.",
    setup: person + " noticed because the microwave jumped from 8:40 to 8:42. Everyone else carried on as if nothing had happened.",
    escalation: "The next day, " + person + " checked the security camera. The recording showed the street going silent for sixty seconds—and " + person + " walking into an alley that did not appear on the map.",
    reveal: "Inside the alley was a wall covered in missing-person posters. Every poster showed someone from town, dated one day ahead. The newest poster showed " + person + ".",
    ending: "The clocks changed to 8:41 again. This time, the camera kept recording—but " + person + " did not come back."
  }
];

const selected = choose(storyBlueprints);
const title = titleInput || selected.title;
const hook = selected.hook;
const storyParts = [hook, selected.setup, selected.escalation, selected.reveal, selected.ending];
if (premiseInput) {
  storyParts[1] = premiseInput.replace(/[.!?]*$/, ".") + " " + selected.setup;
}
const narration = storyParts.join("\n\n");
const wordCount = narration.trim().split(/\s+/).length;
if (wordCount < 95 || wordCount > 190) {
  throw new Error("Story quality check failed: narration must contain 95–190 words; got " + wordCount + ".");
}

const sentences = narration.match(/[^.!?]+[.!?]+/g) || [narration];
let srt = "", elapsed = 0, index = 0;
const stamp = seconds => {
  const ms = Math.round(seconds * 1000);
  const h = Math.floor(ms / 3600000);
  const m = Math.floor(ms % 3600000 / 60000);
  const s = Math.floor(ms % 60000 / 1000);
  const milli = ms % 1000;
  return `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")},${String(milli).padStart(3, "0")}`;
};
for (const sentence of sentences) {
  const words = sentence.trim().split(/\s+/).length;
  const duration = Math.max(2.2, words / 2.45);
  srt += `${++index}\n${stamp(elapsed)} --> ${stamp(elapsed + duration)}\n${sentence.trim()}\n\n`;
  elapsed += duration;
}

fs.mkdirSync("output", { recursive: true });
const story = {
  title,
  genre,
  hook,
  narration,
  story: narration,
  visual_beats: [
    { narration: hook, visual_prompt: "Vertical cinematic close-up establishing the exact mystery in the opening line; no text." },
    { narration: selected.setup, visual_prompt: "Show the protagonist discovering the central clue in a detailed, story-specific location; vertical 9:16." },
    { narration: selected.escalation, visual_prompt: "A clear visual escalation with a new clue, a visible reaction and purposeful camera movement; vertical 9:16." },
    { narration: selected.reveal, visual_prompt: "Reveal the central twist visually and clearly, with dramatic but grounded lighting; vertical 9:16." },
    { narration: selected.ending, visual_prompt: "A memorable final image that pays off the last line, then a clean cut to black; vertical 9:16." }
  ],
  twist: selected.reveal,
  ending: selected.ending,
  wordCount,
  hashtags: ["#shorts", "#mystery", "#storytime", "#untoldstories"],
  generatedAt: new Date().toISOString(),
  voice: "Piper neural TTS, en_US-lessac-medium"
};
fs.writeFileSync("output/narration.txt", narration);
fs.writeFileSync("output/captions.srt", srt);
fs.writeFileSync("output/story.json", JSON.stringify(story, null, 2));
fs.writeFileSync("output/title.txt", title);
console.log("Generated story:", title, "| words:", wordCount, "| target: 95–190");
