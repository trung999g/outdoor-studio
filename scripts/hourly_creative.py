#!/usr/bin/env python3
"""Hourly creative drafts: opt-in paid AI only, grounded in RSS metadata.
Use secrets through GitHub Actions, never embed keys in a public repo.
Writes output to owner-scoped Supabase creative_briefs (not dashboard script approval).
"""
import json, os, pathlib, sys, time, urllib.request, urllib.error

ROOT=pathlib.Path(__file__).resolve().parents[1]
SIGNALS=ROOT/"data/hourly_research.json"
STATUS=ROOT/"data/pipeline_status.json"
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
    if not SIGNALS.exists():
        mark("creative","blocked","No successful research snapshot")
        return
    snapshot=json.loads(SIGNALS.read_text(encoding="utf-8"))
    candidates=snapshot.get("items",[])[:6]
    if not candidates:
        mark("creative","blocked","No source-grounded RSS signals")
        return
    # A maximum of one draft per day, default safety cap, no credit usage until enabled.
    endpoint=url+"/rest/v1/creative_briefs"
    try:
        recent=req(endpoint+"?select=id,created_at&owner_id=eq."+owner+"&order=created_at.desc&limit=1",token=service,apikey=service)
        if recent and time.time()-__import__('datetime').datetime.fromisoformat(recent[0]["created_at"].replace("Z","+00:00")).timestamp()<24*3600:
            mark("creative","skipped","Daily generation cap: existing draft younger than 24 hours")
            return
        prompt={"niche":snapshot.get("niche","Outdoor Cooking ASMR"),"reference_signals":[{"title":i["title"],"source_url":i["source_url"],"evidence_level":"rss_metadata_only"} for i in candidates],"task":"Create a NEW original, coherent outdoor-cooking story; no copying source text or asserting the RSS headlines were inspected as videos. Output JSON object with title (string), script (string, Vietnamese), storyboard (array of 8-12 shots containing story_beat_id, shot_id, seconds, action, camera, state_before, state_after, visual_prompt, sound_prompt), production_notes (object). Each shot's state_before MUST be byte-for-byte equal to previous shot's state_after. Start with safe controlled fire and finish with safe cleanup. No claims about cooking safety unless verified. 60-90 s. Return JSON only."}
        res=req("https://api.openai.com/v1/responses","POST",{"model":model,"input":json.dumps(prompt,ensure_ascii=False),"max_output_tokens":3800},token=key)
        text="".join(c.get("text","") for output in res.get("output",[]) for c in output.get("content",[]) if c.get("type")=="output_text")
        data=json.loads(text)
        shots=data.get("storyboard")
        if not isinstance(shots,list) or not 6<=len(shots)<=20:raise ValueError("invalid shots")
        for index,shot in enumerate(shots):
            for prop in ("story_beat_id","shot_id","action","visual_prompt","state_before","state_after"):
                if not isinstance(shot.get(prop),str) or not shot[prop]:raise ValueError("invalid shot "+prop)
            if index and shot["state_before"]!=shots[index-1]["state_after"]:raise ValueError("continuity failed")
        if not all(isinstance(data.get(f),str) and data[f] for f in ("title","script")):raise ValueError("missing title/script")
        new={"owner_id":owner,"niche":snapshot.get("niche","Outdoor Cooking ASMR"),"source_urls":[i["source_url"] for i in candidates],"title":data["title"][:200],"script":data["script"][:15000],"storyboard":shots,"production_notes":{**(data.get("production_notes") if isinstance(data.get("production_notes"),dict) else {}),"research_evidence":"rss_metadata_only","production_requires_gpu":True},"model":model,"status":"draft"}
        req(endpoint,"POST",new,token=service,apikey=service)
        mark("creative","completed","Script/storyboard written to private Supabase Creative Library",shot_count=len(shots))
    except (urllib.error.HTTPError,urllib.error.URLError,ValueError,KeyError,json.JSONDecodeError) as exc:
        mark("creative","failed","Creative job failed: "+type(exc).__name__)
        sys.exit(1)
if __name__=="__main__":main()
