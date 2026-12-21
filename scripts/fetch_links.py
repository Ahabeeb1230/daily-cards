"""Nightly: pull new items from the sources in feeds.json into app/data/links.json.
Only titles, links, publisher-provided descriptions, and (for Wikipedia, CC BY-SA)
the article's own summary are stored. Nothing is generated."""
import datetime, json, os, re, sys, urllib.request, urllib.error
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = json.load(open(os.path.join(ROOT, "scripts", "feeds.json")))
OUT = os.path.join(ROOT, "app", "data", "links.json")
UA = {"User-Agent": "daily-cards/1.0 (personal reading feed)"}

def get(url, method="GET"):
    req = urllib.request.Request(url, headers=UA, method=method)
    return urllib.request.urlopen(req, timeout=30)

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k): return None
no_redirect = urllib.request.build_opener(NoRedirect)

def is_short(video_id):
    """youtube.com/shorts/ID answers 200 for a Short and redirects for a normal video."""
    try:
        r = no_redirect.open(urllib.request.Request(f"https://www.youtube.com/shorts/{video_id}", headers=UA, method="HEAD"), timeout=20)
        return r.status == 200
    except urllib.error.HTTPError as e:
        return False
    except Exception:
        return False

def channel_id(handle):
    html = get(f"https://www.youtube.com/{handle}").read().decode("utf-8", "ignore")
    m = re.search(r'"channelId":"(UC[\w-]{22})"', html) or re.search(r'channel/(UC[\w-]{22})', html)
    return m.group(1) if m else None

def youtube(src, keep):
    cid = channel_id(src["handle"])
    if not cid:
        print("could not resolve", src["handle"], file=sys.stderr); return []
    root = ET.fromstring(get(f"https://www.youtube.com/feeds/videos.xml?channel_id={cid}").read())
    ns = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015", "m": "http://search.yahoo.com/mrss/"}
    items = []
    for e in root.findall("a:entry", ns):
        vid = e.find("yt:videoId", ns).text
        if is_short(vid): continue
        desc = (e.findtext("m:group/m:description", "", ns) or "").strip().split("\n")[0][:220]
        items.append({"t": e.findtext("a:title", "", ns), "u": f"https://www.youtube.com/watch?v={vid}",
                      "src": src["name"], "cat": src["cat"], "d": e.findtext("a:published", "", ns)[:10], "x": desc})
        if len(items) >= keep: break
    return items

def rss(src, keep):
    root = ET.fromstring(get(src["url"]).read())
    items = []
    for it in root.iter("item"):
        desc = re.sub(r"<[^>]+>", "", it.findtext("description", "") or "").strip()[:220]
        items.append({"t": it.findtext("title", ""), "u": it.findtext("link", ""), "src": src["name"], "cat": src["cat"],
                      "d": (it.findtext("pubDate", "") or "")[:16], "x": desc})
        if len(items) >= keep: break
    return items

def wikipedia_featured(days=7):
    items = []
    today = datetime.date.today()
    for k in range(days):
        d = today - datetime.timedelta(days=k)
        try:
            j = json.load(get(f"https://api.wikimedia.org/feed/v1/wikipedia/en/featured/{d:%Y/%m/%d}"))
        except Exception as e:
            print("wiki", d, e, file=sys.stderr); continue
        tfa = j.get("tfa")
        if not tfa: continue
        items.append({"t": tfa["titles"]["normalized"], "u": tfa["content_urls"]["mobile"]["page"], "src": "Wikipedia",
                      "cat": "history", "d": d.isoformat(), "p": [p for p in tfa.get("extract", "").split("\n") if p.strip()],
                      "lic": "Text from Wikipedia, CC BY-SA 4.0"})
    return items

def main():
    old = []
    if os.path.exists(OUT):
        try: old = json.load(open(OUT))
        except Exception: old = []
    keep = CFG.get("keep_per_source", 15)
    new = []
    for s in CFG.get("youtube", []):
        try: new += youtube(s, keep)
        except Exception as e: print("youtube", s["handle"], e, file=sys.stderr)
    for s in CFG.get("rss", []):
        try: new += rss(s, keep)
        except Exception as e: print("rss", s.get("url"), e, file=sys.stderr)
    if CFG.get("wikipedia_featured"): new += wikipedia_featured()
    seen, merged = set(), []
    for it in new + old:
        if it["u"] in seen: continue
        seen.add(it["u"]); merged.append(it)
    merged.sort(key=lambda x: x.get("d", ""), reverse=True)
    json.dump(merged[:200], open(OUT, "w"), ensure_ascii=False, indent=0)
    print(f"links.json: {len(merged[:200])} items ({len(new)} fetched)")

main()
