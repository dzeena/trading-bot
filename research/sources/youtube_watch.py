"""List new videos from the YouTube channels in research/sources/youtube_channels.json.

Reads each channel's public RSS feed (www.youtube.com, allowed in the research environment) and prints
videos not yet listed in research/sources/youtube_seen.json. Transcripts are NOT available from the
research environment (YouTube redirects caption requests to a blocked host), so the research run works
from the title and description and tests the standard, documented version of the strategy they name.

  python3 research/sources/youtube_watch.py          # print new videos
  python3 research/sources/youtube_watch.py --mark   # also record them as seen (do this after logging them)
"""
import json, re, sys, urllib.request
from pathlib import Path
from html import unescape

HERE = Path(__file__).resolve().parent
CHANNELS = json.loads((HERE / "youtube_channels.json").read_text())
SEEN_F = HERE / "youtube_seen.json"
seen = json.loads(SEEN_F.read_text()) if SEEN_F.exists() else {}

new = []
for ch in CHANNELS:
    url = f"https://www.youtube.com/feeds/videos.xml?channel_id={ch['channel_id']}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    try:
        xml = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "ignore")
    except Exception as e:
        print(f"{ch['name']}: feed failed ({e})")
        continue
    for e in re.findall(r"<entry>(.*?)</entry>", xml, re.S):
        vid = re.search(r"<yt:videoId>(.*?)<", e).group(1)
        if vid in seen:
            continue
        title = unescape(re.search(r"<title>(.*?)</title>", e).group(1))
        date = re.search(r"<published>(.*?)<", e).group(1)[:10]
        desc = re.search(r"<media:description>(.*?)</media:description>", e, re.S)
        desc = unescape(desc.group(1)).replace("\n", " ")[:300] if desc else ""
        new.append({"id": vid, "channel": ch["name"], "date": date, "title": title, "desc": desc})

if not new:
    print("No new videos.")
for v in new:
    print(f"{v['date']} [{v['channel']}] {v['title']}  https://youtu.be/{v['id']}\n    {v['desc']}")
if "--mark" in sys.argv:
    for v in new:
        seen[v["id"]] = {"channel": v["channel"], "date": v["date"], "title": v["title"], "outcome": "see LOG"}
    SEEN_F.write_text(json.dumps(seen, indent=1, ensure_ascii=False) + "\n")
    print(f"marked {len(new)} as seen")
