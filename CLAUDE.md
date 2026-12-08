# Market Research Kit

This folder is a research engine for Claude Code: it finds what to build, researches it to a
decision grade standard, validates it cheaply, and hands it to a build. Read `OWNER.md` first if
it exists (copied from `OWNER.example.md`): it holds the user's constraints, stack, assets and
private sources, and it outranks the defaults in the skills.

## Use the skills

The skills live in `.claude/skills/`. `install.ps1` or `install.sh` links them into
`~/.claude/skills`, so they work from any folder.
- `/research <topic>`: the full method, from recall through scope, parallel agents, gap loop,
  done gate, skeptic and verifier, to a filed report with a Build Handoff.
- `/trends`: sweeps, trend vs fad validation, and a watchlist.
- `/opportunity`: the full loop. Discover, screen (unbiased scorecard), research, validate (kit),
  owner decision, build handoff. State in `library/opportunities/PIPELINE.md`.
- `/research-library`: find, file, register and reindex research.
- `/research-handoff`: turn a report into a team brief page.

## Layout

| Path | What |
|---|---|
| `library/<category>/<YYYY-MM-DD>_<slug>/` | One research effort: `report.md`, `sources.md`, `raw/`, optionally `brief.html`. Git-ignored. |
| `library/external.json` | Research that lives in other projects, registered in place |
| `INDEX.md` | Generated table of every report. Do not hand-edit. |
| `inbox/` | Drop zone for unfiled research; file it with `lib.py file` |
| `templates/report.md` | The report skeleton, including the done gate checklist |
| `templates/validation-kit.md` | 14-day written outreach validation test |
| `tools/lib.py` | new, search, index, register, list, file |
| `tools/done_check.py` | Mechanical done gate for a report |
| `tools/search.py` | Web search for agents: 7-day cache, then Brave, Tavily, SerpApi; `--usage` shows monthly calls |
| `tools/signals.py` | Free measured signals: github, repo health, hn, reddit (archive fallback), appstore, App Store reviews, npm, pypi, wayback |
| `tools/trends.py` | Google Trends, trending now, Wikipedia views, Census new businesses, SEC Form D raises, app charts, GitHub trending, HN, watchlist, sweep |
| `tools/pipeline.py` | Opportunity stages, owner actions, PIPELINE.md |
| `tools/opportunity_scan.py` | Optional: ranks a private company library by AI-doable delivery and allowed channels |
| `tools/grade_apis.py` | Tests each key in `.env`, writes API-SCORECARD.md |
| `tools/setup_mcps.ps1`, `.sh` | Installs the research MCP servers, keyed where `.env` has a key |
| `.env` | API keys (git-ignored); see `.env.example` |
| `OWNER.md` | The user's profile (git-ignored); see `OWNER.example.md` |
| `repos/`, `mcp/`, `.cache/` | Local clones, MCP server code and caches (git-ignored) |

## Rules

- Search the library, and the Private Sources in `OWNER.md`, before researching anything new.
- Every claim is cited `[S#]` against `sources.md` with a tier, and every finding carries a
  confidence level.
- A report is done only when `tools/done_check.py` passes, or when its failures are explained
  under Open Questions.
- Research inside other projects is registered in place, not moved, because those projects
  point at it.
- Run `python tools/lib.py index` after any change.
- Never commit `.env`, `OWNER.md` or anything under `library/` to a public remote.
