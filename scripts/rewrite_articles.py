import json
import os
import re
import urllib.request
from datetime import datetime, timezone

DEALS_FILE = "content/deals/deals.json"
ARTICLES_DIR = "content/articles"
BANNED_WORDS = ["elevate", "seamless", "unleash", "next-gen", "next gen", "game-changer"]


def slugify(text):
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:60] or "ai-brief"


def call_gemini(prompt, api_key):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.4},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    candidates = data.get("candidates") or []
    parts = (candidates[0].get("content") or {}).get("parts") or []
    return "\n".join(p.get("text", "") for p in parts).strip()


def sanitize_copy(text):
    for word in BANNED_WORDS:
        text = re.sub(rf"\b{re.escape(word)}\b", "practical", text, flags=re.IGNORECASE)
    return text


def main():
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("GEMINI_API_KEY not set; skipping article synthesis.")
        return

    os.makedirs(ARTICLES_DIR, exist_ok=True)
    if not os.path.exists(DEALS_FILE):
        return

    with open(DEALS_FILE, "r", encoding="utf-8") as f:
        deals = json.load(f)

    targets = [d for d in deals if d.get("status") in ("draft", "active")][:3]
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    for deal in targets:
        slug = f"{now_iso}-{slugify(deal['title'])}"
        out_path = os.path.join(ARTICLES_DIR, f"{slug}.md")
        if os.path.exists(out_path):
            continue

        prompt = (
            "Write a concise, original Markdown blog brief for an AI tools and deals site. "
            "Do NOT paraphrase the source line-by-line. Use no emojis and avoid hype clichés "
            "(elevate, seamless, unleash, next-gen). Include: "
            "1) Short TL;DR (3 bullets), 2) What it does, 3) The real catch / limits, 4) Who should skip it. "
            f"Title: {deal['title']}\nSource: {deal['source']}\nURL: {deal['url']}\nBadge: {deal.get('badge', 'Free')}"
        )
        try:
            body = sanitize_copy(call_gemini(prompt, api_key))
        except Exception as exc:
            print(f"Synthesis failed for {deal['title']}: {exc}")
            continue

        frontmatter = (
            "---\n"
            f'title: "{deal["title"].replace(chr(34), "")}"\n'
            "draft: true\n"
            f'publishedAt: "{now_iso}"\n'
            f'sourceUrl: "{deal["url"]}"\n'
            f'badge: "{deal.get("badge", "Free Forever")}"\n'
            "---\n\n"
        )
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(frontmatter + body + "\n")
        print(f"Created draft article: {out_path}")


if __name__ == "__main__":
    main()
