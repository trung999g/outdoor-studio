#!/usr/bin/env python3
"""Daily owned-channel YouTube metrics through OAuth and official APIs.
Reads only videos previously recorded by this studio. Never fetches third-party analytics.
"""
import base64,datetime as dt,json,os,sys
import requests
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
BASE=os.environ.get("SUPABASE_URL","https://seuechmkcchugdatufus.supabase.co").rstrip("/")
KEY=os.environ.get("SUPABASE_SERVICE_ROLE_KEY","")
ENC=os.environ.get("SOCIAL_TOKEN_ENCRYPTION_KEY","")
def decode(t):return base64.urlsafe_b64decode(t+"="*((-len(t))%4))
def decrypt(v):
  iv,c=v.split(".");return json.loads(AESGCM(decode(ENC)).decrypt(decode(iv),decode(c),None))
def api(method,table,params=None,body=None,prefer=None):
  h={"apikey":KEY,"Authorization":"Bearer "+KEY}
  if body is not None:h["Content-Type"]="application/json"
  if prefer:h["Prefer"]=prefer
  r=requests.request(method,BASE+"/rest/v1/"+table,params=params,json=body,headers=h,timeout=30);r.raise_for_status()
  return r.json() if r.content else None
def access_token(t):
  # Refresh only in memory. OAuth worker persists a refreshed token when it publishes.
  refresh=t.get("refresh_token")
  if not refresh:raise RuntimeError("Missing YouTube refresh token")
  r=requests.post("https://oauth2.googleapis.com/token",data={"client_id":os.environ.get("GOOGLE_YOUTUBE_CLIENT_ID",""),"client_secret":os.environ.get("GOOGLE_YOUTUBE_CLIENT_SECRET",""),"refresh_token":refresh,"grant_type":"refresh_token"},timeout=30)
  r.raise_for_status();return r.json()["access_token"]
def youtube_json(endpoint,token,params):
  r=requests.get(endpoint,params=params,headers={"Authorization":"Bearer "+token},timeout=30);r.raise_for_status();return r.json()
def run():
  if not all([KEY,ENC,os.environ.get("GOOGLE_YOUTUBE_CLIENT_ID"),os.environ.get("GOOGLE_YOUTUBE_CLIENT_SECRET")]):
    print("Analytics setup required, no external API requests executed");return 0
  creds=api("GET","social_oauth_tokens",{"platform":"eq.youtube","select":"owner_id,encrypted_token"})
  print("Connected YouTube credential rows:",len(creds))
  for c in creds:
    owner=c["owner_id"]
    try:token=access_token(decrypt(c["encrypted_token"]))
    except Exception as e:print("OAuth refresh failed for owner, skipping:",type(e).__name__);continue
    records=api("GET","publication_records",{"owner_id":"eq."+owner,"platform":"eq.youtube","status":"eq.published","select":"video_id,external_post_id","limit":"100"})
    for item in records:
      native=item["external_post_id"]
      if not native:continue
      try:
        data=youtube_json("https://www.googleapis.com/youtube/v3/videos",token,{"part":"statistics","id":native})
        if not data.get("items"):continue
        stats=data["items"][0].get("statistics",{})
        end=dt.date.today()-dt.timedelta(days=2)
        start=end-dt.timedelta(days=14)
        metrics={}
        try:
          yt=youtube_json("https://youtubeanalytics.googleapis.com/v2/reports",token,{"ids":"channel==MINE","startDate":start.isoformat(),"endDate":end.isoformat(),"metrics":"estimatedMinutesWatched,averageViewDuration,engagedViews","filters":"video=="+native})
          if yt.get("rows"):metrics=dict(zip([x["name"] for x in yt["columnHeaders"]],yt["rows"][0]))
        except requests.HTTPError as exc:
          print("Analytics report not available for video (status only):",exc.response.status_code)
        row={"owner_id":owner,"platform":"youtube","video_id":item["video_id"],"measured_at":dt.date.today().isoformat(),"views":int(stats.get("viewCount",0)),"likes":int(stats.get("likeCount",0)),"comments":int(stats.get("commentCount",0)),"watch_minutes":metrics.get("estimatedMinutesWatched"),"average_view_duration":metrics.get("averageViewDuration"),"engaged_views":metrics.get("engagedViews")}
        api("POST","social_video_metrics",body=row,prefer="resolution=merge-duplicates,return=minimal")
        print("Saved metric snapshot for video")
      except Exception as e:print("Metrics query failed:",type(e).__name__)
  return 0
if __name__=="__main__":sys.exit(run())
