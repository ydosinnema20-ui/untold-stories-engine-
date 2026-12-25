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

const scenePlans = {
  "The Room That Wasn't on the Map": [
    [
      "hotel_lift",
      "Hotel elevator display shows an impossible floor number; protagonist waits in elevator."
    ],
    [
      "impossible_hotel_corridor",
      "Long empty hotel corridor with one illuminated door; protagonist cautiously steps out."
    ],
    [
      "guestbook_tomorrow",
      "Suitcase with protagonist's name beside an open guestbook on a hotel desk."
    ],
    [
      "phone_warning",
      "Old room telephone ringing beside the guestbook; protagonist recoils."
    ],
    [
      "double_in_lift",
      "Elevator doors open to reveal an identical version of protagonist waiting inside."
    ]
  ],
  "The Message That Arrived Tomorrow": [
    [
      "phone_voicemail",
      "Smartphone glowing with a voicemail notification in a dark apartment; protagonist listens."
    ],
    [
      "front_door_warning",
      "Protagonist stares at a locked front door after hearing a warning."
    ],
    [
      "empty_doorbell_camera",
      "Doorbell security camera screen shows an empty porch at night."
    ],
    [
      "door_closing",
      "Front door slowly clicks shut behind protagonist; close-up of latch."
    ],
    [
      "wet_footprint",
      "Single wet footprint on dark hallway floor points toward protagonist."
    ]
  ],
  "The Photograph Changed Overnight": [
    [
      "attic_photo_discovery",
      "Dusty attic with an old framed family photograph; protagonist discovers it."
    ],
    [
      "figure_in_photo",
      "Close view of figure inside family photograph subtly turning toward camera."
    ],
    [
      "photo_reflection",
      "Framed photograph reflected in dark window, extra silhouette visible in reflection."
    ],
    [
      "camera_reveal",
      "Figure in photograph holds a tiny camera matching protagonist's camera."
    ],
    [
      "person_inside_photo",
      "Protagonist appears trapped behind glass of now-empty framed photograph."
    ]
  ],
  "The Last Train Home": [
    [
      "closed_station",
      "Deserted train station at night with glowing departure board despite closure."
    ],
    [
      "empty_train",
      "Stationary train at abandoned platform, all windows dark; protagonist approaches."
    ],
    [
      "named_ticket",
      "Close-up of paper ticket printed with protagonist's name and old home address."
    ],
    [
      "ghost_passengers",
      "Inside train, shadowy familiar passengers sit silently and watch protagonist."
    ],
    [
      "train_departure",
      "Train doors close as conductor looks directly at protagonist from inside."
    ]
  ],
  "The Apartment Next Door Was Empty": [
    [
      "apartment_wall",
      "Shared apartment wall at night as protagonist hears knocking from next door."
    ],
    [
      "empty_neighbor_room",
      "Empty unfurnished apartment beyond open doorway, bare sockets and empty floor."
    ],
    [
      "hidden_handset",
      "Loose wall panel removed to reveal old wired telephone handset in hidden cavity."
    ],
    [
      "voice_through_wall",
      "Protagonist holds handset against wall, startled by voice from other side."
    ],
    [
      "phone_in_bedroom",
      "Phone rings alone in protagonist's own dark bedroom."
    ]
  ],
  "The Minute Nobody Remembered": [
    [
      "clock_skip",
      "Microwave clock changes from 8:40 to 8:42 while protagonist watches."
    ],
    [
      "street_time_gap",
      "City street frozen in eerie silence, pedestrians motionless as protagonist moves."
    ],
    [
      "security_camera_alley",
      "Security camera monitor shows protagonist entering unfamiliar alley."
    ],
    [
      "missing_person_posters",
      "Narrow alley wall covered with missing-person posters, newest poster shows protagonist."
    ],
    [
      "vanishing_alley",
      "Alley swallows protagonist as digital clocks return to 8:41."
    ]
  ]
};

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
  visual_beats: (scenePlans[selected.title] || scenePlans["The Apartment Next Door Was Empty"]).map(([scene, visual_prompt], i) => ({
    narration: storyParts[i],
    scene,
    visual_prompt,
    shot: ["establishing", "medium", "clue_closeup", "reaction", "final_reveal"][i]
  })),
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
