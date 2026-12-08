---
name: opportunity
description: End-to-end "what should we build" engine - discovers proven businesses AI can now deliver cheaper, screens them on an unbiased scorecard, researches the top ones, builds a validation kit (written outreach by default), pulls the owner in at decision points, and hands a validated idea to a build kit. Use for "what should I build", "find me a business", "run the opportunity pipeline", "validate X", "what's next in the pipeline", "move X to build".
---

# Opportunity Engine

**Home (`$MR`):** `$MARKET_RESEARCH_HOME` if set, otherwise three folders above this file.
Read `$MR/OWNER.md` first, every time. It holds the owner's constraints: the channels they will and
will not use, conflicts of interest to check (for example an employer's field), their budget and
hours, and spend approval rules. If it does not exist, ask the user to copy `OWNER.example.md` and
fill it in, or proceed on the defaults in that file and say so.

State lives in `$MR/library/opportunities/`:
- `pipeline.json` and `PIPELINE.md`, managed by `python tools/pipeline.py`;
- the scans;
- links to reports.

Stages, in order: discovered, screened, researched, validating, decision (owner), building,
launched, killed.

## 1. Discover (when asked "what should I build" or the pipeline is thin)

Run these and merge the candidates:
- `python tools/trends.py sweep`, and `trends.py watch run` if the watchlist is due: what is
  rising, what businesses are being started and funded.
- `python tools/trends.py bfs` and `trends.py formd --days 60`: which sectors are forming
  businesses and raising money.
- If a company library is configured (`BUSINESS_LIBRARY`, see `tools/opportunity_scan.py`):
  `python tools/opportunity_scan.py --n 60`, proven service businesses whose delivery AI can now
  do much more cheaply and whose customers came through channels the owner will use. Also run the
  Private Sources commands in `OWNER.md` for any niche the owner names.
- Without a company library: web research for comparables with stated revenue (founder interviews,
  broker listings such as Empire Flippers and Acquire, Indie Hackers revenue pages, GetLatka),
  each with its URL.
- Recent reports in `$MR/library/`, so nothing is re-proposed without new evidence.

Group the rows into distinct **business types**; twenty SEO agencies are one type. Add each type
with `pipeline.py add "<name>" --source scan --note "<best comparable and revenue>"`.

## 2. Screen

Score every discovered type 1 to 5 on the unbiased scorecard:

| Factor | Weight |
|---|---|
| Base-rate odds | 25% |
| Reaching buyers under OWNER.md | 25% |
| Speed to first revenue | 15% |
| Ceiling | 15% |
| Crowding | 10% |
| Risk | 10% |

- **Never add a "fit with past projects" factor.** Judge on market evidence only.
- **Hard filter:** if the only proven channel is one the owner rules out in `OWNER.md`, the type
  fails "reaching buyers" unless paid creators or ads can replace the founder.
- **Output:** a ranked table with the arithmetic shown, and an equal-weights sensitivity check.
  Move the top 2 or 3 to `screened`.
- **The owner sees names, not categories.** Every candidate is a specific business: who pays,
  what they get, the price, and a real comparable with revenue.

## Tournament (the full, repeatable screen)

Use this when the owner asks "what should I build" from scratch, or for a weekly or monthly
rerun. File it as one report with a `README.md` that maps every file, so the next run can compare.

1. **Field from data only.** A generator agent builds 15 to 25 business types from:
   - `opportunity_scan.py --json`, plus `--all-models` (when a company library exists);
   - `trends.py bfs` and `trends.py formd`;
   - comparables found by web research.

   Entry rules:
   - (a) 2 or more comparables at $10k+ a month, each with a source;
   - (b) the deliverable is mostly AI-doable;
   - (c) the comparables' first customers came through channels allowed by `OWNER.md`;
   - (d) no conflict of interest listed in `OWNER.md`.

   Earlier hand picks enter only if they pass the same rules. **Open each comparable's source and
   confirm the revenue is the company's own,** not a client's or a cumulative figure. Inflated
   comparables are the most common error in this step.
2. **Score with the rubric,** fixed in advance:

   | Criterion | Weight |
   |---|---|
   | Odds (verified comparables) | 20% |
   | Reaching buyers, quoting how the comparables' first customers came | 20% |
   | Cost and speed of the first signal (within the budget in OWNER.md) | 20% |
   | Fit to the owner's hours (one-off fixed offers beat retainers for part-timers) | 15% |
   | Ceiling | 10% |
   | Crowding and AI commoditization | 10% |
   | Delivery without hiring | 5% |

   Anchors: 5 means strong evidence for, 3 mixed or unknown, 1 evidence against. Also report an
   equal-weight rank.
3. **Read Google Trends against a control basket,** such as "marketing agency", "cleaning
   services" and "dentist". Broad "X services" searches can all rise together in a given year,
   so only rises above the controls count.
4. **Deep dives on the top 3,** one agent each, with a budget of 25 to 35 paid search calls. Cover
   buyers and prices, how the first 5 clients came and paid, the AI threat, voice of customer, unit
   economics at the owner's hours, and a test within budget with pass and kill lines.
5. **Skeptic and verifier in parallel.** Apply every correction. Never quietly keep a number that
   failed.
6. **File it:** `report.md`, merged `sources.md`, `README.md`, `brief.html`, the pipeline updates
   and the index.
7. **Stability:** on a rerun, compare ranks with the previous run (Spearman, top-3 overlap) and
   explain any change in the winner.

Budget: one tournament uses about 130 to 150 SerpApi calls, more than half the free monthly plan.
Check `python tools/search.py --usage` and your SerpApi account page first.

## 3. Research

For each screened type, run the `research` skill at deep depth, with the angle map. Answer these,
in addition to the standard playbook:
- **Where AI collapses the cost.** Unit economics before and after AI, per unit of delivery.
- **Counter evidence.** Is the deliverable being bundled into the buyers' existing software or
  platform?
- **Channels allowed by OWNER.md, ranked.** Include named lead sources and their terms.
- **Trend check.** The rule of 3 signals from the trends skill.

Then:
- `pipeline.py move <key> researched --evidence <report path>`.
- Publish the brief with `research-handoff`.

## 4. Validate

Fill `templates/validation-kit.md` into `<report folder>/validation-kit.md`:
- the offer;
- the free sample;
- the lead list source;
- a 3-email sequence;
- a written proof page;
- the pass and kill lines;
- the 14-day schedule;
- the owner actions.

Agents build everything that does not need the owner:
- the lead list;
- the sample pipeline, which is the product's core, built as the first code;
- the offer page;
- the email copy.

Set the owner's actions with `pipeline.py next <key> "<exact steps>" --owner`, then move the
opportunity to `validating`.

## 5. Decision (owner)

At day 14, or when a line is hit, write a one-page decision memo showing:
- the numbers against the lines;
- what the replies said;
- the recommendation.

Then run `pipeline.py move <key> decision`. The owner chooses build, pivot or kill.
- **Kill:** `pipeline.py kill <key> "<reason>"`. Keep the lesson in the report.

## 6. Build Handoff

Once the owner says build:
1. If `OWNER.md` names a build kit (a starter repo or project template), copy it into a new folder
   named for the business. Otherwise create the folder with a `CLAUDE.md`.
2. Write the project brief and PRD from the report's Build Handoff and the validation results.
3. Point its `CLAUDE.md` to the report.
4. Run `pipeline.py move <key> building --evidence <new folder>`.

This skill checks back at `launched`.

## Chat Style

Keep replies short: the verdict, the named businesses, what is waiting on the owner, and links.
The substance lives in the reports, the pages and PIPELINE.md.

## No Skipping

The No-Skip Rule and the business recommendation checklist in
`../research/references/rigor.md` apply to every step of this skill.
