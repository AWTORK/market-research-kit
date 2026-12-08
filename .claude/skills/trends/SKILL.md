---
name: trends
description: Trend research - what is rising right now, what businesses people are starting and funding, whether X is a real trend or a fad, X vs Y momentum, and a tracked watchlist of terms re-checked over time. Use for "/trends", "what's trending", "what's trending in <space>", "is X a fad", "is X growing", "trend check on X", "add X to my watchlist", "run my trend watch", "what businesses are people starting". Saves every run to the research library.
---

# Trends

Trend research is a core input to what gets built, so every call is backed by measured data, and
one signal alone is never a trend.

**Home (`$MR`):** `$MARKET_RESEARCH_HOME` if set, otherwise three folders above this file
(`<kit>/.claude/skills/<skill>/`). All commands run from there with
`python tools/trends.py ...`. Output lives in `library/trends/`.

## Pick the mode

| Ask | Mode |
|---|---|
| "what's trending", "what's moving", no topic | **Sweep** |
| "what's trending in fitness / AI / fintech" | **Sweep** then **Validate** the candidates in that space |
| "is X a trend", "is X a fad", "is X growing" | **Validate** |
| "X vs Y", "which is growing faster" | **Compare** |
| "watch X", "add X to my watchlist", "run my trend watch" | **Watch** |

## Sweep

1. Run `python tools/trends.py sweep --days 14`. It writes `library/trends/<date>_sweep.md`
   and covers:
   - Google Trending Now;
   - Census new business applications, all applications plus those likely to hire;
   - SEC Form D raises;
   - App Store top grossing and top free;
   - GitHub trending;
   - the Hacker News front page.
2. If the user named a space, add the sources for that space:
   - `trends.py apps --chart topgrossing --genre <id>` (genre ids are listed in the command output);
   - `trends.py formd --days 60 --q "<keyword>"`;
   - `trends.py bfs --sector <NAICS>`;
   - reddit-mcp-buddy trending and browse for that subreddit;
   - Exa search for news in the last 30 days.
3. Read across the sections and cluster items into **themes**. A theme that shows up in 2 or
   more independent sections is a **candidate**. Examples:
   - an app charting and a Form D raise in the same niche;
   - a GitHub repo and an HN thread on the same tool;
   - a Census sector growing plus related search demand.
4. Validate the top 3 to 5 candidates (next section).
5. Write `library/trends/<date>_<space>-trend-brief.md`. It holds:
   - a candidates table: theme, signals agreeing (n of 6), stage, verdict (act / niche it /
     skip), and the one number that shows it;
   - a line on what you would watch next.

   Add the candidates to the watchlist (`watch add ... --group <space>`).
6. Chat: the top 3 themes with verdicts, and the file path. Keep it short.

## Validate: is X real?

Pull one signal per row. Call it a trend only when **3 or more agree**.

| Signal | Command | Counts when |
|---|---|---|
| Search demand | `trends.py google "<term>" "<synonym>" --timeframe "today 5-y"`; `trends.py related "<term>"` for rising queries | Last 12 months above the prior 12, a higher base rather than one spike, recent 13 weeks also up |
| Sustained interest | `trends.py wiki "<Article>"` | Weak signal in 2026, because AI answers take traffic from Wikipedia. Use it only as a tie-breaker |
| Supply response | `trends.py bfs --sector <NAICS>`; `trends.py formd --days 120 --q "<term>"` | More businesses or raises in the space |
| Money | App Store top grossing by genre; Form D amounts; comparables' revenue (Private Sources in `OWNER.md`) | People are paying, not just looking |
| Builders | `trends.py github --since monthly`; `signals.py github "<term>"`; `signals.py npm/pypi` | Real usage growth (tech trends) |
| Conversation | reddit-mcp-buddy; `signals.py hn "<term>" --comments` | How-to questions, "what do you use for", complaints. News alone does not count |

**Stage labels** (the `watch` output applies these automatically):
- **Rising, near peak:** growth above 25% and at 70% or more of its 5-year peak. The best time to act.
- **Rising, volatile:** spiky growth. Check whether the spikes line up with news in `trends.py now`.
- **Rose, now cooling:** the last 13 weeks are below the same weeks a year earlier. Likely a
  fad or a news spike.
- **Steady / softening / falling:** self-explanatory. Falling while supply keeps rising means
  a late, crowded market.

**Verdict:**
- **Early:** demand rising, supply still thin. Act.
- **Crowded:** both rising. Find a niche slice.
- **Late or fad:** demand flat or falling while supply rises, or a spike that did not hold. Skip.

State the limits in the verdict:
- Google Trends is relative (0 to 100), not volume.
- Census sector data is national only.
- Form D misses bootstrapped companies.
- Seasonal terms must be compared on the same months year on year.

## Compare

Run `trends.py google "A" "B" "C"` (up to 5 terms, which share one scale, so they can be
compared directly). Add `related` on the leader. Report:
- which term leads;
- which is gaining fastest;
- whether any has crossed another in the last year.

## Watch

- `trends.py watch add "<term>" ... --group <name>`
- `trends.py watch list`
- `trends.py watch run`

`watch run`:
- fetches each term on its own 5-year scale;
- labels its stage;
- appends the result to `library/trends/watch_history.csv`;
- writes `library/trends/<date>_watch.md` with what changed since the last run, e.g.
  "rising, volatile -> rose, now cooling". Lead with those changes.

**If Google rate limits (429):**
- The run stops and marks the remaining terms "skipped".
- Rerun later: terms already fetched today are reused.
- Or add `SERPAPI_API_KEY` to `.env`, and failed calls fall back to SerpApi (250 free a month,
  1 search per term).

## After any run

- `python tools/lib.py index` (the category is `trends`).
- Use the watchlist groups the user already has (`trends.py watch list`) before inventing new ones.
- For a deep dive on a candidate, hand off to the `research` skill.
