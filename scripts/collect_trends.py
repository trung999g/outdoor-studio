#!/usr/bin/env python3
"""Collect public Google Trends RSS signals, without API secrets or scraping pages.
Only short trend metadata is stored; not article bodies or protected content.
"""
import datetime as dt
import json
import pathlib
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

OUT = pathlib.Path(__file__).resolve().parents[1] / "data" / "trends.json"
COUNTRIES = ("VN", "US")
HT = "{https://trends.google.com/trending/rss}"
NOW = dt.datetime.now(dt.timezone.utc).isoformat()
items = []
errors = []
for country in COUNTRIES:
    url = "https://trends.google.com/trending/rss?geo=" + country
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "OutdoorStudioResearch/0.1 (+https://github.com/trung999g/outdoor-studio)", "Accept": "application/rss+xml, application/xml, text/xml"})
        with urllib.request.urlopen(req, timeout=25) as res:
            payload = res.read(512000)
        root = ET.fromstring(payload)
        for item in root.findall("./channel/item")[:20]:
            title = (item.findtext("title") or "").strip()
            if not title:
                continue
            items.append({
                "query": title[:180],
                "country": country,
                "approx_traffic": (item.findtext(HT + "approx_traffic") or "").strip()[:50],
                "published_at": (item.findtext("pubDate") or "").strip()[:100],
                "source": "Google Trends Trending Now RSS",
                "source_url": url
            })
    except (urllib.error.URLError, TimeoutError, ET.ParseError, OSError) as exc:
        errors.append({"country": country, "error": type(exc).__name__})
OUT.parent.mkdir(parents=True, exist_ok=True)
if not items:
    print("No feeds available; keeping existing snapshot", errors)
    raise SystemExit(1)
snapshot = {"collected_at": NOW, "note": "Signals are search trends, not validated video niches or revenue estimates.", "countries": list(COUNTRIES), "items": items, "errors": errors}
OUT.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"Saved {len(items)} trend signals to {OUT}; failures: {errors}")
