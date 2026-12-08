#!/usr/bin/env python3
"""Trend and new-business signals. Free, keyless unless noted.

Demand and attention
  python tools/trends.py google "padel" "pickleball" [--timeframe "today 5-y"] [--geo US] [--csv out.csv]
  python tools/trends.py related "ai receptionist" [--geo US]         # rising + top related searches
  python tools/trends.py now [--geo US] [--n 25]                       # what the country is searching today
  python tools/trends.py wiki "Pickleball" "Padel" [--months 36]       # Wikipedia monthly views, long-run interest

What businesses are being started and funded
  python tools/trends.py bfs [--geo US|CA|TX...] [--series BA_BA] [--sector NAICS54]
        # US Census Business Formation Statistics: monthly new business applications by sector and state
  python tools/trends.py formd [--days 7] [--q "keyword"] [--n 40] [--state CA] [--funds]
        # SEC Form D: private companies that just raised money, with industry and amount

What is climbing in products
  python tools/trends.py apps [--chart topfree|toppaid|topgrossing] [--genre 6013] [--n 50]
  python tools/trends.py github [--since daily|weekly|monthly] [--lang python]
  python tools/trends.py hn [--n 30]                                    # Hacker News front page now

Google Trends goes through the unofficial `trendspy` library (pip install trendspy), which
Google rate limits. If it returns 429, wait a minute, or set SERPAPI_API_KEY in .env
and it falls back to SerpApi's Google Trends endpoint.
"""
import argparse, csv, datetime as dt, html, io, json, os, re, sys, time, urllib.parse, urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
SEC_UA = "MarketResearch personal research contact@example.com"  # override with SEC_CONTACT in .env
BROWSER_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/128 Safari/537.36"
NAICS = {
    "TOTAL": "All sectors", "NAICS11": "Agriculture", "NAICS21": "Mining, oil, gas", "NAICS22": "Utilities",
    "NAICS23": "Construction", "NAICSMNF": "Manufacturing", "NAICS42": "Wholesale", "NAICSRET": "Retail",
    "NAICSTW": "Transport, warehousing", "NAICS51": "Information", "NAICS52": "Finance, insurance",
    "NAICS53": "Real estate", "NAICS54": "Professional services", "NAICS55": "Management of companies",
    "NAICS56": "Admin, support, waste", "NAICS61": "Education", "NAICS62": "Health care",
    "NAICS71": "Arts, entertainment, recreation", "NAICS72": "Accommodation, food", "NAICS81": "Other services",
    "NONAICS": "No sector given",
}
BFS_SERIES = {
    "BA_BA": "all business applications", "BA_HBA": "high-propensity applications (likely to hire)",
    "BA_WBA": "applications with planned wages", "BA_CBA": "corporate applications",
}
MONTHS = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]


def env(key):
    if os.environ.get(key):
        return os.environ[key]
    f = ROOT / ".env"
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith(key + "="):
                return line.split("=", 1)[1].strip().strip('"')
    return None


def fetch(url, ua=BROWSER_UA, raw=False):
    if ua is SEC_UA and env("SEC_CONTACT"):
        ua = f"MarketResearch personal research {env('SEC_CONTACT')}"
    req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=40) as r:
        data = r.read().decode("utf-8", errors="replace")
    return data if raw else json.loads(data)


def pct(a, b):
    return f"{(a - b) / b * 100:+.0f}%" if b else "n/a"


def spark(vals):
    bars = "▁▂▃▄▅▆▇█"
    vals = [v for v in vals if v is not None]
    if not vals:
        return ""
    lo, hi = min(vals), max(vals)
    return "".join(bars[int((v - lo) / (hi - lo or 1) * 7)] for v in vals)


# ---------- demand and attention ----------

def google_series(terms, timeframe="today 5-y", geo="US"):
    """{term: [(date, value)]}; trendspy first, SerpApi fallback. Values are relative within the set."""
    series = {}
    try:
        from trendspy import Trends
        df = Trends().interest_over_time(list(terms), timeframe=timeframe, geo=geo or "")
        if "isPartial" in df.columns:  # drop the unfinished current week, it always reads low
            df = df[~df["isPartial"].astype(bool)]
        dates = [d.date().isoformat() for d in df.index]
        for t in terms:
            series[t] = list(zip(dates, [int(v) for v in df[t]]))
        return series
    except Exception as e:
        key = env("SERPAPI_API_KEY") or env("SERPAPI_KEY")
        if not key:
            raise RuntimeError(f"Google Trends failed ({str(e)[:120]}). Wait a minute and retry, or add SERPAPI_API_KEY to .env.")
        q = urllib.parse.urlencode({"engine": "google_trends", "q": ",".join(terms), "date": timeframe,
                                    "geo": geo or "", "data_type": "TIMESERIES", "api_key": key})
        d = fetch(f"https://serpapi.com/search.json?{q}")
        for row in d["interest_over_time"]["timeline_data"]:
            for v in row["values"]:
                series.setdefault(v["query"], []).append((row["date"], v.get("extracted_value", 0)))
        return series


def series_stats(pts, timeframe="today 5-y"):
    vals = [v for _, v in pts]
    n = len(vals)
    per_year = max(1, round(n / {"today 5-y": 5, "today 12-m": 1, "today 3-m": 0.25}.get(timeframe, 5)))
    peak_i = max(range(n), key=lambda i: vals[i])
    step = max(1, n // 52)
    out = {"latest": vals[-1], "peak": vals[peak_i], "peak_date": pts[peak_i][0],
           "pct_of_peak": vals[-1] / max(1, vals[peak_i]) * 100,
           "line": [sum(vals[i:i + step]) / len(vals[i:i + step]) for i in range(0, n, step)],
           "last12": None, "prev12": None, "yoy": None}
    if n >= 2 * per_year:
        out["last12"] = sum(vals[-per_year:]) / per_year
        out["prev12"] = sum(vals[-2 * per_year:-per_year]) / per_year
        out["yoy"] = (out["last12"] - out["prev12"]) / out["prev12"] * 100 if out["prev12"] >= 1 else None
    # last 13 weeks vs the same 13 weeks a year earlier: catches turns the 12 month average hides
    q = max(1, per_year // 4)
    if n >= per_year + q:
        now_q, then_q = sum(vals[-q:]) / q, sum(vals[-per_year - q:-per_year]) / q
        out["qoq_yoy"] = (now_q - then_q) / then_q * 100 if then_q >= 1 else None
    return out


def stage(s):
    """Rough lifecycle label from the shape of the curve."""
    y, p, recent = s.get("yoy"), s["pct_of_peak"], s.get("qoq_yoy")
    if y is None:
        return "too new / too small"
    if y > 25 and p >= 70:
        return "rising, near peak"
    if y > 25 and p < 70:
        return "rose, now cooling" if (recent is not None and recent < 0) else "rising, volatile"
    if -15 <= y <= 25:
        return "steady"
    return "falling" if p < 50 else "softening"

def cmd_google(a):
    try:
        series = google_series(a.terms, a.timeframe, a.geo)
    except RuntimeError as e:
        sys.exit(str(e))
    print(f"Google Trends, {a.timeframe}, geo {a.geo or 'worldwide'}. 100 = peak interest of the busiest term in the set.")
    for t, pts in series.items():
        s = series_stats(pts, a.timeframe)
        msg = f"latest {s['latest']}, peak {s['peak']} on {s['peak_date']}, now {s['pct_of_peak']:.0f}% of peak"
        if s["yoy"] is not None:
            msg += f"; last 12 months avg {s['last12']:.0f} vs prior 12 {s['prev12']:.0f} ({pct(s['last12'], s['prev12']) if s['prev12'] >= 1 else 'from ~0'})"
        print(f"\n{t}\n  {spark(s['line'])}  ({pts[0][0]} to {pts[-1][0]})\n  {msg}")
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["date"] + list(series))
            by_date = {}
            for t, pts in series.items():
                for d, v in pts:
                    by_date.setdefault(d, {})[t] = v
            for d in by_date:  # insertion order follows the first series, which is chronological
                w.writerow([d] + [by_date[d].get(t, "") for t in series])
        print(f"\nsaved {a.csv}")


def cmd_related(a):
    try:
        from trendspy import Trends
        tr = Trends()
        try:
            r = tr.related_queries(a.term, timeframe=a.timeframe, geo=a.geo or "", headers={"referer": "https://www.google.com/"})
        except Exception:
            time.sleep(8)
            r = tr.related_queries(a.term, timeframe=a.timeframe, geo=a.geo or "", headers={"referer": "https://www.google.com/"})
    except Exception as e:
        key = env("SERPAPI_API_KEY") or env("SERPAPI_KEY")
        if not key:
            sys.exit(f"related queries blocked by Google ({str(e)[:80]}). Add SERPAPI_API_KEY to .env "
                     "(250 free searches a month) to use SerpApi instead.")
        q = urllib.parse.urlencode({"engine": "google_trends", "q": a.term, "date": a.timeframe, "geo": a.geo or "",
                                    "data_type": "RELATED_QUERIES", "api_key": key})
        rq = fetch(f"https://serpapi.com/search.json?{q}").get("related_queries", {})
        for kind in ("rising", "top"):
            print(f"\n{kind.upper()} searches related to '{a.term}' (SerpApi)")
            for row in rq.get(kind, [])[: a.n]:
                print(f"  {str(row.get('value')):>8}  {row.get('query')}")
        return
    for kind in ("rising", "top"):
        df = r.get(kind) if isinstance(r, dict) else None
        print(f"\n{kind.upper()} searches related to '{a.term}'")
        if df is None or len(df) == 0:
            print("  (none)")
            continue
        for _, row in df.head(a.n).iterrows():
            print(f"  {str(row.get('value')):>8}  {row.get('query')}")


def cmd_now(a):
    x = fetch(f"https://trends.google.com/trending/rss?geo={a.geo}", raw=True)
    items = re.findall(r"<item>(.*?)</item>", x, re.S)
    print(f"Google trending searches now, {a.geo}")
    for it in items[: a.n]:
        title = html.unescape(re.search(r"<title>(.*?)</title>", it).group(1))
        traffic = (re.search(r"<ht:approx_traffic>(.*?)<", it) or [None, ""])[1]
        news = re.findall(r"<ht:news_item_title>(.*?)</ht:news_item_title>", it)
        print(f"  {traffic:>8}  {title}" + (f"  | {html.unescape(news[0])[:90]}" if news else ""))


def cmd_wiki(a):
    end = dt.date.today().replace(day=1) - dt.timedelta(days=1)
    start = (end.replace(day=1) - dt.timedelta(days=31 * (a.months - 1))).replace(day=1)
    for art in a.articles:
        name = urllib.parse.quote(art.replace(" ", "_"), safe="")
        try:
            d = fetch(f"https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/"
                      f"{name}/monthly/{start:%Y%m%d}00/{end:%Y%m%d}00", ua=SEC_UA)
        except Exception as e:
            print(f"{art}: {e}")
            continue
        v = [i["views"] for i in d["items"]]
        yoy = pct(sum(v[-3:]), sum(v[-15:-12])) if len(v) >= 15 else "n/a"
        print(f"{art}\n  {spark(v)}  last month {v[-1]:,} views, last 3 months vs same 3 a year earlier {yoy}")


# ---------- businesses started and funded ----------

def cmd_bfs(a):
    cache = ROOT / ".cache" / "bfs_monthly.csv"
    cache.parent.mkdir(exist_ok=True)
    if not cache.exists() or time.time() - cache.stat().st_mtime > 7 * 86400:
        cache.write_text(fetch("https://www.census.gov/econ/bfs/csv/bfs_monthly.csv", raw=True), encoding="utf-8")
    rows = list(csv.DictReader(io.StringIO(cache.read_text(encoding="utf-8"))))
    sa = "A" if a.geo == "US" else "U"  # seasonally adjusted exists nationally; states are unadjusted
    rows = [r for r in rows if r["series"] == a.series and r["geo"] == a.geo and r["sa"] in (sa, "U")]
    have_sa = any(r["sa"] == "A" for r in rows)
    rows = [r for r in rows if r["sa"] == ("A" if have_sa else "U")]

    def monthly(sector):
        out = []
        for r in sorted((r for r in rows if r["naics_sector"] == sector), key=lambda r: r["year"]):
            for i, m in enumerate(MONTHS):
                if r[m].strip():
                    out.append((f"{r['year']}-{i+1:02d}", int(float(r[m]))))
        return out

    print(f"Census Business Formation Statistics: {BFS_SERIES.get(a.series, a.series)}, {a.geo}, "
          f"{'seasonally adjusted' if have_sa else 'not seasonally adjusted'}")
    sectors = [a.sector] if a.sector else [s for s in NAICS if s != "TOTAL"]
    tot = monthly("TOTAL")
    if tot:
        last = tot[-1][0]
        print(f"Latest month {last}. All sectors: last 3 months {sum(v for _, v in tot[-3:]):,}, "
              f"vs same 3 a year earlier {pct(sum(v for _, v in tot[-3:]), sum(v for _, v in tot[-15:-12]))}")
    out = []
    for s in sectors:
        m = monthly(s)
        if len(m) < 15:
            continue
        r3, p3 = sum(v for _, v in m[-3:]), sum(v for _, v in m[-15:-12])
        out.append((s, r3, (r3 - p3) / p3 * 100 if p3 else 0, [v for _, v in m[-24:]]))
    out.sort(key=lambda x: -x[2])
    print(f"\n{'sector':34} {'last 3 mo':>10} {'YoY':>6}  24 months")
    for s, r3, g, v in out:
        print(f"{NAICS.get(s, s)[:34]:34} {r3:>10,} {g:>+5.0f}%  {spark(v)}")


def _formd_detail(cik, adsh):
    url = f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{adsh.replace('-', '')}/primary_doc.xml"
    x = fetch(url, ua=SEC_UA, raw=True)
    g = lambda tag: (re.search(rf"<{tag}>(.*?)</{tag}>", x, re.S) or [None, ""])[1].strip()
    return {"industry": g("industryGroupType"), "offering": g("totalOfferingAmount"), "sold": g("totalAmountSold")}


def cmd_formd(a):
    end = dt.date.today()
    start = end - dt.timedelta(days=a.days)
    params = {"q": f'"{a.q}"' if a.q else "", "forms": "D", "dateRange": "custom",
              "startdt": start.isoformat(), "enddt": end.isoformat()}
    if a.state:
        params["locationCodes"] = a.state
    url = "https://efts.sec.gov/LATEST/search-index?" + urllib.parse.urlencode(params)
    for attempt in range(3):  # EDGAR search throws the odd 500
        try:
            d = fetch(url, ua=SEC_UA)
            break
        except Exception:
            if attempt == 2:
                raise
            time.sleep(2)
    hits = d["hits"]["hits"]
    print(f"SEC Form D filings {start} to {end}{' matching ' + a.q if a.q else ''}: {d['hits']['total']['value']} total; "
          f"showing up to {a.n}{'' if a.funds else ', investment funds hidden'}")
    shown, by_ind = 0, {}
    for h in hits:
        if shown >= a.n:
            break
        s = h["_source"]
        if s.get("file_type") != "D":
            continue  # skip amendments
        try:
            det = _formd_detail(s["ciks"][0], h["_id"].split(":")[0])
        except Exception:
            continue
        time.sleep(0.12)  # SEC fair access: under 10 requests a second
        if not a.funds and "Pooled Investment Fund" in det["industry"]:
            continue
        shown += 1
        by_ind[det["industry"] or "?"] = by_ind.get(det["industry"] or "?", 0) + 1
        name = re.sub(r"\s*\(CIK.*", "", s["display_names"][0])
        amt = det["sold"] if det["sold"] not in ("", "0") else det["offering"]
        amt = f"${int(amt):,}" if amt.isdigit() else amt or "?"
        print(f"  {s['file_date']}  {name[:42]:42} {', '.join(s.get('biz_locations', []))[:22]:22} "
              f"{det['industry'][:28]:28} {amt:>14}")
    if by_ind:
        print("\nBy industry: " + ", ".join(f"{k} {v}" for k, v in sorted(by_ind.items(), key=lambda x: -x[1])))


# ---------- products climbing ----------

def cmd_apps(a):
    url = f"https://itunes.apple.com/{a.country}/rss/{a.chart}applications/limit={a.n}" + (f"/genre={a.genre}" if a.genre else "") + "/json"
    d = fetch(url)
    print(f"App Store {a.chart} {a.country}{' genre ' + a.genre if a.genre else ''}")
    for i, e in enumerate(d["feed"]["entry"], 1):
        print(f"  {i:>3}. {e['im:name']['label'][:48]:48} {e['im:artist']['label'][:28]:28} "
              f"{e['category']['attributes']['label']:18} released {e['im:releaseDate']['label'][:10]}")
    print("\nGenre ids: 6000 Business, 6002 Utilities, 6007 Productivity, 6013 Health & Fitness, 6015 Finance, "
          "6017 Education, 6012 Lifestyle, 6005 Social, 6016 Entertainment, 6023 Food & Drink, 6003 Travel, 6024 Shopping")


def cmd_github(a):
    x = fetch(f"https://github.com/trending/{a.lang or ''}?since={a.since}", raw=True)
    for art in re.findall(r'<article class="Box-row">(.*?)</article>', x, re.S)[: a.n]:
        repo = re.search(r'<h2[^>]*>\s*<a[^>]*href="/([^"]+)"', art).group(1)
        desc = re.search(r'<p class="col-9[^"]*">\s*(.*?)\s*</p>', art, re.S)
        gained = re.search(r"([\d,]+) stars? (today|this week|this month)", art)
        print(f"  {gained.group(1) if gained else '':>7} {repo:45} {html.unescape(desc.group(1)).strip()[:90] if desc else ''}")


def cmd_hn(a):
    d = fetch(f"https://hn.algolia.com/api/v1/search?tags=front_page&hitsPerPage={a.n}")
    for h in d["hits"]:
        print(f"  {h.get('points', 0):>5}pts {h.get('num_comments', 0):>4}c  {h['title'][:90]}  news.ycombinator.com/item?id={h['objectID']}")


# ---------- watchlist and sweep ----------

TRENDS_DIR = ROOT / "library" / "trends"
WATCH = TRENDS_DIR / "watchlist.json"
HISTORY = TRENDS_DIR / "watch_history.csv"


def load_watch():
    try:
        return json.loads(WATCH.read_text(encoding="utf-8"))
    except Exception:
        return {}


def cmd_watch(a):
    TRENDS_DIR.mkdir(parents=True, exist_ok=True)
    w = load_watch()
    if a.action == "add":
        grp = w.setdefault(a.group, [])
        for t in a.terms:
            if t not in grp:
                grp.append(t)
        WATCH.write_text(json.dumps(w, indent=2), encoding="utf-8")
        print(f"{a.group}: {', '.join(grp)}")
        return
    if a.action == "remove":
        for g in w:
            w[g] = [t for t in w[g] if t not in a.terms]
        WATCH.write_text(json.dumps({g: ts for g, ts in w.items() if ts}, indent=2), encoding="utf-8")
        print("removed")
        return
    if a.action == "list":
        for g, ts in w.items():
            print(f"{g}: {', '.join(ts)}")
        return
    # run: each term fetched on its own, so 100 = that term's own 5 year peak and the shapes compare
    prev = {}
    if HISTORY.exists():
        for r in csv.DictReader(HISTORY.open(encoding="utf-8")):
            prev[r["term"]] = r
    rows, today = [], dt.date.today().isoformat()
    groups = {a.group: w.get(a.group, [])} if a.group and a.group != "default" and a.group in w else w
    done_today, prev_before = {}, {}
    if HISTORY.exists():
        for r in csv.DictReader(HISTORY.open(encoding="utf-8")):
            if r["date"] == today and not r["stage"].startswith(("error", "skipped")):
                done_today[r["term"]] = r
            elif r["date"] != today:
                prev_before[r["term"]] = r
    prev = prev_before
    blocked = False
    for g, terms in groups.items():
        for t in terms:
            if t in done_today:  # already fetched today: reuse, so a rate-limited run can be resumed
                r = dict(done_today[t]); r["reused"] = True
                for k in ("latest", "pct_of_peak", "yoy", "recent_yoy"):
                    r[k] = int(float(r[k])) if r.get(k) not in (None, "", "None") else None
                rows.append(r)
                continue
            if blocked:
                rows.append({"date": today, "group": g, "term": t, "stage": "skipped (rate limited, rerun later)"})
                continue
            try:
                pts = google_series([t], "today 5-y", a.geo)[t]
                s = series_stats(pts)
                rows.append({"date": today, "group": g, "term": t, "latest": s["latest"],
                             "pct_of_peak": round(s["pct_of_peak"]), "yoy": None if s["yoy"] is None else round(s["yoy"]),
                             "recent_yoy": None if s.get("qoq_yoy") is None else round(s["qoq_yoy"]),
                             "stage": stage(s), "spark": spark([v for _, v in pts][-26:])})
            except Exception as e:
                rows.append({"date": today, "group": g, "term": t, "stage": f"error: {str(e)[:60]}"})
                if "429" in str(e):
                    blocked = True
            time.sleep(a.pause)
    new = not HISTORY.exists()
    with HISTORY.open("a", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=["date", "group", "term", "latest", "pct_of_peak", "yoy", "recent_yoy", "stage", "spark"])
        if new:
            wr.writeheader()
        for r in rows:
            if not r.get("reused"):
                wr.writerow({k: r.get(k) for k in wr.fieldnames})
    rows.sort(key=lambda r: -(r.get("yoy") or -999))
    lines = [f"# Trend Watch {today}", "", f"Google Trends US, 5 years, each term on its own scale (100 = its own peak). "
             "YoY = last 12 months vs prior 12; Recent = last 13 weeks vs same weeks a year earlier.", "",
             "| Term | Group | Last 26 weeks | YoY | Recent | % of peak | Stage | Change since last run |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        p = prev.get(r["term"])
        chg = "new" if not p else (f"{p['stage']} -> {r['stage']}" if p.get("stage") != r.get("stage") else "")
        f_ = lambda v: "" if v in (None, "") else f"{v:+d}%" if isinstance(v, int) else str(v)
        lines.append(f"| {r['term']} | {r['group']} | {r.get('spark', '')} | {f_(r.get('yoy'))} | {f_(r.get('recent_yoy'))} | "
                     f"{r.get('pct_of_peak', '')} | {r['stage']} | {chg} |")
    out = TRENDS_DIR / f"{today}_watch.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"\nsaved {out.relative_to(ROOT)} and appended {HISTORY.relative_to(ROOT)}")


def cmd_sweep(a):
    """Everything moving right now, in one file: searches, new businesses, raises, app charts, dev and tech chatter."""
    import contextlib
    TRENDS_DIR.mkdir(parents=True, exist_ok=True)
    today = dt.date.today().isoformat()
    N = argparse.Namespace
    parts = [
        ("What the US is searching today (Google Trending Now)", cmd_now, N(geo=a.geo, n=30)),
        ("New business applications by sector (Census BFS)", cmd_bfs, N(geo="US", series="BA_BA", sector=None)),
        ("High-propensity applications, likely to hire (Census BFS)", cmd_bfs, N(geo="US", series="BA_HBA", sector=None)),
        (f"Who just raised money, last {a.days} days (SEC Form D)", cmd_formd, N(days=a.days, q=None, n=a.n, state=None, funds=False)),
        ("Top grossing iPhone apps, all categories", cmd_apps, N(chart="topgrossing", genre=None, n=40, country="us")),
        ("Top free iPhone apps, all categories", cmd_apps, N(chart="topfree", genre=None, n=40, country="us")),
        ("GitHub trending this week", cmd_github, N(since="weekly", lang=None, n=20)),
        ("Hacker News front page", cmd_hn, N(n=25)),
    ]
    lines = [f"# Trend Sweep {today}", "",
             "Raw signals for spotting what is moving. Read across sections: a theme that appears in 2 or more is a candidate; "
             "validate it with `trends.py google` and the rule of 3 signals in the research skill's trends playbook.", ""]
    for title, fn, ns in parts:
        buf = io.StringIO()
        try:
            with contextlib.redirect_stdout(buf):
                fn(ns)
        except BaseException as e:
            buf.write(f"\n(failed: {str(e)[:120]})")
        lines += [f"## {title}", "", "```", buf.getvalue().strip(), "```", ""]
        print(f"done: {title}", flush=True)
    out = TRENDS_DIR / f"{today}_sweep.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"saved {out.relative_to(ROOT)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("google"); p.add_argument("terms", nargs="+"); p.add_argument("--timeframe", default="today 5-y")
    p.add_argument("--geo", default="US"); p.add_argument("--csv"); p.set_defaults(fn=cmd_google)
    p = sub.add_parser("related"); p.add_argument("term"); p.add_argument("--timeframe", default="today 12-m")
    p.add_argument("--geo", default="US"); p.add_argument("--n", type=int, default=20); p.set_defaults(fn=cmd_related)
    p = sub.add_parser("now"); p.add_argument("--geo", default="US"); p.add_argument("--n", type=int, default=25); p.set_defaults(fn=cmd_now)
    p = sub.add_parser("wiki"); p.add_argument("articles", nargs="+"); p.add_argument("--months", type=int, default=36); p.set_defaults(fn=cmd_wiki)
    p = sub.add_parser("bfs"); p.add_argument("--geo", default="US"); p.add_argument("--series", default="BA_BA", choices=list(BFS_SERIES))
    p.add_argument("--sector", choices=list(NAICS)); p.set_defaults(fn=cmd_bfs)
    p = sub.add_parser("formd"); p.add_argument("--days", type=int, default=7); p.add_argument("--q"); p.add_argument("--n", type=int, default=40)
    p.add_argument("--state"); p.add_argument("--funds", action="store_true"); p.set_defaults(fn=cmd_formd)
    p = sub.add_parser("apps"); p.add_argument("--chart", default="topfree", choices=["topfree", "toppaid", "topgrossing"])
    p.add_argument("--genre"); p.add_argument("--n", type=int, default=50); p.add_argument("--country", default="us"); p.set_defaults(fn=cmd_apps)
    p = sub.add_parser("github"); p.add_argument("--since", default="weekly", choices=["daily", "weekly", "monthly"])
    p.add_argument("--lang"); p.add_argument("--n", type=int, default=25); p.set_defaults(fn=cmd_github)
    p = sub.add_parser("hn"); p.add_argument("--n", type=int, default=30); p.set_defaults(fn=cmd_hn)
    p = sub.add_parser("watch"); p.add_argument("action", choices=["add", "remove", "list", "run"])
    p.add_argument("terms", nargs="*"); p.add_argument("--group", default="default"); p.add_argument("--geo", default="US")
    p.add_argument("--pause", type=float, default=4.0, help="seconds between Google requests"); p.set_defaults(fn=cmd_watch)
    p = sub.add_parser("sweep"); p.add_argument("--geo", default="US"); p.add_argument("--days", type=int, default=14)
    p.add_argument("--n", type=int, default=30); p.set_defaults(fn=cmd_sweep)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
