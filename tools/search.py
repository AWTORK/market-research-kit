"""One search command for every research agent: cache first, then free providers, paid last.

Usage:
  python tools/search.py "query" [--n 10] [--json] [--fresh] [--provider brave|tavily|serpapi]
  python tools/search.py --usage          # calls used this month per provider

Order: 7-day cache -> Brave (free tier) -> Tavily (free tier) -> SerpApi.
A provider is skipped when its key is missing, its monthly cap is reached, or it errors.
Keys come from .env: BRAVE_API_KEY, TAVILY_API_KEY, SERPAPI_API_KEY.
"""
import argparse, hashlib, json, os, re, sys, time, urllib.parse, urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache" / "search"
USAGE = ROOT / ".cache" / "search_usage.json"
CACHE_DAYS = 7
CAPS = {"brave": 1900, "tavily": 950, "serpapi": 240}  # stay under free monthly limits
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def env():
    out = {k: v for k, v in os.environ.items() if k.endswith(("_API_KEY", "_TOKEN"))}
    p = ROOT / ".env"
    if p.exists():
        for line in p.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                if v.strip():
                    out.setdefault(k.strip(), v.strip().strip('"'))
    return out


def usage_load():
    month = datetime.now().strftime("%Y-%m")
    try:
        u = json.loads(USAGE.read_text())
    except Exception:
        u = {}
    if u.get("month") != month:
        u = {"month": month}
    return u


def usage_bump(provider):
    u = usage_load()
    u[provider] = u.get(provider, 0) + 1
    USAGE.parent.mkdir(parents=True, exist_ok=True)
    USAGE.write_text(json.dumps(u))


def get(url, headers=None, data=None, timeout=30):
    req = urllib.request.Request(url, headers=headers or {}, data=data)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def brave(q, n, key):
    url = "https://api.search.brave.com/res/v1/web/search?" + urllib.parse.urlencode({"q": q, "count": min(n, 20)})
    d = get(url, {"Accept": "application/json", "X-Subscription-Token": key})
    return [{"title": r.get("title", ""), "url": r.get("url", ""), "snippet": re.sub(r"<[^>]+>", "", r.get("description", "")),
             "date": r.get("age", "")} for r in d.get("web", {}).get("results", [])]


def tavily(q, n, key):
    body = json.dumps({"api_key": key, "query": q, "max_results": min(n, 20)}).encode()
    d = get("https://api.tavily.com/search", {"Content-Type": "application/json"}, body)
    return [{"title": r.get("title", ""), "url": r.get("url", ""), "snippet": r.get("content", ""),
             "date": r.get("published_date", "")} for r in d.get("results", [])]


def serpapi(q, n, key):
    url = "https://serpapi.com/search.json?" + urllib.parse.urlencode({"q": q, "num": n, "api_key": key, "engine": "google"})
    d = get(url)
    return [{"title": r.get("title", ""), "url": r.get("link", ""), "snippet": r.get("snippet", ""),
             "date": r.get("date", "")} for r in d.get("organic_results", [])]


PROVIDERS = [("brave", "BRAVE_API_KEY", brave), ("tavily", "TAVILY_API_KEY", tavily), ("serpapi", "SERPAPI_API_KEY", serpapi)]


def search(q, n=10, fresh=False, only=None):
    CACHE.mkdir(parents=True, exist_ok=True)
    cf = CACHE / (hashlib.sha1(f"{q.lower().strip()}|{n}".encode()).hexdigest() + ".json")
    if not fresh and cf.exists() and time.time() - cf.stat().st_mtime < CACHE_DAYS * 86400:
        d = json.loads(cf.read_text(encoding="utf-8"))
        d["cached"] = True
        return d
    keys, used, errors = env(), usage_load(), []
    for name, keyname, fn in PROVIDERS:
        if only and name != only:
            continue
        key = keys.get(keyname)
        if not key:
            continue
        if used.get(name, 0) >= CAPS[name]:
            errors.append(f"{name}: monthly cap reached")
            continue
        try:
            results = fn(q, n, key)
            usage_bump(name)
            d = {"query": q, "provider": name, "results": results, "cached": False}
            cf.write_text(json.dumps(d), encoding="utf-8")
            return d
        except Exception as e:
            errors.append(f"{name}: {e}")
    return {"query": q, "provider": None, "results": [], "errors": errors}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query", nargs="?")
    ap.add_argument("--n", type=int, default=10)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--fresh", action="store_true")
    ap.add_argument("--provider", choices=[p[0] for p in PROVIDERS])
    ap.add_argument("--usage", action="store_true")
    a = ap.parse_args()
    if a.usage:
        u = usage_load()
        print(f"month {u['month']}: " + ", ".join(f"{p} {u.get(p, 0)}/{CAPS[p]}" for p in CAPS))
        return
    if not a.query:
        ap.error("query required")
    d = search(a.query, a.n, a.fresh, a.provider)
    if a.json:
        print(json.dumps(d, indent=2))
        return
    if not d["results"]:
        print("no results; " + ("; ".join(d.get("errors") or []) or "no provider keys set: add BRAVE_API_KEY, TAVILY_API_KEY or SERPAPI_API_KEY to .env"))
        return
    print(f"[{d['provider']}{', cached' if d.get('cached') else ''}]")
    for r in d["results"]:
        print(f"- {r['title']}\n  {r['url']}\n  {r['snippet'][:200]}")


if __name__ == "__main__":
    main()
