#!/usr/bin/env python3
"""Free, keyless traction and sentiment signals for research. Standard library only
(GitHub commands use the authenticated `gh` CLI).

  python tools/signals.py github "deep research agent" [--n 15] [--min-stars 100]
  python tools/signals.py repo owner/name [owner/name ...]     # health check
  python tools/signals.py hn "claude code skills" [--n 15] [--comments]
  python tools/signals.py reddit "product market fit tool" [--sub startups] [--n 15]
  python tools/signals.py appstore "habit tracker" [--n 15] [--country us]
  python tools/signals.py npm <pkg> [<pkg> ...]                # monthly downloads
  python tools/signals.py pypi <pkg> [<pkg> ...]
  python tools/signals.py wayback <domain> [<domain> ...]      # first archived date, capture count

Add --json to any command for machine readable output.
"""
import argparse, datetime as dt, json, subprocess, sys, urllib.parse, urllib.request

UA = {"User-Agent": "market-research-cli/1.0 (personal research)"}
sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def get(url, headers=None):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8", errors="replace"))


def gh(path):
    out = subprocess.run(["gh", "api", path], capture_output=True, text=True, encoding="utf-8")
    if out.returncode:
        raise RuntimeError(out.stderr.strip())
    return json.loads(out.stdout)


def age(iso):
    if not iso:
        return "?"
    d = dt.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    days = (dt.datetime.now(dt.timezone.utc) - d).days
    return f"{days}d" if days < 60 else f"{days // 30}mo"


def emit(rows, a, fmt):
    if a.json:
        print(json.dumps(rows, indent=2))
        return
    for r in rows:
        print(fmt(r))


def cmd_github(a):
    q = urllib.parse.quote(f"{a.query} stars:>={a.min_stars} archived:false")
    data = gh(f"search/repositories?q={q}&sort={a.sort}&per_page={a.n}")
    rows = [{"repo": r["full_name"], "stars": r["stargazers_count"], "forks": r["forks_count"],
             "pushed": r["pushed_at"][:10], "pushed_ago": age(r["pushed_at"]),
             "license": (r.get("license") or {}).get("spdx_id"), "issues": r["open_issues_count"],
             "desc": (r.get("description") or "")[:110], "url": r["html_url"]} for r in data["items"]]
    emit(rows, a, lambda r: f"{r['stars']:>7}* {r['repo']:45} pushed {r['pushed_ago']:>5} {r['license'] or '-':10} {r['desc']}")


def cmd_repo(a):
    rows = []
    since = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=90)).strftime("%Y-%m-%dT%H:%M:%SZ")
    for name in a.repos:
        try:
            r = gh(f"repos/{name}")
            commits = gh(f"repos/{name}/commits?since={since}&per_page=100")
            contrib = gh(f"repos/{name}/contributors?per_page=100")
            rel = gh(f"repos/{name}/releases?per_page=5")
            closed = gh(f"search/issues?q=repo:{name}+is:issue+is:closed+created:>{since[:10]}&per_page=1")["total_count"]
            opened = gh(f"search/issues?q=repo:{name}+is:issue+created:>{since[:10]}&per_page=1")["total_count"]
            rows.append({
                "repo": name, "stars": r["stargazers_count"], "forks": r["forks_count"],
                "created": r["created_at"][:10], "pushed": r["pushed_at"][:10], "archived": r["archived"],
                "license": (r.get("license") or {}).get("spdx_id"), "commits_90d": len(commits),
                "contributors": len(contrib), "top_contrib_share": round(contrib[0]["contributions"] /
                    max(1, sum(c["contributions"] for c in contrib)), 2) if contrib else None,
                "last_release": rel[0]["published_at"][:10] if rel else None,
                "issues_90d_opened": opened, "issues_90d_closed": closed,
                "desc": r.get("description"), "url": r["html_url"]})
        except Exception as e:
            rows.append({"repo": name, "error": str(e)[:200]})

    def fmt(r):
        if "error" in r:
            return f"{r['repo']}: ERROR {r['error']}"
        flags = []
        if r["archived"]: flags.append("ARCHIVED")
        if r["commits_90d"] == 0: flags.append("no commits 90d")
        if r["top_contrib_share"] and r["top_contrib_share"] > 0.8: flags.append("bus factor 1")
        return (f"{r['repo']}: {r['stars']}* {r['forks']} forks, {r['license']}, created {r['created']}, pushed {r['pushed']}\n"
                f"   {r['commits_90d']}{'+' if r['commits_90d'] == 100 else ''} commits/90d, {r['contributors']}{'+' if r['contributors'] == 100 else ''} contributors "
                f"(top {r['top_contrib_share']}), last release {r['last_release']}, issues 90d {r['issues_90d_opened']} opened / {r['issues_90d_closed']} closed"
                + (f"\n   FLAGS: {', '.join(flags)}" if flags else "") + f"\n   {r['desc']}")
    emit(rows, a, fmt)


def cmd_hn(a):
    tags = "comment" if a.comments else "story"
    data = get(f"https://hn.algolia.com/api/v1/search?query={urllib.parse.quote(a.query)}&tags={tags}&hitsPerPage={a.n}")
    rows = [{"title": h.get("title") or h.get("story_title"), "points": h.get("points"),
             "comments": h.get("num_comments"), "date": h["created_at"][:10],
             "text": (h.get("comment_text") or "")[:300],
             "url": h.get("url") or f"https://news.ycombinator.com/item?id={h['objectID']}",
             "hn": f"https://news.ycombinator.com/item?id={h.get('story_id') or h['objectID']}"} for h in data["hits"]]
    emit(rows, a, lambda r: f"{r['date']} {str(r['points'] or ''):>5}pts {str(r['comments'] or ''):>4}c  {r['title']}\n    {r['hn']}"
         + (f"\n    > {' '.join(r['text'].split())[:240]}" if r['text'] else ""))


def cmd_reddit(a):
    base = f"https://www.reddit.com/r/{a.sub}/search.json" if a.sub else "https://www.reddit.com/search.json"
    params = {"q": a.query, "limit": a.n, "sort": a.sort, "t": a.t}
    if a.sub:
        params["restrict_sr"] = "1"
    try:
        data = get(base + "?" + urllib.parse.urlencode(params))
    except Exception as e:
        sys.exit(f"reddit blocked or failed ({e}). Fall back to WebSearch with 'site:reddit.com {a.query}'.")
    rows = [{"sub": c["data"]["subreddit"], "title": c["data"]["title"], "score": c["data"]["score"],
             "comments": c["data"]["num_comments"],
             "date": dt.datetime.fromtimestamp(c["data"]["created_utc"]).date().isoformat(),
             "text": (c["data"].get("selftext") or "")[:300],
             "url": "https://reddit.com" + c["data"]["permalink"]} for c in data["data"]["children"]]
    emit(rows, a, lambda r: f"{r['date']} r/{r['sub']:18} {r['score']:>5}up {r['comments']:>4}c  {r['title']}\n    {r['url']}")


def cmd_appstore(a):
    data = get(f"https://itunes.apple.com/search?term={urllib.parse.quote(a.query)}&entity=software&limit={a.n}&country={a.country}")
    rows = [{"name": r["trackName"], "seller": r.get("sellerName"), "price": r.get("formattedPrice"),
             "rating": round(r.get("averageUserRating", 0), 2), "ratings": r.get("userRatingCount", 0),
             "released": (r.get("releaseDate") or "")[:10], "updated": (r.get("currentVersionReleaseDate") or "")[:10],
             "genre": r.get("primaryGenreName"), "url": r.get("trackViewUrl", "").split("?")[0]} for r in data["results"]]
    emit(rows, a, lambda r: f"{r['ratings']:>8} ratings {r['rating']:>4}  {r['price'] or '':8} {r['name'][:45]:45} by {r['seller']} (since {r['released']}, upd {r['updated']})")


def cmd_npm(a):
    rows = []
    for p in a.pkgs:
        try:
            m = get(f"https://api.npmjs.org/downloads/point/last-month/{p}")
            rows.append({"pkg": p, "downloads_30d": m["downloads"]})
        except Exception as e:
            rows.append({"pkg": p, "error": str(e)[:120]})
    emit(rows, a, lambda r: f"{r['pkg']:40} {r.get('downloads_30d', r.get('error')):>12}")


def cmd_pypi(a):
    rows = []
    for p in a.pkgs:
        try:
            m = get(f"https://pypistats.org/api/packages/{p}/recent")
            rows.append({"pkg": p, "downloads_30d": m["data"]["last_month"]})
        except Exception as e:
            rows.append({"pkg": p, "error": str(e)[:120]})
    emit(rows, a, lambda r: f"{r['pkg']:40} {r.get('downloads_30d', r.get('error')):>12}")


def cmd_wayback(a):
    rows = []
    for d in a.domains:
        try:
            first = get(f"https://web.archive.org/cdx/search/cdx?url={d}&output=json&limit=1&fl=timestamp")
            count = get(f"https://web.archive.org/cdx/search/cdx?url={d}&output=json&fl=timestamp&collapse=timestamp:6")
            ts = first[1][0] if len(first) > 1 else None
            rows.append({"domain": d, "first_seen": f"{ts[:4]}-{ts[4:6]}-{ts[6:8]}" if ts else None,
                         "months_with_captures": max(0, len(count) - 1)})
        except Exception as e:
            rows.append({"domain": d, "error": str(e)[:120]})
    emit(rows, a, lambda r: f"{r['domain']:35} first seen {r.get('first_seen')}  months captured {r.get('months_with_captures')}"
         if "error" not in r else f"{r['domain']}: ERROR {r['error']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--json", action="store_true")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("github", parents=[common]); p.add_argument("query"); p.add_argument("--n", type=int, default=15)
    p.add_argument("--min-stars", type=int, default=50); p.add_argument("--sort", default="stars", choices=["stars", "updated"])
    p.set_defaults(fn=cmd_github)
    p = sub.add_parser("repo", parents=[common]); p.add_argument("repos", nargs="+"); p.set_defaults(fn=cmd_repo)
    p = sub.add_parser("hn", parents=[common]); p.add_argument("query"); p.add_argument("--n", type=int, default=15)
    p.add_argument("--comments", action="store_true"); p.set_defaults(fn=cmd_hn)
    p = sub.add_parser("reddit", parents=[common]); p.add_argument("query"); p.add_argument("--sub"); p.add_argument("--n", type=int, default=15)
    p.add_argument("--sort", default="relevance", choices=["relevance", "top", "new", "comments"])
    p.add_argument("--t", default="all", choices=["hour", "day", "week", "month", "year", "all"]); p.set_defaults(fn=cmd_reddit)
    p = sub.add_parser("appstore", parents=[common]); p.add_argument("query"); p.add_argument("--n", type=int, default=15)
    p.add_argument("--country", default="us"); p.set_defaults(fn=cmd_appstore)
    p = sub.add_parser("npm", parents=[common]); p.add_argument("pkgs", nargs="+"); p.set_defaults(fn=cmd_npm)
    p = sub.add_parser("pypi", parents=[common]); p.add_argument("pkgs", nargs="+"); p.set_defaults(fn=cmd_pypi)
    p = sub.add_parser("wayback", parents=[common]); p.add_argument("domains", nargs="+"); p.set_defaults(fn=cmd_wayback)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
