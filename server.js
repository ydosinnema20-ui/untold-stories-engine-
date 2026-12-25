import http from "node:http";
import { URL } from "node:url";
import { randomBytes, createHmac, timingSafeEqual } from "node:crypto";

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
// Stateless OAuth state survives Render sleep/restarts.
const createOAuthState = () => {
  const issuedAt = Date.now().toString();
  const nonce = randomBytes(24).toString("hex");
  const payload = issuedAt + "." + nonce;
  const signature = createHmac("sha256", process.env.YOUTUBE_CLIENT_SECRET).update(payload).digest("hex");
  return payload + "." + signature;
};
const verifyOAuthState = state => {
  if (!state || !process.env.YOUTUBE_CLIENT_SECRET) return false;
  const parts = state.split(".");
  if (parts.length !== 3 || !/^[0-9]+$/.test(parts[0]) || !/^[a-f0-9]{48}$/.test(parts[1]) || !/^[a-f0-9]{64}$/.test(parts[2])) return false;
  const issuedAt = Number(parts[0]);
  if (!Number.isFinite(issuedAt) || Date.now() - issuedAt > 15 * 60 * 1000 || issuedAt > Date.now() + 60000) return false;
  const payload = parts[0] + "." + parts[1];
  const expected = createHmac("sha256", process.env.YOUTUBE_CLIENT_SECRET).update(payload).digest();
  const supplied = Buffer.from(parts[2], "hex");
  return supplied.length === expected.length && timingSafeEqual(supplied, expected);
};
const YOUTUBE_REDIRECT_URI = process.env.YOUTUBE_REDIRECT_URI || "https://untold-stories-api.onrender.com/oauth2callback";
const html = (res, status, body) => { res.writeHead(status, {"content-type":"text/html; charset=utf-8","cache-control":"no-store"}); res.end(body); };
const escapeHtml = value => String(value).replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const server = http.createServer(async (req,res) => {
  if(req.method==="OPTIONS"){res.writeHead(204,{"access-control-allow-origin":"*","access-control-allow-methods":"GET,POST,OPTIONS","access-control-allow-headers":"content-type"});return res.end();}
  const url = new URL(req.url,"http://localhost");
  if(req.method==="GET" && url.pathname==="/oauth/start"){
    if(!process.env.YOUTUBE_CLIENT_ID || !process.env.YOUTUBE_CLIENT_SECRET) return html(res,503,"<h2>YouTube OAuth nog niet ingesteld</h2><p>Voeg YOUTUBE_CLIENT_ID en YOUTUBE_CLIENT_SECRET toe als geheime environment variables in Render en probeer opnieuw.</p>");
    const state=createOAuthState();
    const auth=new URL("https://accounts.google.com/o/oauth2/v2/auth");
    auth.searchParams.set("client_id",process.env.YOUTUBE_CLIENT_ID);
    auth.searchParams.set("redirect_uri",YOUTUBE_REDIRECT_URI);
    auth.searchParams.set("response_type","code");
    auth.searchParams.set("scope","https://www.googleapis.com/auth/youtube.upload");
    auth.searchParams.set("access_type","offline");
    auth.searchParams.set("prompt","consent");
    auth.searchParams.set("state",state);
    return res.writeHead(302,{location:auth.toString(),"cache-control":"no-store"}).end();
  }
  if(req.method==="GET" && url.pathname==="/oauth2callback"){
    const state=url.searchParams.get("state");
    if(!verifyOAuthState(state)) return html(res,400,"<h2>OAuth-sessie ongeldig of verlopen</h2><p>Start opnieuw via /oauth/start. Deze sessiecontrole werkt ook na een herstart van de API.</p>");
    if(url.searchParams.get("error")) return html(res,400,"<h2>Google-autorisatie niet voltooid</h2><p>"+escapeHtml(url.searchParams.get("error"))+"</p>");
    const code=url.searchParams.get("code");
    if(!code) return html(res,400,"<h2>Geen autorisatiecode ontvangen</h2>");
    try{
      const tokenResponse=await fetch("https://oauth2.googleapis.com/token",{method:"POST",headers:{"content-type":"application/x-www-form-urlencoded"},body:new URLSearchParams({code,client_id:process.env.YOUTUBE_CLIENT_ID,client_secret:process.env.YOUTUBE_CLIENT_SECRET,redirect_uri:YOUTUBE_REDIRECT_URI,grant_type:"authorization_code"})});
      const tokenData=await tokenResponse.json().catch(()=>({}));
      if(!tokenResponse.ok) return html(res,502,"<h2>Tokenuitwisseling mislukt</h2><p>"+escapeHtml(tokenData.error_description||tokenData.error||"Google gaf een fout terug.")+"</p><p>Controleer clientgegevens en redirect-URI in Google Cloud.</p>");
      if(!tokenData.refresh_token) return html(res,502,"<h2>Geen refresh token ontvangen</h2><p>Ga opnieuw naar /oauth/start. De toestemming moet opnieuw worden gevraagd (prompt=consent).</p>");
      const token=escapeHtml(tokenData.refresh_token);
      return html(res,200,"<!doctype html><html><head><meta name=viewport content='width=device-width,initial-scale=1'><title>UNTOLD STORIES OAuth</title></head><body style='font:16px system-ui;max-width:760px;margin:40px auto;padding:20px'><h2>YouTube-autorisatie gelukt</h2><p>Kopieer deze refresh token rechtstreeks naar Render als geheime environment variable met de naam <b>YOUTUBE_REFRESH_TOKEN</b>. Deel deze token met niemand en plak hem niet in ChatGPT.</p><textarea id=t readonly style='width:100%;height:110px'>"+token+"</textarea><p><button onclick='navigator.clipboard.writeText(document.getElementById(&quot;t&quot;).value)'>Kopieer refresh token</button></p><p>Na het opslaan kun je dit tabblad sluiten. Deze pagina bewaart de token niet op de server.</p></body></html>");
    }catch(error){return html(res,500,"<h2>OAuth-fout</h2><p>"+escapeHtml(error.message||"Onbekende fout")+"</p>");}
  }
  if(req.method==="POST" && url.pathname==="/api/youtube/upload"){
    const supplied=Buffer.from((req.headers.authorization||"").replace(/^Bearer\\s+/i,""));
    const expected=Buffer.from(process.env.YOUTUBE_UPLOAD_SECRET||"");
    if(!expected.length || supplied.length!==expected.length || !timingSafeEqual(supplied,expected)) return json(res,401,{error:"Unauthorized upload request"});
    if(!process.env.YOUTUBE_CLIENT_ID || !process.env.YOUTUBE_CLIENT_SECRET || !process.env.YOUTUBE_REFRESH_TOKEN) return json(res,503,{error:"YouTube OAuth credentials are incomplete"});
    const chunks=[]; let size=0; const maxBytes=90*1024*1024;
    try{
      for await (const chunk of req){
        size+=chunk.length;
        if(size>maxBytes) return json(res,413,{error:"Video exceeds the 90 MB upload limit"});
        chunks.push(chunk);
      }
      if(!size) return json(res,400,{error:"No video data received"});
      const video=Buffer.concat(chunks);
      const tokenResponse=await fetch("https://oauth2.googleapis.com/token",{method:"POST",headers:{"content-type":"application/x-www-form-urlencoded"},body:new URLSearchParams({client_id:process.env.YOUTUBE_CLIENT_ID,client_secret:process.env.YOUTUBE_CLIENT_SECRET,refresh_token:process.env.YOUTUBE_REFRESH_TOKEN,grant_type:"refresh_token"})});
      const tokenData=await tokenResponse.json().catch(()=>({}));
      if(!tokenResponse.ok || !tokenData.access_token) return json(res,502,{error:"Could not refresh YouTube access",details:tokenData.error_description||tokenData.error||"Google token refresh failed"});
      const title=String(req.headers["x-video-title"]||"UNTOLD STORIES").slice(0,100);
      const description="An original suspense story from UNTOLD STORIES. Subscribe for more stories. #shorts #mystery #storytime";
      const init=await fetch("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",{method:"POST",headers:{authorization:"Bearer "+tokenData.access_token,"content-type":"application/json","x-upload-content-type":"video/mp4","x-upload-content-length":String(video.length)},body:JSON.stringify({snippet:{title,description,tags:["shorts","mystery","storytime","untoldstories"],categoryId:"22"},status:{privacyStatus:"private",selfDeclaredMadeForKids:false}})});
      if(!init.ok) return json(res,502,{error:"YouTube upload could not be initialized",details:(await init.text()).slice(0,1200)});
      const uploadUrl=init.headers.get("location");
      if(!uploadUrl) return json(res,502,{error:"YouTube did not return an upload URL"});
      const uploaded=await fetch(uploadUrl,{method:"PUT",headers:{"content-type":"video/mp4","content-length":String(video.length)},body:video});
      const uploadData=await uploaded.json().catch(()=>({}));
      if(!uploaded.ok) return json(res,502,{error:"YouTube video transfer failed",details:uploadData.error?.message||"Upload failed"});
      return json(res,200,{ok:true,videoId:uploadData.id,privacyStatus:"private",url:uploadData.id?"https://www.youtube.com/watch?v="+uploadData.id:null});
    }catch(error){return json(res,500,{error:"YouTube upload failed",details:error.message||"Unexpected server error"});}
  }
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
