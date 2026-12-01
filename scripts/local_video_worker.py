#!/usr/bin/env python3
"""Local-first production worker. Requires your OWN authenticated Voicebox and ComfyUI
running on the same Windows machine. Refuses to fabricate missing footage/audio.
Only processes a stored creative brief once; stores MP4 for final human approval.
Python standard library + FFmpeg. No model bills in this script.
"""
import copy, datetime, json, os, pathlib, shutil, subprocess, sys, time
import urllib.error, urllib.parse, urllib.request, uuid

ROOT=pathlib.Path(__file__).resolve().parents[1]
WORK=pathlib.Path(os.getenv("STUDIO_WORK_DIR",str(ROOT/"work"))).resolve()
SUPA=os.getenv("SUPABASE_URL","").rstrip("/")
SERVICE=os.getenv("SUPABASE_SERVICE_ROLE_KEY","")
OWNER=os.getenv("STUDIO_OWNER_ID","")
VOICE=os.getenv("VOICEBOX_URL","http://127.0.0.1:17493").rstrip("/")
VOICE_NAME=os.getenv("VOICEBOX_VOICE","").strip()
COMFY=os.getenv("COMFYUI_URL","http://127.0.0.1:8188").rstrip("/")
WORKFLOW=pathlib.Path(os.getenv("COMFYUI_WORKFLOW",str(ROOT/"config/comfyui-video-api.json")))
MODEL_NODE=os.getenv("COMFYUI_PROMPT_NODE","").strip()
MAX_SHOTS=int(os.getenv("STUDIO_MAX_SHOTS","12"))

def http(url,method="GET",payload=None,headers=None,timeout=120,binary=False):
    data=json.dumps(payload).encode("utf-8") if payload is not None else None
    req=urllib.request.Request(url,data=data,method=method,headers=headers or {})
    with urllib.request.urlopen(req,timeout=timeout) as result:
        value=result.read(120*1024*1024)
    return value if binary else (json.loads(value.decode("utf-8")) if value else [])

def api(path,method="GET",payload=None,prefer=None):
    if not SERVICE or not SUPA:raise RuntimeError("SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY required")
    headers={"apikey":SERVICE,"Authorization":"Bearer "+SERVICE,"Content-Type":"application/json"}
    if prefer:headers["Prefer"]=prefer
    return http(SUPA+path,method,payload,headers,timeout=90)

def status(phase,detail,extra=None):
    obj={"phase":phase,"detail":detail,"updated_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),**(extra or {})}
    WORK.mkdir(parents=True,exist_ok=True)
    (WORK/"last_worker_status.json").write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf-8")
    print(phase,detail,flush=True)

def command(args):
    subprocess.run(args,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,timeout=3600)
def add_shot_log(base,status_line):
    with (base/"processing.log").open("a",encoding="utf-8") as f:f.write(status_line+"\n")

def voicebox(text,path):
    if not text.strip():return False
    if not VOICE_NAME:raise RuntimeError("Set VOICEBOX_VOICE to a profile name in Voicebox")
    response=http(VOICE+"/v1/audio/speech","POST",{
        "model":"tts-1","voice":VOICE_NAME,"input":text[:3600],"response_format":"wav"
    },{"Content-Type":"application/json"},timeout=600,binary=True)
    if len(response)<1000:raise RuntimeError("Voicebox response not audio")
    path.write_bytes(response)
    return True

def comfy_shot(prompt,index,folder):
    if not WORKFLOW.is_file():raise RuntimeError("Export ComfyUI VIDEO workflow in API JSON format into "+str(WORKFLOW))
    if not MODEL_NODE:raise RuntimeError("Set COMFYUI_PROMPT_NODE to a prompt text-encoder node ID")
    workflow=json.loads(WORKFLOW.read_text(encoding="utf-8"))
    node=workflow.get(MODEL_NODE)
    if not isinstance(node,dict) or "inputs" not in node or "text" not in node["inputs"]:
        raise RuntimeError("ComfyUI prompt node ID missing text input")
    workflow=copy.deepcopy(workflow)
    workflow[MODEL_NODE]["inputs"]["text"]=prompt
    r=http(COMFY+"/prompt","POST",{"prompt":workflow,"client_id":str(uuid.uuid4())},{"Content-Type":"application/json"},timeout=120)
    if not r.get("prompt_id"):raise RuntimeError("ComfyUI rejected workflow: "+str(r.get("error","unknown")))
    pid=r["prompt_id"]
    history=None
    for _ in range(180):
        time.sleep(4)
        h=http(COMFY+"/history/"+urllib.parse.quote(pid),timeout=30)
        if pid in h:history=h[pid];break
    if history is None:raise RuntimeError("ComfyUI render timed out")
    info=history.get("status",{})
    if info.get("status_str")=="error":raise RuntimeError("ComfyUI reported rendering error")
    produced=[]
    for out in history.get("outputs",{}).values():
        for item in out.get("gifs",[])+out.get("videos",[]):
            filename=str(item.get("filename",""))
            if not filename.lower().endswith((".mp4",".webm",".mov")):continue
            query=urllib.parse.urlencode({"filename":filename,"subfolder":str(item.get("subfolder","")),"type":str(item.get("type","output"))})
            output=folder/("shot_%02d"%index+pathlib.Path(filename).suffix)
            output.write_bytes(http(COMFY+"/view?"+query,binary=True,timeout=180))
            produced.append(output)
    if not produced:raise RuntimeError("ComfyUI workflow did not return a video. Use VideoCombine/SaveVideo API output.")
    return produced[0]

def probe(path):
    p=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(path)],capture_output=True,text=True,timeout=60)
    if p.returncode!=0:raise RuntimeError("ffprobe failed for "+str(path))
    return float(p.stdout.strip())

def video(shots,audio,out):
    inputs=[]
    for i,s in enumerate(shots):
        normalized=out.parent/("normalized_%02d.mp4"%i)
        command(["ffmpeg","-y","-i",str(s),"-vf","scale=720:1280:force_original_aspect_ratio=decrease,pad=720:1280:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=24","-an","-c:v","libx264","-preset","veryfast","-pix_fmt","yuv420p","-movflags","+faststart",str(normalized)])
        if probe(normalized)<1:raise RuntimeError("Generated shot too short")
        inputs.extend(["-i",str(normalized)])
    playlist=out.parent/"concat.txt"
    playlist.write_text("".join("file '"+(out.parent/("normalized_%02d.mp4"%i)).as_posix().replace("'","'\\''")+"'\n" for i in range(len(shots))),encoding="utf-8")
    raw=out.parent/"silent.mp4"
    command(["ffmpeg","-y","-f","concat","-safe","0","-i",str(playlist),"-c","copy",str(raw)])
    args=["ffmpeg","-y","-i",str(raw)]
    if audio:
        args+=["-i",str(audio),"-map","0:v:0","-map","1:a:0","-af","apad","-c:a","aac","-shortest"]
    else:args+=["-map","0:v:0","-an"]
    args+=["-c:v","copy","-movflags","+faststart",str(out)]
    command(args)
    if out.stat().st_size<25000 or probe(out)<5:raise RuntimeError("Invalid final MP4")

def ensure_project(brief,folder):
    marker=folder/"project.json"
    if marker.is_file():return json.loads(marker.read_text(encoding="utf-8"))["video_id"]
    st=api("/rest/v1/studio_projects?select=id&owner_id=eq."+OWNER+"&limit=1")
    if not st:st=api("/rest/v1/studio_projects","POST",{"owner_id":OWNER,"name":"Outdoor Studio","description":"Automated production","status":"active"},"return=representation")
    project=api("/rest/v1/video_projects","POST",{"owner_id":OWNER,"studio_id":st[0]["id"],"title":brief["title"],"concept":"Original outdoor cooking content","script":brief.get("script",""),"status":"idea","metadata":{"generated_by":"local-production-worker","creative_brief_id":brief["id"]}},"return=representation")
    vid=project[0]["id"]
    marker.write_text(json.dumps({"video_id":vid}),encoding="utf-8")
    return vid

def job_event(video_id,stage,status,provider,details=""):
    """Use production_jobs recognized stages: visuals, voice, edit, qa."""
    try:
        rows=api("/rest/v1/production_jobs?select=id&owner_id=eq."+OWNER+"&video_id=eq."+video_id+"&stage=eq."+stage+"&order=created_at.desc&limit=1")
        payload={"status":status,"updated_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),"error_message":details[:350] if status=="failed" else None}
        if rows:
            api("/rest/v1/production_jobs?id=eq."+rows[0]["id"]+"&owner_id=eq."+OWNER,"PATCH",payload)
        else:
            api("/rest/v1/production_jobs","POST",{"owner_id":OWNER,"video_id":video_id,"stage":stage,"provider":provider,"attempts":1,**payload})
    except Exception as exc:
        print("WARNING: failed to report "+stage+" job: "+type(exc).__name__,flush=True)

def upload(brief,mp4,vid):
    key=OWNER+"/"+vid+"/"+uuid.uuid4().hex+".mp4"
    if mp4.stat().st_size>50*1024*1024:raise RuntimeError("Final MP4 exceeds 50MB bucket upload limit; manual storage upgrade required")
    data=mp4.read_bytes()
    req=urllib.request.Request(SUPA+"/storage/v1/object/video-renders/"+key,data=data,method="POST",headers={"Authorization":"Bearer "+SERVICE,"apikey":SERVICE,"Content-Type":"video/mp4","x-upsert":"false"})
    with urllib.request.urlopen(req,timeout=180) as res:res.read()
    api("/rest/v1/video_assets","POST",{"owner_id":OWNER,"video_id":vid,"asset_type":"render","storage_path":"video-renders/"+key,"metadata":{"bytes":len(data),"mime":"video/mp4"}})
    # No publishing. Final review requires explicit user-set platform disclosures and approval.
    api("/rest/v1/video_projects?id=eq."+vid+"&owner_id=eq."+OWNER,"PATCH",{"status":"ready"})
    return vid

def main():
    if not (SERVICE and SUPA and OWNER):status("blocked","Missing Supabase worker credentials");return
    try:uuid.UUID(OWNER)
    except ValueError:status("blocked","Invalid STUDIO_OWNER_ID");return
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):status("blocked","Install FFmpeg and ffprobe on PATH");return
    try:briefs=api("/rest/v1/creative_briefs?select=*&owner_id=eq."+OWNER+"&status=eq.draft&order=created_at.asc&limit=5")
    except Exception as exc:status("failed","Cannot load creative briefs: "+type(exc).__name__);return
    for brief in briefs:
        folder=WORK/brief["id"];folder.mkdir(parents=True,exist_ok=True)
        if (folder/"completed.json").exists():continue
        shots=brief.get("storyboard",[])
        if not shots or len(shots)>MAX_SHOTS:
            status("blocked","Invalid or oversized storyboard",{"brief":brief["id"]});continue
        vid=None
        current_stage="visuals"
        try:
            vid=ensure_project(brief,folder)
            job_event(vid,"visuals","running","comfyui-windows")
            produced=[]
            for i,shot in enumerate(shots,1):
                filename=folder/("shot_%02d.mp4"%i)
                if not filename.exists():filename=comfy_shot(str(shot.get("visual_prompt") or shot.get("action","")),i,folder)
                add_shot_log(folder,"Visual %s ready"%i)
                produced.append(filename)
            job_event(vid,"visuals","completed","comfyui-windows")
            current_stage="voice"
            job_event(vid,"voice","running","voicebox-local")
            # Audio narration is OPTIONAL for cooking ASMR; do not fake it when script has no voiceover.
            notes=brief.get("production_notes") or {}
            narration=str(notes.get("narration","")).strip()
            audio=folder/"voice.wav" if narration else None
            if narration and not audio.exists():voicebox(narration,audio)
            if not narration:
                ambience=os.getenv("STUDIO_AMBIENCE_FILE","").strip()
                if not ambience or not pathlib.Path(ambience).is_file():
                    raise RuntimeError("Outdoor ASMR requires an original/licensed STUDIO_AMBIENCE_FILE audio track or production_notes.narration for Voicebox. Silent fake-ASMR video refused.")
                audio=pathlib.Path(ambience)
            job_event(vid,"voice","completed","voicebox-local")
            current_stage="edit"
            job_event(vid,"edit","running","ffmpeg-windows")
            mp4=folder/"final.mp4"
            video(produced,audio,mp4)
            job_event(vid,"edit","completed","ffmpeg-windows")
            current_stage="qa"
            job_event(vid,"qa","running","ffprobe")
            vid=upload(brief,mp4,vid)
            job_event(vid,"qa","completed","ffprobe")
            api("/rest/v1/creative_briefs?id=eq."+brief["id"]+"&owner_id=eq."+OWNER,"PATCH",{"status":"ready_for_production"})
            (folder/"completed.json").write_text(json.dumps({"video_id":vid,"mp4":str(mp4)}),encoding="utf-8")
            status("completed","Final MP4 uploaded for human review",{"brief":brief["id"],"video_id":vid})
        except Exception as exc:
            if vid:
                job_event(vid,current_stage,"failed","local-production",type(exc).__name__+": "+str(exc)[:220])
            status("failed","Worker blocked: "+type(exc).__name__+" - "+str(exc)[:240],{"brief":brief["id"]})
            continue
if __name__=="__main__":main()
