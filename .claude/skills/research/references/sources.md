# Sources

## Tiers

Every source in `sources.md` gets a tier. Key findings need at least 1 tier A or B source and
3 independent sources. Two articles that both quote the same press release count as one source.

| Tier | What | Examples |
|---|---|---|
| A | Primary and measured | Company's own pricing page, docs or changelog; SEC or Companies House filings; app store listing with rating counts; GitHub API numbers; npm and PyPI downloads; Wayback captures; your own signals.py pulls; broker-verified listings (Empire Flippers) |
| B | Primary, but stated rather than measured | Founder interviews and posts, company blogs, earnings calls, named customer case studies, company dossiers in a private library (founder stated), job postings |
| C | Independent secondary | Real user reviews (G2, Capterra, TrustRadius, app store reviews), Reddit and HN threads, reputable press, analyst notes, industry reports that show their method |
| D | Leads only, never the basis of a finding | SEO listicles, "top 10" posts, vendor comparison pages, AI-generated summaries, aggregators with no method, press releases |

A market size from a paywalled report teaser ("the X market will reach $Y by 2030") is tier D
unless the method is visible. Use it only as a top-down cross check.

## Channels by need

| Need | Where |
|---|---|
| What exists | WebSearch; Product Hunt; AlternativeTo; G2 and Capterra category pages; "X alternatives" searches; There's An AI For That (AI tools); Chrome Web Store; App Store and Google Play; GitHub topics; YC company directory; Private Sources in `OWNER.md` |
| Pricing and packaging | The pricing page itself (WebFetch it, and check the Wayback copy for price history); G2 pricing tabs; Vendr for B2B contract prices |
| Traction | `signals.py appstore` (rating counts), `github` and `repo` (stars and commit velocity), `npm` and `pypi` downloads, `wayback` (age), `hn` (launch reception); job postings (hiring equals growth); LinkedIn headcount; SimilarWeb or Semrush free pages for traffic; GetLatka for SaaS revenue |
| Voice of customer | Reddit (WebSearch "site:reddit.com"), HN comments (`signals.py hn --comments`), G2 and Capterra reviews, especially the 2 and 3 star ones; app store reviews; Trustpilot; YouTube comments; X |
| Why things fail | Failory; "shut down" and "postmortem" searches; HN "Ask HN: why did X fail"; Private Sources in `OWNER.md` |
| Funding and company facts | Crunchbase free pages; press; SEC EDGAR; Companies House (UK); OpenCorporates |
| Market size inputs | Census and BLS (US counts of businesses and people); Statista free charts (tier C, check the source); public comps' 10-K segment revenue; app store rating counts as an install proxy (roughly 1 rating per 50 to 200 installs, labelled assumed) |
| Search demand | Google Trends (open it with WebFetch or cite it); keyword tools; "people also ask" |
| AI agents and dev tools | GitHub (stars, commits, issues), npm and PyPI downloads, HN, arXiv, official docs and changelogs, Discord or community size, model provider docs |
| Web design and integrations | Official docs and API references, integration marketplaces (Zapier, Make, Vercel Marketplace, Shopify App Store), BuiltWith for adoption, template galleries, npm downloads for component libraries |

## Free signal commands

Run from the kit folder (`$MR`):

```
python tools/signals.py github "<query>" --n 20 --min-stars 100   # rank repos
python tools/signals.py repo owner/name owner/name                # health: commits/90d, contributors, bus factor, releases, issues
python tools/signals.py hn "<query>" --n 20 [--comments]          # launches, reception, complaints
python tools/signals.py appstore "<query>" --n 25                 # iOS apps: rating counts, price, age, last update
python tools/signals.py reviews "<app or id>" --pages 10 --max-stars 3   # up to 500 recent App Store reviews, complaints only
python tools/signals.py reddit "<query>" --sub <subreddit> [--comments]  # Reddit, with the Arctic Shift archive as fallback
python tools/signals.py npm <pkg> <pkg>                           # 30 day downloads
python tools/signals.py pypi <pkg>
python tools/signals.py wayback <domain> <domain>                 # first seen, months captured
```

Add `--json` to any command for a raw data file you can save into `raw/`.

## Trend and new-business signals (`tools/trends.py`)

```
python tools/trends.py google "<term>" "<synonym>" [--timeframe "today 5-y"] [--geo US]   # Google Trends
python tools/trends.py related "<term>"        # rising searches; needs SERPAPI_API_KEY when Google blocks it
python tools/trends.py now                     # today's trending searches, with traffic and the news item
python tools/trends.py wiki "<Article>"        # Wikipedia monthly views
python tools/trends.py bfs [--sector NAICS54] [--geo TX]   # Census new business applications, YoY by sector
python tools/trends.py formd --days 14 [--q "<keyword>"]   # SEC Form D: who just raised, industry, amount
python tools/trends.py apps --chart topgrossing --genre 6013   # App Store charts by genre
python tools/trends.py github --since weekly   # GitHub trending
python tools/trends.py hn                      # HN front page
```

## MCP servers installed (user scope, available in every session)

Installed by `tools/setup_mcps.ps1` (Windows) or `tools/setup_mcps.sh` (Mac, Linux), which also
wires the keyed upgrades from `.env`.

| Server | Use it for | Mode now |
|---|---|---|
| **exa** | Neural web search, finding similar companies, company research, code search | Free anonymous (rate limited); `EXA_API_KEY` upgrades it |
| **firecrawl** | Scrape a pricing or feature page into clean markdown; site search | Keyless: scrape and search only; `FIRECRAWL_API_KEY` adds crawl and extract |
| **reddit-mcp-buddy** | Browse subreddits, trending posts, search, user analysis | Anonymous at about 10 requests a minute; Reddit app credentials raise it |
| **mcp-appstore** | App Store and Google Play search, app details, **reviews** | Free, no key |
| **idea-reality** | "Does this already exist?" scan across GitHub, HN, npm, PyPI and Product Hunt | Free, no key |
| tavily, serpapi, apify | Added automatically once their keys are in `.env` | Not installed until a key exists |

Prefer the MCP tools over WebSearch when one fits: Exa for "companies like X", Firecrawl
for reading pricing pages, mcp-appstore for reviews, reddit-mcp-buddy for threads.

**Not worth it or dead, checked Sep 2026 (recheck before relying on this):**
- Crunchbase Basic API: discontinued. Use Form D instead.
- SimilarWeb API: sales only.
- Exploding Topics: paid, no API.
- Treendly API: enterprise only.
- Official Google Trends API: allowlisted alpha.
- pytrends: archived. We use trendspy, which is dormant but works; SerpApi is the fallback.


## Competitor App Intelligence
Use these on every competitor in an app or software category; downloads and revenue estimates are required, not optional.
- **Sensor Tower:** public app pages and the news feed (app.sensortower.com) give revenue and download estimates, rankings and launches. Read them with firecrawl_scrape when blocked.
- **Appfigures and AppMagic:** their free public pages give comparable estimates. Use them to cross-check Sensor Tower.
- **App Store MCP and the iTunes API:** rating counts, release dates, version history and reviews.
- **Find adjacent tools people already pay for.** Examples: sign.com for e-signatures, creator contract tools. Search "<job> software/app/template" with tools/search.py and record each tool's pricing page.
