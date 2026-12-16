"""최근 쇼츠들의 상태·유입 경로·유지율을 비교한다(조회 0 원인 찾기). 읽기만 한다."""
import json, os, datetime, requests
at = requests.post("https://oauth2.googleapis.com/token", data={"client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"], "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"}).json()
print("scope:", at.get("scope"))
H = {"Authorization": f"Bearer {at['access_token']}"}
def yt(u, **p): return requests.get("https://www.googleapis.com/youtube/v3/" + u, params=p, headers=H).json()
def an(**p):
    r = requests.get("https://youtubeanalytics.googleapis.com/v2/reports", params={"ids": "channel==MINE", **p}, headers=H).json()
    return r
up = yt("channels", part="contentDetails", mine="true")["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
ids = [i["contentDetails"]["videoId"] for i in yt("playlistItems", part="contentDetails", maxResults=14, playlistId=up)["items"]]
vs = yt("videos", part="snippet,status,contentDetails,statistics,processingDetails,fileDetails,recordingDetails,topicDetails", id=",".join(ids))["items"]
today = datetime.date.today().isoformat()
for v in vs:
    vid, sn, st, cd = v["id"], v["snippet"], v["status"], v["contentDetails"]
    fd = v.get("fileDetails", {}); vstr = (fd.get("videoStreams") or [{}])[0]; astr = (fd.get("audioStreams") or [{}])[0]
    print("\n=====", vid, sn["title"][:40])
    print(json.dumps({"published": sn["publishedAt"], "status": st, "duration": cd.get("duration"), "def": cd.get("definition"),
        "region": cd.get("regionRestriction"), "rating": cd.get("contentRating"), "licensed": cd.get("licensedContent"),
        "stats": v.get("statistics"), "proc": v.get("processingDetails"), "tags": sn.get("tags"), "cat": sn.get("categoryId"),
        "lang": sn.get("defaultLanguage"), "audioLang": sn.get("defaultAudioLanguage"), "topics": v.get("topicDetails"),
        "file": [fd.get("fileName"), fd.get("fileSize"), vstr.get("widthPixels"), vstr.get("heightPixels"), vstr.get("frameRateFps"), vstr.get("codec"), vstr.get("bitrateBps"), astr.get("codec"), astr.get("channelCount")],
        "desc": sn.get("description", "")[:300]}, ensure_ascii=False))
    start = sn["publishedAt"][:10]
    for name, p in [
        ("총합", dict(metrics="views,engagedViews,averageViewDuration,averageViewPercentage,likes,subscribersGained")),
        ("유입", dict(metrics="views,engagedViews", dimensions="insightTrafficSourceType")),
        ("쇼츠 넘김", dict(metrics="views", dimensions="creatorContentType")),
        ("국가", dict(metrics="views", dimensions="country", sort="-views", maxResults=5)),
        ("일별", dict(metrics="views,engagedViews", dimensions="day")),
    ]:
        r = an(startDate=start, endDate=today, filters=f"video=={vid}", **p)
        print(" ", name, r.get("rows", r.get("error", {}).get("message", r)))
    r = an(startDate=start, endDate=today, filters=f"video=={vid}", metrics="audienceWatchRatio,relativeRetentionPerformance", dimensions="elapsedVideoTimeRatio")
    rows = r.get("rows") or []
    print("  유지율", [[x[0], round(x[1], 2), round(x[2], 2)] for x in rows if x[0] in (0.01, 0.05, 0.1, 0.2, 0.5, 0.9, 1.0)] or r.get("error", {}).get("message", r))
