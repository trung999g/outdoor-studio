#!/usr/bin/env python3
"""Approved-only single-niche social publisher. GitHub Actions runner, never browser.
Requires Supabase service key + same AES-GCM key configured for social-oauth Edge Function.
Does not upload without OAuth credentials, explicit publish approval, ready video and connected account.
"""
import base64, datetime as dt, json, os, pathlib, sys, tempfile, urllib.parse
import requests
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

URL=os.environ.get("SUPABASE_URL","https://seuechmkcchugdatufus.supabase.co").rstrip("/")
KEY=os.environ.get("SUPABASE_SERVICE_ROLE_KEY","")
ENC=os.environ.get("SOCIAL_TOKEN_ENCRYPTION_KEY","")
def b64decode(text):
    return base64.urlsafe_b64decode(text+"="*((-len(text))%4))
def decrypt(value):
    if not ENC: raise RuntimeError("Encryption secret missing")
    iv, ciphertext=value.split(".")
    return json.loads(AESGCM(b64decode(ENC)).decrypt(b64decode(iv),b64decode(ciphertext),None))
def encrypt(token):
    key=b64decode(ENC);iv=os.urandom(12)
    value=AESGCM(key).encrypt(iv,json.dumps(token).encode(),None)
    return base64.urlsafe_b64encode(iv).decode().rstrip("=")+"."+base64.urlsafe_b64encode(value).decode().rstrip("=")
def api(method,resource,params=None,data=None,prefer=None):
    headers={"apikey":KEY,"Authorization":"Bearer "+KEY}
    if data is not None:headers["Content-Type"]="application/json"
    if prefer:headers["Prefer"]=prefer
    r=requests.request(method,URL+"/rest/v1/"+resource,params=params,json=data,headers=headers,timeout=30)
    r.raise_for_status()
    return r.json() if r.content else None
def log(msg):print(msg,flush=True)
def mark(post,status):
    api("PATCH","scheduled_posts",{"id":"eq."+post["id"]},{"status":status})
def approved(post):
    vid=post["video_id"];owner=post["owner_id"];platform=post["platform"]
    videos=api("GET","video_projects",{"id":"eq."+vid,"owner_id":"eq."+owner,"select":"id,status,title,metadata"})
    if not videos or videos[0]["status"]!="ready":return None
    ap=api("GET","approvals",{"video_id":"eq."+vid,"owner_id":"eq."+owner,"stage":"eq.publish","decision":"eq.approved","select":"id"})
    if not ap:return None
    settings=api("GET","social_publish_settings",{"owner_id":"eq."+owner,"platform":"eq."+platform,"select":"enabled,connection_status,require_approval"})
    if not settings or not settings[0]["enabled"] or settings[0]["connection_status"]!="connected" or not settings[0]["require_approval"]:return None
    assets=api("GET","video_assets",{"video_id":"eq."+vid,"owner_id":"eq."+owner,"asset_type":"eq.render","select":"storage_path,metadata","order":"created_at.desc","limit":"1"})
    if not assets:return None
    return videos[0],assets[0]
def refresh_youtube(owner,token):
    if token.get("access_token") and token.get("expires_in",0)>0:
        pass
    refresh=token.get("refresh_token")
    if not refresh:raise RuntimeError("YouTube refresh token missing; reconnect OAuth")
    r=requests.post("https://oauth2.googleapis.com/token",data={"client_id":os.environ.get("GOOGLE_YOUTUBE_CLIENT_ID",""),"client_secret":os.environ.get("GOOGLE_YOUTUBE_CLIENT_SECRET",""),"refresh_token":refresh,"grant_type":"refresh_token"},timeout=30)
    r.raise_for_status();new=r.json();token.update(new);token["refresh_token"]=refresh
    api("PATCH","social_oauth_tokens",{"owner_id":"eq."+owner,"platform":"eq.youtube"},{"encrypted_token":encrypt(token),"expires_at":(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=int(new.get("expires_in",3600)))).isoformat()})
    return token["access_token"]
def download_video(asset):
    # Only private Supabase storage objects, no arbitrary external URLs.
    path=asset["storage_path"]
    if "/" not in path:raise RuntimeError("Use bucket/object storage path for render")
    bucket,key=path.split("/",1)
    if bucket not in ("video-renders","renders"):raise RuntimeError("Storage bucket not approved for publisher")
    endpoint=URL+"/storage/v1/object/authenticated/"+urllib.parse.quote(bucket)+"/"+urllib.parse.quote(key,safe="/")
    response=requests.get(endpoint,headers={"Authorization":"Bearer "+KEY,"apikey":KEY},stream=True,timeout=180)
    response.raise_for_status()
    tmp=tempfile.NamedTemporaryFile(suffix=".mp4",delete=False)
    count=0
    with tmp as f:
        for chunk in response.iter_content(1024*1024):
            count+=len(chunk)
            if count>250*1024*1024:raise RuntimeError("Video over 250MB worker limit")
            f.write(chunk)
    if count<1024:raise RuntimeError("Video empty")
    return tmp.name,count
def youtube_upload(token,title,path,size,disclosures):
    # Public only after owner enabled channel and explicitly approved each video. Runs at due time.
    headers={"Authorization":"Bearer "+token,"Content-Type":"application/json; charset=UTF-8","X-Upload-Content-Length":str(size),"X-Upload-Content-Type":"video/mp4"}
    body={"snippet":{"title":title[:100],"description":"Original content | Outdoor Studio","categoryId":"22"},"status":{"privacyStatus":"public","selfDeclaredMadeForKids":disclosures["made_for_kids"],"containsSyntheticMedia":disclosures["contains_synthetic_media"]}}
    r=requests.post("https://www.googleapis.com/upload/youtube/v3/videos",params={"uploadType":"resumable","part":"snippet,status"},headers=headers,json=body,timeout=40)
    r.raise_for_status();location=r.headers.get("Location")
    if not location or not location.startswith("https://www.googleapis.com/"):raise RuntimeError("Invalid resumable upload location")
    with open(path,"rb") as video:
        final=requests.put(location,data=video,headers={"Content-Type":"video/mp4","Content-Length":str(size)},timeout=600)
    final.raise_for_status()
    video_id=final.json().get("id")
    if not video_id:raise RuntimeError("YouTube upload lacks id")
    return video_id
def run():
    if not KEY or not ENC:
        log("Not configured: SUPABASE_SERVICE_ROLE_KEY or SOCIAL_TOKEN_ENCRYPTION_KEY");return 2
    now=dt.datetime.now(dt.timezone.utc).isoformat()
    posts=api("GET","scheduled_posts",{"status":"eq.draft","scheduled_for":"lte."+now,"select":"*","order":"scheduled_for.asc","limit":"10"})
    log("Due schedule drafts: "+str(len(posts)))
    for post in posts:
        context=approved(post)
        if not context:continue
        video,asset=context
        disclosures=(video.get("metadata") or {}).get("platform_disclosures") or {}
        if not all(isinstance(disclosures.get(key),bool) for key in ("made_for_kids","contains_synthetic_media")):
            log("Owner must confirm YouTube content disclosures before upload");continue
        platform=post["platform"];owner=post["owner_id"]
        if platform!="youtube":
            log("TikTok awaiting verified-domain URL, creator_info and posting consent; no auto-publication");continue
        credential=api("GET","social_oauth_tokens",{"owner_id":"eq."+owner,"platform":"eq.youtube","select":"encrypted_token"})
        if not credential:continue
        try:
            token=decrypt(credential[0]["encrypted_token"])
            access=refresh_youtube(owner,token)
            mark(post,"publishing")
            file_path,size=download_video(asset)
            try:published_id=youtube_upload(access,video["title"],file_path,size,disclosures)
            finally:pathlib.Path(file_path).unlink(missing_ok=True)
            api("POST","publication_records",data={"owner_id":owner,"video_id":post["video_id"],"platform":"youtube","external_post_id":published_id,"external_url":"https://www.youtube.com/watch?v="+published_id,"status":"published","published_at":dt.datetime.now(dt.timezone.utc).isoformat()},prefer="return=minimal")
            mark(post,"published")
            log("YouTube public upload acknowledged by API; video id: "+published_id)
        except Exception as exc:
            log("Upload error for schedule "+post["id"]+": "+type(exc).__name__)
            mark(post,"failed")
    return 0
if __name__=="__main__":sys.exit(run())
