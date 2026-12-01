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
def encrypt(v):
  iv=os.urandom(12);b=AESGCM(decode(ENC)).encrypt(iv,json.dumps(v).encode(),None)
  return base64.urlsafe_b64encode(iv).decode().rstrip("=")+"."+base64.urlsafe_b64encode(b).decode().rstrip("=")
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
  # TikTok Display API gives public owned-video engagement, not watch-time retention.
  # Requires an approved Display API app with video.list and an authorized account.
  tikcreds=api("GET","social_oauth_tokens",{"platform":"eq.tiktok","select":"owner_id,encrypted_token"})
  for cred in tikcreds:
    owner=cred["owner_id"]
    try:
      token=decrypt(cred["encrypted_token"])
      refresh=token.get("refresh_token")
      if not refresh:continue
      rr=requests.post("https://open.tiktokapis.com/v2/oauth/token/",data={"client_key":os.environ.get("TIKTOK_CLIENT_KEY",""),"client_secret":os.environ.get("TIKTOK_CLIENT_SECRET",""),"grant_type":"refresh_token","refresh_token":refresh},timeout=30)
      rr.raise_for_status();updated=rr.json();access=updated["access_token"];token.update(updated)
      api("PATCH","social_oauth_tokens",{"owner_id":"eq."+owner,"platform":"eq.tiktok"},body={"encrypted_token":encrypt(token),"expires_at":(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=int(updated.get("expires_in",3600)))).isoformat()})
      records=api("GET","publication_records",{"owner_id":"eq."+owner,"platform":"eq.tiktok","status":"eq.published","select":"video_id,external_post_id","limit":"20"})
      idmap={row["external_post_id"]:row["video_id"] for row in records if row["external_post_id"]}
      if not idmap:continue
      ids=list(idmap)[:20]
      response=requests.post("https://open.tiktokapis.com/v2/video/query/",params={"fields":"id,view_count,like_count,comment_count,share_count"},headers={"Authorization":"Bearer "+access,"Content-Type":"application/json"},json={"filters":{"video_ids":ids}},timeout=30)
      response.raise_for_status()
      for video in response.json().get("data",{}).get("videos",[]):
        if video.get("id") not in idmap:continue
        row={"owner_id":owner,"platform":"tiktok","video_id":idmap[video["id"]],"measured_at":dt.date.today().isoformat(),"views":int(video.get("view_count",0)),"likes":int(video.get("like_count",0)),"comments":int(video.get("comment_count",0)),"shares":int(video.get("share_count",0))}
        api("POST","social_video_metrics",body=row,prefer="resolution=merge-duplicates,return=minimal")
        print("Saved TikTok public engagement snapshot")
    except Exception as e:print("TikTok metrics unavailable:",type(e).__name__)
  return 0
if __name__=="__main__":sys.exit(run())
