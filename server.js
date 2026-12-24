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
  if(req.method==="GET" && url.pathname==="/api/status") return json(res,200,{aiProviderConfigured:requiredEnv.every(k=>Boolean(process.env[k])),configured:requiredEnv.filter(k=>Boolean(process.env[k])).map(k=>k.replace("AI_","")),youtubeConfigured:Boolean(process.env.YOUTUBE_CLIENT_ID&&process.env.YOUTUBE_CLIENT_SECRET),message:"Secret values are never returned."});
  if(req.method==="POST" && url.pathname==="/api/story/generate"){
    if(!requiredEnv.every(k=>Boolean(process.env[k]))) return json(res,503,{error:"AI provider is not configured",required:requiredEnv,message:"Add provider credentials as private Render environment variables. Do not put API keys in the website or GitHub."});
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
