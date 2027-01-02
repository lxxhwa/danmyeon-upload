"""유튜브 채널·편별 숫자와 인스타 계정 숫자를 읽기만 한다."""
import json, os, re, requests

posted = {**json.load(open("posted.json")), **json.load(open("posted_long.json"))}
at = requests.post("https://oauth2.googleapis.com/token", data={
    "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
    "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).json()
H = {"Authorization": f"Bearer {at.get('access_token')}"}
print("scope:", at.get("scope"))
ch = requests.get("https://www.googleapis.com/youtube/v3/channels",
                  params={"part": "statistics,snippet", "mine": "true"}, headers=H).json()
for c in ch.get("items", []) or [ch]:
    print("채널", c.get("snippet", {}).get("title"), json.dumps(c.get("statistics", c), ensure_ascii=False))

ids = {}
for k, v in posted.items():
    m = re.search(r"(?:shorts/|v=|be/)([\w-]{11})", str(v.get("youtube", "")))
    if m: ids[m.group(1)] = k
keys = list(ids)
for i in range(0, len(keys), 50):
    r = requests.get("https://www.googleapis.com/youtube/v3/videos",
                     params={"part": "statistics,snippet,contentDetails", "id": ",".join(keys[i:i + 50])}, headers=H).json()
    for it in r.get("items", []) or [r]:
        if "id" not in it: print(it); break
        s = it["statistics"]
        print("편", ids[it["id"]], it["snippet"]["publishedAt"][:10], it["contentDetails"]["duration"],
              "조회", s.get("viewCount"), "좋아요", s.get("likeCount"), "댓글", s.get("commentCount"))

uid, tok = os.environ["IG_USER_ID"], os.environ["IG_TOKEN"]
base = "https://graph.facebook.com/v21.0" if tok.startswith("EAA") else "https://graph.instagram.com"
print("인스타", requests.get(f"{base}/{uid}", params={"fields": "username,followers_count,media_count", "access_token": tok}).json())
