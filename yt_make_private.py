"""영상 하나를 비공개로만 바꾼다(삭제 안 함). 다른 status 값은 그대로 둔다."""
import os, sys, requests
vid = sys.argv[1]
tok = requests.post("https://oauth2.googleapis.com/token", data={"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"], "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).json()["access_token"]
H = {"Authorization": f"Bearer {tok}"}
v = requests.get("https://www.googleapis.com/youtube/v3/videos", params={"part": "status,snippet", "id": vid}, headers=H).json()["items"][0]
print("before:", v["snippet"]["title"], v["status"]["privacyStatus"])
st = {k: v["status"][k] for k in ("privacyStatus", "license", "embeddable", "publicStatsViewable", "selfDeclaredMadeForKids", "containsSyntheticMedia") if k in v["status"]}
st["privacyStatus"] = "private"
r = requests.put("https://www.googleapis.com/youtube/v3/videos", params={"part": "status"}, headers=H, json={"id": vid, "status": st})
print("after:", r.status_code, r.json().get("status", r.text[:300]))
