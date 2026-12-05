#!/usr/bin/env python3
"""Hourly creative drafts: opt-in paid AI only, grounded in RSS metadata.
Use secrets through GitHub Actions, never embed keys in a public repo.
Writes output to owner-scoped Supabase creative_briefs (not dashboard script approval).
"""
import json, os, pathlib, sys, time, urllib.request, urllib.error

ROOT=pathlib.Path(__file__).resolve().parents[1]
SIGNALS=ROOT/"data/hourly_research.json"
STATUS=ROOT/"data/pipeline_status.json"
WEB_SIGNALS=ROOT/"data/hourly_web_research.json"
EDITORIAL_GUIDE=ROOT/"AGENTS.md"
PRODUCTION_SKILL=ROOT/".agents/skills/outdoor-studio-production/SKILL.md"
def mark(stage,status,reason,**extra):
    payload={"stage":stage,"status":status,"reason":reason,"checked_at":__import__('datetime').datetime.now(__import__('datetime').timezone.utc).isoformat(),**extra}
    STATUS.parent.mkdir(parents=True,exist_ok=True)
    STATUS.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(stage,status,reason)
    return payload
def req(url,method="GET",data=None,token=None,apikey=None):
    headers={"Content-Type":"application/json","Accept":"application/json"}
    if token:headers["Authorization"]="Bearer "+token
    if apikey:headers["apikey"]=apikey
    req=urllib.request.Request(url,method=method,headers=headers,data=json.dumps(data).encode() if data is not None else None)
    with urllib.request.urlopen(req, timeout=75) as res:
        raw = res.read()
        return json.loads(raw) if raw else []
def main():
    if os.environ.get("ENABLE_PAID_AI","false").lower()!="true":
        mark("creative","blocked","AI automation disabled to protect zero-USD budget")
        return
    key=os.environ.get("OPENAI_API_KEY","")
    service=os.environ.get("SUPABASE_SERVICE_ROLE_KEY","")
    url=os.environ.get("SUPABASE_URL","").rstrip("/")
    owner=os.environ.get("STUDIO_OWNER_ID","")
    model=os.environ.get("OPENAI_MODEL","gpt-5-mini")
    if not all((key,service,url,owner)):
        mark("creative","blocked","Missing GitHub Action secrets: OPENAI_API_KEY / SUPABASE_SERVICE_ROLE_KEY / SUPABASE_URL / STUDIO_OWNER_ID")
        return
    import uuid
    try:uuid.UUID(owner)
    except ValueError:
        mark("creative","blocked","Invalid STUDIO_OWNER_ID")
        return
    snapshot=json.loads(SIGNALS.read_text(encoding="utf-8")) if SIGNALS.is_file() else {}
    web=json.loads(WEB_SIGNALS.read_text(encoding="utf-8")) if WEB_SIGNALS.is_file() else {}
    candidates=[]
    seen=set()
    for source,evidence in ((web,"public_web_research"),(snapshot,"rss_metadata_only")):
        for item in source.get("items",[]):
            link=item.get("source_url")
            if not link or link in seen:
                continue
            seen.add(link)
            candidates.append({"title":item.get("title",""),"source_url":link,"evidence_level":evidence,
                               "observed_metadata":item.get("observed_metadata",""),
                               "proposed_concept":item.get("concept",""),"proposed_hook":item.get("hook","")})
    candidates=candidates[:6]
    if not candidates:
        mark("creative","blocked","No source-grounded research signals")
        return
    # A maximum of one draft per day, default safety cap, no credit usage until enabled.
    endpoint=url+"/rest/v1/creative_briefs"
    try:
        recent=req(endpoint+"?select=id,created_at&owner_id=eq."+owner+"&order=created_at.desc&limit=1",token=service,apikey=service)
        if recent and time.time()-__import__('datetime').datetime.fromisoformat(recent[0]["created_at"].replace("Z","+00:00")).timestamp()<24*3600:
            mark("creative","skipped","Daily generation cap: existing draft younger than 24 hours")
            return
        prompt={"niche":snapshot.get("niche",web.get("niche","Outdoor Cooking ASMR")),
                "reference_signals":candidates,
                "editorial_guide":EDITORIAL_GUIDE.read_text(encoding="utf-8"),
                "production_skill":PRODUCTION_SKILL.read_text(encoding="utf-8"),
                "task":("Select an idea that can be visualized and produced with the source evidence available. "
                        "If no idea fits, return JSON with selection_status 'needs_research' and a short reason. "
                        "Otherwise return JSON with selection_status 'ready', title, script, storyboard, source_urls and production_notes. "
                        "In production_notes.visual_fit give four concrete strings: opening_image, observable_motion, visible_result, edit_cue. "
                        "For each shot provide a separate image_prompt for the starting frame and visual_prompt for the movement from it. "
                        "Write one original Vietnamese creative brief with 8–12 shots, 60–90 seconds total, matching adjacent states verbatim. "
                        "Use only listed source URLs actually consulted. Include short per-shot voiceover for Voicebox, action-specific "
                        "sound and safe fire supervision and cleanup when relevant. Return the JSON object only.")}
        res=req("https://api.openai.com/v1/responses","POST",{"model":model,"input":json.dumps(prompt,ensure_ascii=False),"max_output_tokens":7500},token=key)
        text="".join(c.get("text","") for output in res.get("output",[]) for c in output.get("content",[]) if c.get("type")=="output_text")
        data=json.loads(text)
        if not isinstance(data,dict):raise ValueError("invalid creative response")
        if data.get("selection_status")=="needs_research":
            reason=data.get("reason")
            if not isinstance(reason,str) or not reason.strip():raise ValueError("missing selection reason")
            mark("creative","skipped","Visual development needs more research: "+reason.strip()[:240])
            return
        if data.get("selection_status")!="ready":raise ValueError("missing selection status")
        notes=data.get("production_notes")
        fit=notes.get("visual_fit") if isinstance(notes,dict) else None
        if not isinstance(fit,dict) or not all(
            isinstance(fit.get(key),str) and fit[key].strip()
            for key in ("opening_image","observable_motion","visible_result","edit_cue")
        ):
            raise ValueError("missing visual production rationale")
        shots=data.get("storyboard")
        if not isinstance(shots,list) or not 8<=len(shots)<=12:raise ValueError("invalid shots")
        elapsed=0
        for index,shot in enumerate(shots):
            if not isinstance(shot,dict):raise ValueError("invalid shot")
            for prop in ("story_beat_id","shot_id","action","image_prompt","visual_prompt","state_before","state_after","voiceover","transition","camera","sound_prompt"):
                if not isinstance(shot.get(prop),str) or not shot[prop].strip():raise ValueError("invalid shot "+prop)
            duration=shot.get("seconds")
            if isinstance(duration,bool) or not isinstance(duration,(int,float)) or not 0<duration<=90:
                raise ValueError("invalid shot duration")
            shot.update(start_seconds=round(elapsed,3),end_seconds=round(elapsed+duration,3))
            elapsed+=duration
            if index and shot["state_before"]!=shots[index-1]["state_after"]:raise ValueError("continuity failed")
        if not 60<=elapsed<=90:raise ValueError("invalid total duration")
        by_url={c["source_url"]:c for c in candidates}
        sources=data.get("source_urls")
        if not isinstance(sources,list) or not sources or any(not isinstance(link,str) or link not in by_url for link in sources):
            raise ValueError("missing or unverified source URLs")
        if not all(isinstance(data.get(f),str) and data[f] for f in ("title","script")):raise ValueError("missing title/script")
        new={"owner_id":owner,"niche":prompt["niche"],"source_urls":list(dict.fromkeys(sources)),"title":data["title"][:200],"script":data["script"][:15000],"storyboard":shots,"production_notes":{**notes,"research_evidence":[by_url[link] for link in dict.fromkeys(sources)],"production_requires_gpu":True,"narration":"\n".join(shot["voiceover"] for shot in shots),"voice_provider":"voicebox","voice_locale":"vi-VN","voice_gender":"male","audio_mode":"narration_with_foley"},"model":model,"status":"draft"}
        req(endpoint,"POST",new,token=service,apikey=service)
        mark("creative","completed","Script/storyboard written to private Supabase Creative Library",shot_count=len(shots))
    except (urllib.error.HTTPError,urllib.error.URLError,ValueError,KeyError,json.JSONDecodeError) as exc:
        mark("creative","failed","Creative job failed: "+type(exc).__name__)
        sys.exit(1)
if __name__=="__main__":main()
