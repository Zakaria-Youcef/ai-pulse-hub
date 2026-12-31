import json
import os
import urllib.request
from datetime import datetime, timezone

DEALS_FILE = "content/deals/deals.json"
SPONSORS_FILE = "content/sponsors/sponsors.json"


def check_url(url, timeout=10):
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(
            url,
            method=method,
            headers={"User-Agent": "AI-Pulse-Hub-LinkChecker/1.0"},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.status
        except Exception:
            if method == "GET":
                return 0
    return 0


def main():
    if os.path.exists(DEALS_FILE):
        with open(DEALS_FILE, "r", encoding="utf-8") as f:
            deals = json.load(f)
        broken = 0
        for deal in deals:
            if deal.get("status") == "draft":
                continue
            code = check_url(deal.get("url", ""))
            if code == 0 or code >= 400:
                deal["status"] = "broken"
                broken += 1
        with open(DEALS_FILE, "w", encoding="utf-8") as f:
            json.dump(deals, f, indent=2, ensure_ascii=False)
        print(f"Link check complete. Flagged broken: {broken}")

    if os.path.exists(SPONSORS_FILE):
        today = datetime.now(timezone.utc).date().isoformat()
        with open(SPONSORS_FILE, "r", encoding="utf-8") as f:
            sponsors = json.load(f)
        expired = 0
        for sp in sponsors:
            ends_at = sp.get("endsAt")
            if ends_at and ends_at < today and sp.get("active"):
                sp["active"] = False
                expired += 1
        with open(SPONSORS_FILE, "w", encoding="utf-8") as f:
            json.dump(sponsors, f, indent=2, ensure_ascii=False)
        print(f"Sponsor expiry check complete. Deactivated: {expired}")


if __name__ == "__main__":
    main()
