#!/usr/bin/env python3
"""Grade the research APIs whose keys are in .env (or the environment). Never prints key values.

  python tools/grade_apis.py            # test every service that has a key, write API-SCORECARD.md
  python tools/grade_apis.py --only exa tavily

Each service gets: auth check, remaining free quota (where the API reports it), latency, and a
benchmark task. The search engines (Exa, Tavily, SerpApi) all answer the same query so their
results can be compared: result count, distinct domains, primary sources, and overlap.
Cost of one full run: about 1 SerpApi search, 2 Tavily credits, 1-2 Firecrawl credits, 1 Exa
search, 0 Apify credit (catalog lookup only), 1 Product Hunt query.
"""
import argparse, datetime as dt, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
QUERY = "best habit tracker app 2026"
SCRAPE_URL = "https://linear.app/pricing"
SIMILAR_URL = "https://linear.app"
PRIMARY_HINTS = ("reddit.com", "news.ycombinator.com", "apps.apple.com", "play.google.com", "github.com",
                 "g2.com", "capterra.com", "trustpilot.com", "sec.gov", "census.gov")


def load_env():
    keys = {k: v for k, v in os.environ.items() if k.endswith(("_API_KEY", "_TOKEN"))}
    f = ROOT / ".env"
    for line in (f.read_text(encoding="utf-8").splitlines() if f.exists() else []):
        m = re.match(r"^\s*([A-Z_]+)=(.*)$", line)
        if m and m.group(2).strip().strip('"'):
            keys[m.group(1)] = m.group(2).strip().strip('"')
    return keys


def call(url, data=None, headers=None, method=None):
    body = json.dumps(data).encode() if data is not None else None
    h = {"User-Agent": "market-research-grader/1.0", **({"Content-Type": "application/json"} if body else {}), **(headers or {})}
    req = urllib.request.Request(url, data=body, headers=h, method=method or ("POST" if body else "GET"))
    t = time.time()
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            txt = r.read().decode("utf-8", errors="replace")
            return r.status, json.loads(txt) if txt.strip().startswith(("{", "[")) else txt, time.time() - t
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", errors="replace")[:300], time.time() - t
    except Exception as e:
        return 0, str(e)[:300], time.time() - t


def domains(urls):
    return [urllib.parse.urlparse(u).netloc.replace("www.", "") for u in urls if u]


def search_summary(urls):
    d = domains(urls)
    return {"results": len(urls), "distinct_domains": len(set(d)),
            "primary_sources": sum(any(h in u for h in PRIMARY_HINTS) for u in urls), "domains": d[:10]}


# ---------------- services ----------------

def g_serpapi(k):
    out = {}
    s, acct, _ = call(f"https://serpapi.com/account.json?api_key={k}")
    out["auth"] = s == 200
    if s == 200:
        out["plan"] = acct.get("plan_name")
        out["quota_left"] = f"{acct.get('total_searches_left')} searches left this month (limit {acct.get('searches_per_month')})"
    s, r, lat = call("https://serpapi.com/search.json?" + urllib.parse.urlencode(
        {"engine": "google", "q": QUERY, "num": 10, "api_key": k}))
    out["latency_s"] = round(lat, 2)
    if s == 200:
        urls = [x.get("link") for x in r.get("organic_results", [])]
        out["search"] = search_summary(urls)
        out["urls"] = urls
    s2, t, lat2 = call("https://serpapi.com/search.json?" + urllib.parse.urlencode(
        {"engine": "google_trends", "q": "ai receptionist", "data_type": "RELATED_QUERIES", "geo": "US", "api_key": k}))
    rising = (t.get("related_queries", {}).get("rising") if s2 == 200 and isinstance(t, dict) else None) or []
    out["trends_related"] = f"{len(rising)} rising queries, e.g. {', '.join(x['query'] for x in rising[:4])}" if rising else f"failed ({s2})"
    return out


def g_tavily(k):
    out = {}
    s, r, lat = call("https://api.tavily.com/search", {"query": QUERY, "max_results": 10, "search_depth": "basic"},
                     {"Authorization": f"Bearer {k}"})
    out["auth"] = s == 200
    out["latency_s"] = round(lat, 2)
    if s == 200:
        urls = [x.get("url") for x in r.get("results", [])]
        out["search"] = search_summary(urls)
        out["urls"] = urls
    else:
        out["error"] = str(r)[:200]
    s, u, _ = call("https://api.tavily.com/usage", headers={"Authorization": f"Bearer {k}"})
    if s == 200 and isinstance(u, dict):
        key = u.get("key", u)
        out["quota_left"] = f"used {key.get('usage')} of {key.get('limit') or 'plan limit'}"
    return out


def g_exa(k):
    out = {}
    s, r, lat = call("https://api.exa.ai/search", {"query": QUERY, "numResults": 10, "type": "auto"}, {"x-api-key": k})
    out["auth"] = s == 200
    out["latency_s"] = round(lat, 2)
    if s == 200:
        urls = [x.get("url") for x in r.get("results", [])]
        out["search"] = search_summary(urls)
        out["urls"] = urls
        if r.get("costDollars"):
            out["cost_this_call"] = r["costDollars"].get("total")
    else:
        out["error"] = str(r)[:200]
    s, r2, _ = call("https://api.exa.ai/findSimilar", {"url": SIMILAR_URL, "numResults": 8}, {"x-api-key": k})
    if s == 200:
        out["find_similar"] = ", ".join(domains([x.get("url") for x in r2.get("results", [])]))
    return out


def g_firecrawl(k):
    out = {}
    h = {"Authorization": f"Bearer {k}"}
    s, c, _ = call("https://api.firecrawl.dev/v2/team/credit-usage", headers=h)
    out["auth"] = s == 200
    if s == 200 and isinstance(c, dict):
        out["quota_left"] = f"{(c.get('data') or {}).get('remaining_credits')} credits left"
    s, r, lat = call("https://api.firecrawl.dev/v2/scrape", {"url": SCRAPE_URL, "formats": ["markdown"], "onlyMainContent": True}, h)
    out["latency_s"] = round(lat, 2)
    if s == 200:
        md = (r.get("data") or {}).get("markdown", "")
        prices = sorted(set(re.findall(r"\$\s?\d+(?:\.\d{2})?", md)))
        out["scrape"] = f"{len(md):,} chars of markdown from {SCRAPE_URL}; prices found: {', '.join(prices[:8]) or 'none'}"
    else:
        out["scrape"] = f"failed ({s}): {str(r)[:160]}"
    return out


def g_apify(k):
    out = {}
    s, me, lat = call(f"https://api.apify.com/v2/users/me?token={k}")
    out["auth"] = s == 200
    out["latency_s"] = round(lat, 2)
    if s == 200:
        out["plan"] = ((me.get("data") or {}).get("plan") or {}).get("id")
    s, lim, _ = call(f"https://api.apify.com/v2/users/me/limits?token={k}")
    if s == 200:
        d = lim.get("data", {})
        used = (d.get("current") or {}).get("monthlyUsageUsd")
        cap = (d.get("limits") or {}).get("maxMonthlyUsageUsd")
        out["quota_left"] = f"${used} used of ${cap} this period"
    found = []
    for q in ("g2 reviews", "app store reviews", "trustpilot", "similarweb", "product hunt"):
        s, st, _ = call("https://api.apify.com/v2/store?" + urllib.parse.urlencode({"search": q, "limit": 3}))
        items = (st.get("data") or {}).get("items", []) if s == 200 and isinstance(st, dict) else []
        if items:
            top = items[0]
            found.append(f"{q}: {top.get('username')}/{top.get('name')} ({(top.get('stats') or {}).get('totalUsers', '?')} users)")
    out["scrapers_available"] = found
    return out


def g_producthunt(k):
    out = {}
    q = {"query": "{ posts(first: 5, order: VOTES, topic: \"health-fitness\") { edges { node { name tagline votesCount createdAt } } } }"}
    s, r, lat = call("https://api.producthunt.com/v2/api/graphql", q, {"Authorization": f"Bearer {k}"})
    out["auth"] = s == 200 and isinstance(r, dict) and not r.get("errors")
    out["latency_s"] = round(lat, 2)
    if out["auth"]:
        out["sample"] = [f"{e['node']['name']} ({e['node']['votesCount']} votes)" for e in r["data"]["posts"]["edges"]]
    else:
        out["error"] = str(r)[:200] + "  (use the Developer Token from the app page, not the client secret)"
    return out


def g_census(k):
    s, r, lat = call("https://api.census.gov/data/2023/cbp?" + urllib.parse.urlencode(
        {"get": "ESTAB,NAICS2017_LABEL", "for": "us:*", "NAICS2017": "541110", "key": k}))
    ok = s == 200 and isinstance(r, list)  # an unactivated key redirects to an HTML "Invalid Key" page with status 200
    out = {"auth": ok, "latency_s": round(lat, 2), "rows": len(r) - 1 if ok else 0}
    if not ok:
        out["error"] = "Invalid or not yet activated key: click the activation link in the Census email" if "Invalid Key" in str(r) else str(r)[:160]
    return out


SERVICES = {
    "serpapi": ("SERPAPI_API_KEY", g_serpapi, "Google results + Google Trends related queries"),
    "tavily": ("TAVILY_API_KEY", g_tavily, "Agent search"),
    "exa": ("EXA_API_KEY", g_exa, "Neural search + find similar companies"),
    "firecrawl": ("FIRECRAWL_API_KEY", g_firecrawl, "Scrape pages to markdown"),
    "apify": ("APIFY_TOKEN", g_apify, "Scraper marketplace (G2, app stores, Trustpilot...)"),
    "producthunt": ("PRODUCTHUNT_TOKEN", g_producthunt, "Launches and votes"),
    "census": ("CENSUS_API_KEY", g_census, "Census API (CSV already works keyless)"),
}


def grade(name, r):
    """A to F from what the test observed. Judgement notes are added to the scorecard by hand."""
    if not r.get("auth"):
        return "F"
    pts = 2
    lat = r.get("latency_s", 99)
    pts += 1 if lat < 3 else 0.5 if lat < 8 else 0
    s = r.get("search")
    if s:
        pts += min(1, s["distinct_domains"] / 8) + min(1, s["primary_sources"] / 3)
    elif name == "firecrawl":
        pts += 2 if "prices found: $" in str(r.get("scrape")) else 1 if "chars" in str(r.get("scrape")) else 0
    elif name == "apify":
        pts += min(2, len(r.get("scrapers_available", [])) / 2.5)
    else:
        pts += 1.5
    return "A" if pts >= 5.5 else "B" if pts >= 4.5 else "C" if pts >= 3.5 else "D"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    keys = load_env()
    results = {}
    for name, (env, fn, what) in SERVICES.items():
        if a.only and name not in a.only:
            continue
        if env not in keys:
            results[name] = {"status": "no key in .env"}
            print(f"{name:12} skipped (no {env})")
            continue
        print(f"{name:12} testing...", flush=True)
        try:
            r = fn(keys[env])
        except Exception as e:
            r = {"auth": False, "error": str(e)[:200]}
        r["grade"] = grade(name, r)
        results[name] = r
        print(f"{name:12} grade {r['grade']}  auth={r.get('auth')}  latency={r.get('latency_s')}s  {r.get('quota_left', '')}")

    # overlap between search engines
    eng = {n: set(domains(results[n].get("urls", []))) for n in ("exa", "tavily", "serpapi") if results.get(n, {}).get("urls")}
    overlap = []
    names = list(eng)
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            overlap.append(f"{names[i]} vs {names[j]}: {len(eng[names[i]] & eng[names[j]])} shared domains")

    lines = [f"# API Scorecard", "", f"Run {dt.datetime.now():%Y-%m-%d %H:%M} by `python tools/grade_apis.py`. Benchmark query: \"{QUERY}\".", "",
             "| Service | Use | Grade | Auth | Latency | Free quota left | Result |", "|---|---|---|---|---|---|---|"]
    for name, (env, fn, what) in SERVICES.items():
        r = results.get(name)
        if not r:
            continue
        if "status" in r:
            lines.append(f"| {name} | {what} | n/a | {r['status']} | | | |")
            continue
        res = r.get("search") or r.get("scrape") or r.get("scrapers_available") or r.get("sample") or r.get("rows") or r.get("error", "")
        if isinstance(res, dict):
            res = f"{res['results']} results, {res['distinct_domains']} domains, {res['primary_sources']} primary"
        if isinstance(res, list):
            res = "; ".join(map(str, res))
        lines.append(f"| {name} | {what} | {r['grade']} | {'ok' if r.get('auth') else 'FAILED'} | {r.get('latency_s', '')}s | "
                     f"{r.get('quota_left', r.get('plan', ''))} | {str(res).replace('|', '/')[:220]} |")
    if overlap:
        lines += ["", "Search engine overlap: " + "; ".join(overlap)]
    extras = [f"- serpapi Google Trends related: {results['serpapi'].get('trends_related')}" if results.get("serpapi", {}).get("trends_related") else "",
              f"- exa find-similar to linear.app: {results['exa'].get('find_similar')}" if results.get("exa", {}).get("find_similar") else ""]
    lines += [""] + [e for e in extras if e]
    (ROOT / "API-SCORECARD.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"\nwrote API-SCORECARD.md")


if __name__ == "__main__":
    main()
