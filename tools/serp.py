#!/usr/bin/env python3
"""Google search through SerpApi (uses SERPAPI_API_KEY from the environment or .env; 250 free searches a month).
Use when the built-in web search is unavailable or rate limited. Each call costs one search.

  python tools/serp.py "cold email tools free tier 2026" [--n 10] [--json]
"""
import argparse, json, os, sys, urllib.parse, urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent


def key():
    if os.environ.get("SERPAPI_API_KEY"):
        return os.environ["SERPAPI_API_KEY"]
    f = ROOT / ".env"
    for line in (f.read_text(encoding="utf-8").splitlines() if f.exists() else []):
        if line.startswith("SERPAPI_API_KEY=") and line.split("=", 1)[1].strip():
            return line.split("=", 1)[1].strip().strip('"')
    sys.exit("SERPAPI_API_KEY missing: add it to .env (see .env.example)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query"); ap.add_argument("--n", type=int, default=10); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    q = urllib.parse.urlencode({"engine": "google", "q": a.query, "num": a.n, "api_key": key()})
    with urllib.request.urlopen(f"https://serpapi.com/search.json?{q}", timeout=90) as r:
        d = json.load(r)
    res = [{"title": x.get("title"), "link": x.get("link"), "snippet": x.get("snippet"), "date": x.get("date")} for x in d.get("organic_results", [])]
    if a.json:
        print(json.dumps(res, indent=2)); return
    for x in res:
        print(f"- {x['title']}\n  {x['link']}\n  {x.get('date') or ''} {x.get('snippet') or ''}")


if __name__ == "__main__":
    main()
