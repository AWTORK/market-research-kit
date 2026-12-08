# Market Research Kit

Decision grade market research inside Claude Code. Five skills and a set of small, keyless
Python tools that turn "research X" into a cited, challenged, checked report that ends in a build
spec, plus trend tracking and a full "what should I build" pipeline.

The bar: an analyst who has to defend every number in front of a skeptical partner. Every claim
is cited and tiered, every number shows its arithmetic, a skeptic and a verifier attack the draft,
and a done gate decides when the research is finished: it fails a deep report whose findings rest
on fewer than three sources, or on no primary source.

## What You Get

| Skill | Say | What happens |
|---|---|---|
| `research` | `/research <topic>` | Recall what you already have, sharpen the question, split it into sub questions, run parallel researcher agents, loop on gaps until saturation, run a skeptic and a verifier, file the report with a Build Handoff |
| `trends` | `/trends`, "is X a fad" | Sweep six live sources for what is rising, validate a term with the rule of 3 agreeing signals, compare terms, keep a watchlist |
| `opportunity` | "what should I build" | Discover proven businesses, screen them on a fixed scorecard, research the top ones, build a 14-day validation kit, hand the winner to a build |
| `research-library` | "what have I researched on X" | Search, file and register research from anywhere on disk |
| `research-handoff` | "share this with the team" | Turn a report into a one-page brief for builders |

Research depth is picked from how you ask: **quick** (answer in chat), **standard** (3 agents,
20+ sources), **deep** (default for anything that feeds a build or money: 4 to 8 agents, skeptic
and verifier, 40+ sources) and **max** ("go all out": scenarios, primary data pulls, 60+ sources).

## Install

Needs [Claude Code](https://claude.com/claude-code) and Python 3.10+. Node.js, `git`, the GitHub
CLI (`gh`) and [uv](https://docs.astral.sh/uv/) are optional extras for some signals and MCP servers.

```bash
git clone https://github.com/AWTORK/market-research-kit
cd market-research-kit
```

**Windows:**
```powershell
powershell -ExecutionPolicy Bypass -File install.ps1 -Mcp
```

**Mac or Linux:**
```bash
bash install.sh --mcp
```

The installer:
1. copies `.env.example` to `.env` and `OWNER.example.md` to `OWNER.md` (both git-ignored);
2. links each skill into `~/.claude/skills`, so the skills work from any folder;
3. sets `MARKET_RESEARCH_HOME` to the cloned folder, which is where reports are filed;
4. installs the one Python package (`trendspy`, for Google Trends);
5. with `-Mcp` / `--mcp`, installs the research MCP servers (Exa, Firecrawl, Reddit, App Store,
   idea-reality), using keyed versions wherever `.env` has a key.

Then restart Claude Code, fill in `OWNER.md`, and try `/research <topic>`.

If you already have skills with the same names in `~/.claude/skills`, the installer leaves them
alone; rerun with `-Force` / `--force` to replace them.

## Make It Yours: OWNER.md

`OWNER.md` is the profile every skill reads first, and it outranks the skill defaults. Put in it:
the channels you will and will not use to get customers, your hours and test budget, any conflict
of interest to check, your default stack, the assets a new idea could plug into, and any private
sources (a library of company dossiers, transcript archives) the skills should search before the
open web. It never leaves your machine.

## Keys (All Optional)

Everything runs without keys. Each key in `.env` raises a limit or unlocks a source; the sign-up
link sits above each line in `.env.example`. In priority order:

1. **SerpApi**: Google results and Google Trends related queries (Google blocks these without it).
2. **Brave** and **Tavily**: the free engines `tools/search.py` tries before SerpApi.
3. **Exa** and **Firecrawl**: better company search and full page crawl.
4. **Apify**: scrapers for G2, Capterra, Trustpilot and more.

After adding keys, rerun `tools/setup_mcps.ps1` or `tools/setup_mcps.sh`, and check them with
`python tools/grade_apis.py`.

## The Tools

All standard library Python except Google Trends. Run from the kit folder; add `--json` for raw data.

```bash
python tools/lib.py new "Habit App Landscape" --category competitors --tags habits,apps
python tools/lib.py search habit tracker --n 10
python tools/done_check.py library/competitors/2026-12-08_habit-app-landscape

python tools/signals.py github "deep research agent" --min-stars 100   # needs gh
python tools/signals.py repo owner/name                                # repo health, bus factor
python tools/signals.py hn "claude code skills" --comments
python tools/signals.py appstore "habit tracker"
python tools/signals.py reviews "HabitKit" --max-stars 3       # up to 500 App Store reviews, complaints only
python tools/signals.py reddit "habit tracker" --sub productivity   # with an archive fallback
python tools/signals.py npm react-email resend
python tools/signals.py wayback example.com

python tools/trends.py google "padel" "pickleball" --timeframe "today 5-y"
python tools/trends.py now                       # what the US is searching today
python tools/trends.py bfs --sector NAICS54      # Census new business applications
python tools/trends.py formd --days 14 --q "ai"  # who just raised money (SEC Form D)
python tools/trends.py apps --chart topgrossing --genre 6013
python tools/trends.py sweep                     # all of the above in one report
python tools/trends.py watch add "ai receptionist" --group ai && python tools/trends.py watch run

python tools/search.py "best cold email tools 2026"   # cache, then Brave, Tavily, SerpApi
python tools/pipeline.py list
```

## How A Research Run Works

1. **Recall.** Search the library and your private sources first, so nothing is redone.
2. **Scope.** Sharpen the question, name the decision it feeds, split it into mutually exclusive
   sub questions, pick 4 to 6 perspectives (customer, competitor, investor, builder, skeptic), and
   walk the angle map (competitor teardowns, paywalls, ad creatives, ASO, segments, international,
   creators, SEO gaps).
3. **Gather.** Parallel researcher agents each own one slice and write full notes to `raw/`.
   Measured signals (GitHub health, app rating counts, HN reception, downloads, domain age, search
   trends, business formation, funding filings) back the claims.
4. **Gap loop.** After each round: is the answer definitive, fresh, plural, complete and
   independently sourced? Search again until the last round finds nothing new.
5. **Challenge.** A skeptic argues the opposite case and hunts failed predecessors; a verifier
   reopens the source behind every number.
6. **File.** `done_check.py` gates the report, the index is rebuilt, and the report ends with a
   Build Handoff: who it is for, must-have features traced to evidence, what to leave out,
   pricing anchor, stack, first channel, and the riskiest assumption with its cheapest test.

## Your Research Stays Private

`library/`, `inbox/`, `INDEX.md`, `.env` and `OWNER.md` are git-ignored, so this repo can be
public while your reports stay on your machine. To sync your reports between computers, make
`library/` its own **private** git repo (`cd library && git init`, push to a private remote) and
clone it into `library/` on the other machine.

## Credits

The method borrows from open work, adapted here:
- Anthropic's research subagent prompt in [claude-cookbooks](https://github.com/anthropics/claude-cookbooks) (researcher brief, delegation rules)
- [STORM](https://github.com/stanford-oval/storm) (perspective-guided question asking)
- [Jina node-DeepResearch](https://github.com/jina-ai/node-DeepResearch) (definitive, plurality and completeness checks; answer when the budget runs out)
- [Gemini fullstack LangGraph quickstart](https://github.com/google-gemini/gemini-fullstack-langgraph-quickstart) (reflection step)
- [Weizhena/Deep-Research-skills](https://github.com/Weizhena/Deep-Research-skills) (items by fields coverage)
- [ferdinandobons/startup-skill](https://github.com/ferdinandobons/startup-skill) (three wave competitor research)
- MCP servers: [Exa](https://exa.ai), [Firecrawl](https://firecrawl.dev), [reddit-mcp-buddy](https://www.npmjs.com/package/reddit-mcp-buddy), [mcp-appstore](https://github.com/appreply-co/mcp-appstore), idea-reality-mcp

## License

MIT. See `LICENSE`.
