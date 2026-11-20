"""MyHealthfinder topic search (ODPHP, health.gov; free JSON, no key).

Plain-language consumer health topics from the U.S. Office of Disease
Prevention and Health Promotion. A post links the topic page and says what it
covers in the owner's words; it never quotes a figure the topic page does not
state, and never presents the topic as the practice's own advice.

    rows = parse(fetch("teeth"))   # [{"id", "title", "url", "category", "updated", ...}]
"""
from __future__ import annotations

import datetime as dt
import json
import urllib.parse

from .. import _http

URL = "https://odphp.health.gov/myhealthfinder/api/v4/topicsearch.json"
FIXTURE = "myhealthfinder-teeth.json"
SOURCE = "MyHealthfinder, Office of Disease Prevention and Health Promotion (health.gov)"


def fetch(keyword: str = "teeth", lang: str = "en") -> bytes:
    query = urllib.parse.urlencode({"keyword": keyword, "lang": lang})
    return _http.get_bytes(f"{URL}?{query}")


def parse(raw: bytes) -> list[dict]:
    result = json.loads(raw).get("Result") or {}
    resources = (result.get("Resources") or {}).get("Resource") or []
    out = []
    for r in resources:
        if r.get("Type") != "Topic":
            continue
        stamp = str(r.get("LastUpdate") or "").strip()
        updated = (dt.datetime.fromtimestamp(int(stamp), dt.timezone.utc).date().isoformat()
                   if stamp.isdigit() else "")
        out.append({"id": str(r.get("Id", "")), "title": r.get("Title", ""),
                    "url": r.get("AccessibleVersion", ""), "category": r.get("Categories", ""),
                    "updated": updated, "image_alt": r.get("ImageAlt", ""), "source": SOURCE})
    return out


def check(rows: list[dict]) -> list[str]:
    if not rows:
        return ["no topics returned (the search changed or the keyword found nothing)"]
    bad = [r["id"] for r in rows if not (r["title"] and r["url"].startswith("https://"))]
    return [f"topics without title or https URL: {bad}"] if bad else []
