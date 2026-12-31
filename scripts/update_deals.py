import hashlib
import json
import os
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from urllib.parse import urlparse

SOURCES_FILE = "content/config/sources.json"
AFFILIATES_FILE = "content/config/affiliates.json"
DEALS_FILE = "content/deals/deals.json"

DEAL_KEYWORDS = [
    "free", "trial", "credits", "open source", "open-source",
    "lifetime", "deal", "promo", "api", "tier", "beta",
]


def load_json(path, default):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    return default


def fetch_feed(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": "AI-Pulse-Hub-Bot/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def match_affiliate(url, affiliates):
    host = (urlparse(url).hostname or "").lower().removeprefix("www.")
    for item in affiliates:
        if not item.get("active"):
            continue
        domain = (item.get("domain") or "").lower().removeprefix("www.")
        if domain and (host == domain or host.endswith("." + domain)):
            return item.get("refUrl") or url, item.get("promoCode"), True
    return url, None, False


def parse_entries(xml_bytes, source):
    items = []
    root = ET.fromstring(xml_bytes)
    for elem in root.iter():
        if elem.tag.endswith(("item", "entry")):
            title = link = ""
            for child in elem:
                tag = child.tag.split("}")[-1]
                if tag == "title" and child.text:
                    title = " ".join(child.text.split())
                elif tag == "link":
                    link = (child.attrib.get("href") or (child.text or "")).strip()
            if title and link:
                is_deal = any(kw in title.lower() for kw in DEAL_KEYWORDS)
                digest = hashlib.sha256(link.encode("utf-8")).hexdigest()[:10]
                slug = f"{source['id']}-{digest}"
                items.append({
                    "id": f"deal-{digest}",
                    "slug": slug,
                    "title": title[:140],
                    "url": link,
                    "source": source["name"],
                    "badge": "API Credits" if "api" in title.lower() else ("Open Source" if "open source" in title.lower() else ("No Card Trial" if is_deal else "Free Forever")),
                    "summary": f"Discovered via {source['name']}. Verify current tier terms before signing up.",
                    "catch": "Pending manual verification of limits and card requirements.",
                    "promoCode": None,
                    "isAffiliate": False,
                    "verifiedAt": datetime.now(timezone.utc).isoformat(),
                    "status": "draft",
                })
    return items


def main():
    sources = load_json(SOURCES_FILE, [])
    affiliates = load_json(AFFILIATES_FILE, [])
    existing = load_json(DEALS_FILE, [])

    seen_urls = {item.get("url") for item in existing if item.get("url")}
    new_items = []

    for src in sources:
        if not src.get("enabled"):
            continue
        try:
            raw = fetch_feed(src["url"], timeout=src.get("timeoutSec", 15))
            for entry in parse_entries(raw, src):
                if entry["url"] in seen_urls:
                    continue
                final_url, promo_code, is_aff = match_affiliate(entry["url"], affiliates)
                entry["url"] = final_url
                entry["promoCode"] = promo_code
                entry["isAffiliate"] = is_aff
                new_items.append(entry)
                seen_urls.add(entry["url"])
        except Exception as exc:
            print(f"Skipping {src.get('name', src.get('id'))}: {exc}")

    curated = [d for d in existing if d.get("source") == "Curated" or d.get("status") == "active"]
    others = [d for d in existing if d not in curated]
    merged = (new_items + curated + others)[:200]

    with open(DEALS_FILE, "w", encoding="utf-8") as f:
        json.dump(merged, f, indent=2, ensure_ascii=False)
    print(f"Added {len(new_items)} draft items. Total saved: {len(merged)}")


if __name__ == "__main__":
    main()
