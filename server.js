import http from "node:http";
import { URL } from "node:url";

const PORT = Number(process.env.PORT || 3000);
const requiredEnv = ["AI_API_KEY", "AI_BASE_URL", "AI_MODEL"];
const json = (res, status, body) => {
  res.writeHead(status, {"content-type":"application/json; charset=utf-8","access-control-allow-origin":"*","access-control-allow-methods":"GET,POST,OPTIONS","access-control-allow-headers":"content-type"});
  res.end(JSON.stringify(body));
};
const readBody = req => new Promise((resolve,reject) => {
  let data=""; req.on("data",chunk=>{data+=chunk;if(data.length>1_000_000){reject(new Error("Request too large"));req.destroy();}});
  req.on("end",()=>{try{resolve(JSON.parse(data||"{}"));}catch{reject(new Error("Invalid JSON"));}});
});
const server = http.createServer(async (req,res) => {
  if(req.method==="OPTIONS"){res.writeHead(204,{"access-control-allow-origin":"*","access-control-allow-methods":"GET,POST,OPTIONS","access-control-allow-headers":"content-type"});return res.end();}
  const url = new URL(req.url,"http://localhost");
  if(req.method==="GET" && url.pathname==="/health") return json(res,200,{ok:true,service:"untold-stories-api",version:"0.1.0"});
  if(req.method==="GET" && url.pathname==="/api/status") return json(res,200,{aiProviderConfigured:requiredEnv.every(k=>Boolean(process.env[k])),templateGeneratorAvailable:true,configured:requiredEnv.filter(k=>Boolean(process.env[k])).map(k=>k.replace("AI_","")),youtubeConfigured:Boolean(process.env.YOUTUBE_CLIENT_ID&&process.env.YOUTUBE_CLIENT_SECRET),message:"Free template generation is available; external AI is optional."});
  if(req.method==="POST" && url.pathname==="/api/story/generate"){
    if(!requiredEnv.every(k=>Boolean(process.env[k]))){
      const body=await readBody(req);
      const {title,genre="Mystery",format="YouTube Short (under 60 sec)",premise=""}=body;
      if(!title || !String(title).trim()) return json(res,400,{error:"A story title is required."});
      const seed=(title+" "+premise+" "+genre).toLowerCase();
      const choose=items=>items[Math.abs([...seed].reduce((a,c)=>(a*31+c.charCodeAt(0))|0,7))%items.length];
      const person=choose(["Maya","Ethan","Lena","Noah","Iris","Daniel"]);
      const place=choose(["an abandoned railway station","a quiet coastal town","a locked room in an old hotel","a remote village","an empty apartment building"]);
      const object=choose(["a voicemail dated tomorrow","a photograph with one face scratched out","a key that fits no known door","a notebook filled with their handwriting","a clock that stops at the same minute"]);
      const secret=choose(["the messages were being sent by their future self","the town had been repeating the same day without noticing","the missing person had never left the building","every clue had been planted to protect someone they loved","the narrator was the only person who remembered what really happened"]);
      const setup=premise.trim()||person+" discovers "+object+" inside "+place;
      const hook="The strangest part wasn't what "+person+" found. It was that someone had clearly been waiting for them to find it.";
      const narration=[hook,setup+". At first, it seemed harmless. But every new clue raised a question that was harder to ignore. The lights flickered. A door that had always been locked stood open. Somewhere nearby, a familiar voice whispered a warning.",person+" tried to leave, but the evidence kept leading back to the same place. One detail finally stood out: "+object+". It connected every strange event, including the one "+person+" had spent years trying to forget.","Then the truth became impossible to deny: "+secret+". The danger had never been where "+person+" expected it. It had been hiding in plain sight.","And just when "+person+" thought it was over, one final message appeared: \"You weren't supposed to remember.\""].join("\n\n");
      const visual_beats=[{narration:hook,visual_prompt:"Cinematic vertical establishing shot of "+place+", atmospheric fog, dramatic practical lighting, no text."},{narration:setup,visual_prompt:"Close-up of "+object+" discovered by a lone protagonist, suspenseful film lighting, vertical 9:16."},{narration:"Every new clue raised a question.",visual_prompt:"Cinematic montage of flickering lights, a slowly opening door and an empty corridor, vertical 9:16."},{narration:"Then the truth became impossible to deny.",visual_prompt:"Emotional close-up of protagonist realizing the hidden truth, subtle camera push-in, vertical 9:16."},{narration:"You weren't supposed to remember.",visual_prompt:"Final eerie shot: phone screen glowing in darkness, silhouette in background, cut to black, vertical 9:16."}];
      const story={hook,narration,visual_beats,twist:secret,ending:"The final message appeared: You weren't supposed to remember.",title,description:"An original suspense story from UNTOLD STORIES. Every story has a secret.",hashtags:["#shorts","#mystery","#storytime","#untoldstories"]};
      return json(res,200,{ok:true,story,model:"UNTOLD template engine",mode:"template",notice:"Created with a free structured template engine, not a generative AI model."});
    }
    try{
      const body=await readBody(req);
      const {title,genre="Mystery",format="YouTube Short (under 60 sec)",premise="",tone="Suspenseful"}=body;
      if(!title || !String(title).trim()) return json(res,400,{error:"A story title is required."});
      const prompt = [
        "You are the head writer for UNTOLD STORIES, an original English-language faceless storytelling channel.",
        "Write an original, highly engaging story. Do not imitate any living author or existing copyrighted story.",
        "Return valid JSON only with keys: hook, narration, visual_beats (array of objects with narration and visual_prompt), twist, ending, title, description, hashtags.",
        "Use a strong opening, clear escalation, emotionally satisfying or surprising twist, and a concise ending. Avoid misleading real-world claims.",
        "Target format: "+format, "Genre: "+genre, "Tone: "+tone, "Title: "+title, "Premise: "+premise,
        "For Shorts, keep narration suitable for the selected duration; for long-form, create a coherent multi-act story."
      ].join("\n");
      const response=await fetch(process.env.AI_BASE_URL.replace(/\/$/,"")+"/chat/completions",{
        method:"POST",headers:{"content-type":"application/json","authorization":"Bearer "+process.env.AI_API_KEY},
        body:JSON.stringify({model:process.env.AI_MODEL,temperature:0.85,messages:[{role:"user",content:prompt}]})
      });
      const result=await response.json().catch(()=>({}));
      if(!response.ok) return json(res,502,{error:"AI provider request failed",providerStatus:response.status,details:result.error?.message||"Provider returned an error."});
      const content=result.choices?.[0]?.message?.content;
      if(!content) return json(res,502,{error:"AI provider returned no story content."});
      let story; try{story=JSON.parse(content.replace(/^\s*```json\s*/,"").replace(/\s*```\s*$/,""));}catch{return json(res,502,{error:"AI response was not valid JSON",raw:content});}
      return json(res,200,{ok:true,story,model:process.env.AI_MODEL});
    }catch(error){return json(res,400,{error:error.message||"Unable to process request."});}
  }
  return json(res,404,{error:"Not found"});
});
server.listen(PORT,"0.0.0.0",()=>console.log("UNTOLD STORIES API listening on "+PORT));
