#!/usr/bin/env python3
"""Hourly, source-grounded niche signals for Outdoor Studio.
This is an RSS discovery collector, NOT a ChatGPT session, story writer, or video renderer.
No third-party article bodies or source videos are copied.
"""
import datetime as dt
import json
import pathlib
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[1]
CONFIG = ROOT / "data" / "research_config.json"
OUT = ROOT / "data" / "hourly_research.json"
MAX_ITEMS = 20

def text(node, name):
    return (node.findtext(name) or "").strip()

def main():
    settings = json.loads(CONFIG.read_text(encoding="utf-8"))
    niche = str(settings.get("niche", "outdoor cooking ASMR"))[:120]
    queries = [str(q).strip()[:110] for q in settings.get("queries", []) if str(q).strip()][:4]
    if not queries:
        raise SystemExit("No niche research queries configured")
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    seen = set()
    items = []
    errors = []
    for query in queries:
        url = "https://news.google.com/rss/search?" + urllib.parse.urlencode(
            {"q": query, "hl": "en-US", "gl": "US", "ceid": "US:en"}
        )
        try:
            request = urllib.request.Request(
                url,
                headers={"User-Agent": "OutdoorStudioResearch/1.0 (RSS metadata only)",
                         "Accept": "application/rss+xml,application/xml,text/xml"}
            )
            with urllib.request.urlopen(request, timeout=20) as response:
                document = response.read(600000)
            root = ET.fromstring(document)
            for item in root.findall("./channel/item")[:12]:
                title = text(item, "title")[:240]
                link = text(item, "link")[:1200]
                if not title or not link or link in seen:
                    continue
                seen.add(link)
                items.append({
                    "title": title,
                    "source_url": link,
                    "published_at": text(item, "pubDate")[:100],
                    "source_name": text(item, "source")[:120],
                    "matched_query": query,
                    "evidence_level": "rss_metadata_only",
                    "fact_checked": False,
                })
                if len(items) >= MAX_ITEMS:
                    break
        except (urllib.error.URLError, TimeoutError, ET.ParseError, OSError, ValueError) as exc:
            errors.append({"query": query, "error_type": type(exc).__name__})
        if len(items) >= MAX_ITEMS:
            break
    if not items:
        # Do not silently overwrite good findings with an empty or fabricated dataset.
        raise SystemExit("No RSS signals found; last successful snapshot remains. Errors: " + str(errors))
    snapshot = {
        "schema_version": "outdoor-hourly-research-v1",
        "collected_at": now,
        "niche": niche,
        "status": "signals_collected",
        "production_fit_status": "needs_editorial_review",
        "items": items,
        "errors": errors,
        "source_limitations": "RSS titles and source links only. Not a source-video breakdown; articles and claims unverified. Evaluate the opening frame, observable motion, visible result and edit cue before scripting.",
        "workflow": {
            "research": "rss_metadata_collected",
            "script": "blocked_no_connected_ai_model",
            "storyboard": "blocked_no_connected_ai_model",
            "video": "blocked_no_render_worker",
            "final_review": "not_ready",
            "publishing": "requires_explicit_final_video_approval",
        },
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Collected {len(items)} RSS signals for {niche}; errors={len(errors)}")
    print("No script, storyboard, video generation, or publishing was performed.")

if __name__ == "__main__":
    main()
