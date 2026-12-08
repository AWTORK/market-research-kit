---
name: research
description: Deep, decision grade research on anything - businesses, ideas, competitors, product and tool landscapes, apps and reviews, GitHub repos, AI agents, integrations, market sizing, product market fit, distribution, trends (what is rising, what businesses are being started or funded, trend vs fad). Runs a scoped plan, parallel researcher agents, a gap loop with an explicit done gate, a skeptic and verification pass, then files the report into the research library with a Build Handoff for the team. Use for "/research <topic>", "research X", "look into X", "what's out there for X", "find tools/repos/apps for X", "competitor analysis", "is X a good idea", "size the market for X", "what's trending", "is X a fad", "what businesses are people starting".
---

# Research

The standard is an analyst at a top strategy firm who has to defend every number in front of a
skeptical partner. The output feeds a decision, and usually a build: reports go to a team that
builds an app, site or product from them. So every report ends in something a builder can act on.

**Home (`$MR`):** the kit's root folder. Use `$MARKET_RESEARCH_HOME` if it is set (the installer
sets it); otherwise it is three folders above this file (`<kit>/.claude/skills/research/`).
Tools run from there with `python`. Read `$MR/OWNER.md` if it exists: it holds the user's
constraints, stack, assets and private sources, and it outranks the defaults in this skill.

Read these references when the phase calls for them, not all up front:
- `references/playbooks.md` - per research type: sub questions, where to look, the table to build
- `references/sources.md` - source tiers, the channel list, free signal commands
- `references/rigor.md` - analytic standards, frameworks, confidence, the done gate, the no-skip rule
- `references/agent-briefs.md` - prompts for researcher, skeptic and verifier agents
- `references/angles.md` - the angle map every standard+ report must walk (teardowns, paywalls, ads, ASO, segments, international, creators, SEO)

## Depth

Pick from the user's words and the stakes, state it in one line, and go.

| Depth | When | Shape |
|---|---|---|
| quick | a single fact, a short list, "just tell me" | no agents, 5 to 10 sources, answer in chat, file only if asked |
| standard | a normal question | 3 to 5 sub questions, 3 researcher agents, 1 gap loop, 20+ sources |
| deep | **default** when it feeds a build, money or a team decision | 5 to 8 sub questions, 4 to 8 researchers across perspectives, 2 to 3 gap loops, skeptic and verifier, 40+ sources |
| max | "MIT level", "go all out", "exhaustive", high stakes | deep plus a quantitative model with scenarios, primary signal pulls, triangulated sizing, 60+ sources |

Quotas that make the depth real (the done gate checks the ones a script can see):

| Depth | Tool calls per agent | Full reads of primary sources per agent | Voice of customer | Sources per key finding | Agent notes in `raw/` |
|---|---|---|---|---|---|
| quick | none | 2 to 3 by the lead | optional | 1 | none |
| standard | 15 to 20 | 5+ | 15+ verbatim quotes from 2+ channels | 2+ | 2+ |
| deep | 25 to 35 | 8+ | 30+ quotes from 3+ channels, including 1 to 3 star reviews | 3+, 1 tier A or B, 2+ domains | 4+, plus `coverage.md` |
| max | 35 to 50 | 12+ | 60+ quotes from 4+ channels, a pain ranking with counts | 3+, 1 tier A or B, 2+ domains | 6+, plus `coverage.md` |

A "full read" means the page or document is opened and read (WebFetch, firecrawl), not judged by
its search snippet.

A multi agent Workflow is used only if the user opts in explicitly (says "use a workflow" or
"ultracode"). Otherwise use the Agent tool, several calls in one message so they run in parallel.

## Phase 0: Recall (always, 1 minute)

Do not redo work the user already owns.
1. `python "$MR/tools/lib.py" search <2 to 4 key terms> --n 8`. Read any strong hit.
2. Business, idea, niche, pricing or channel questions: also run any private source commands
   listed under Private Sources in `OWNER.md` (for example a library of company dossiers with
   sourced revenue). Cite them as evidence, labelled by their trust tier.
3. Say in one line what already exists and what this run will add. If a prior report fully answers
   it and is under 60 days old, offer to update it rather than start over.

## Phase 1: Scope

Write this down (it goes into the report's The Question and Method sections):
- **Asked**, then **Sharpened**: turn a vague topic into a question with a decision attached.
  "Research habit apps" becomes "Is there room for a new habit app aimed at X, and what would it
  have to do better than the top 10 to win users?"
- **Decision it feeds** and **who reads it** (the user, the team, a builder).
- **Type** from `references/playbooks.md` (can be two). Load that playbook.
- **Sub questions**: mutually exclusive, collectively exhaustive, 3 to 8 of them. Each one
  answerable and checkable.
- **Perspectives** (deep and max): pick 4 to 6 from customer, competitor, investor, builder or
  engineer, distributor or channel owner, skeptic, regulator. Each perspective asks different
  questions and searches different places. This is the STORM technique and it is the single best
  way to stop a report from being one-sided.
- **Angle map** (standard and above): go through `references/angles.md` and mark each angle
  covered, skipped (with a one-line reason), or not applicable. Missed angles are the most common
  failure of past reports, so this step is mandatory. The map goes in Method, and every skipped
  angle goes in Open Questions.
- **Done criteria** specific to this question, on top of the standard gate in `rigor.md`. For
  example "every tool with over 1k users in this space is in the table", or "a bottom up TAM
  inside 2x of the top down figure, or the gap explained".

Ask the user at most 2 questions, and only when the answer changes the plan (for example the
target customer, a budget, a geography). Otherwise state assumptions and proceed.

Create the report folder now so progress is saved:
`python "$MR/tools/lib.py" new "<Title>" --category <cat> --tags a,b,c --question "<sharpened>"`
Categories: business-ideas, competitors, tools-products, github-repos, ai-agents, markets-sizing,
distribution-gtm, pmf-validation, web-design-integrations, trends, other (or any folder the user
has added under `library/`).

## Phase 2: Gather

Standard and above: launch researcher agents in parallel (one message, several Agent calls,
`subagent_type: general-purpose`) using the brief in `references/agent-briefs.md`. Split the work
by sub question or by perspective, never so two agents search the same thing. Give each agent its
sub questions, the playbook's channel list for its slice, and the output schema.

While they run, pull the free primary signals yourself (see `references/sources.md`):
`python "$MR/tools/signals.py" github|repo|hn|appstore|npm|pypi|wayback ...` and
`python "$MR/tools/trends.py" google|related|now|wiki|bfs|formd|apps|github|hn ...`.
These are measured numbers, better than any blog's claim about traction. Use the installed MCP
servers where they fit: exa (search, similar companies), firecrawl (read pricing and feature pages),
mcp-appstore (app reviews), reddit-mcp-buddy (threads), idea-reality (does it already exist).
For any "is it growing" claim, apply the trends playbook's rule of 3 agreeing signals.

Mine primary data directly instead of quoting others' summaries of it:
- `signals.py reviews "<app>" --pages 10 --max-stars 3` for up to 500 recent App Store reviews of
  each top competitor; code the complaints into a pain ranking with counts.
- `signals.py reddit "<q>" --sub <subreddit> [--comments]` (falls back to the Arctic Shift archive)
  and the reddit MCP for threads in the communities where buyers gather.
- `signals.py appstore`, `npm`, `pypi`, `github`, `repo` for traction; `wayback` for age and price
  history; `trends.py formd`, `bfs` for money and supply.

Save raw material worth keeping (long quotes, data pulls, tables) into the report's `raw/` folder.
Log every source in `sources.md` with its tier and URL as you go (the done gate reads the URL to
check that a finding's sources are independent).

**Spot check the agents.** Before using an agent's return, open 2 or 3 of its cited sources
yourself. If a claim is not there, send the agent back, and treat the rest of its numbers as
unverified until the verifier clears them.

## Phase 3: Gap loop and done gate

After each round, update the coverage ledger in `raw/coverage.md`: sub questions as rows;
columns for status (answered / partial / open), source count, independent source count, best
tier, confidence, and the round it last changed. Below the table, log per round: new entities,
new numbers and new arguments found. Saturation is when that count is zero or close to it.
Then, per `references/rigor.md`:
1. **Gaps**: for each partial or open row write 1 to 3 targeted follow up queries (different
   wording, different channel, a primary source). Include at least one query hunting for counter
   evidence ("X failed", "X alternative", "why I stopped using X", "X lawsuit", "X shut down").
2. **Saturation**: the round is saturated when the new searches add no material entity, number or
   argument. Record what the last round found.
3. **Second wave.** At deep and max, do not close gaps by searching alone: launch a new round of
   agents, each owning a cluster of gaps, with the follow up queries and the channels that have
   not been tried. Give each the list of sources already found so they search elsewhere.
4. **Depth multipliers.** Before declaring saturation at deep or max, try the ones that fit:
   - *Primary data:* pull it (reviews, rating counts, filings, downloads) rather than citing a
     summary of it.
   - *History:* Wayback captures of competitors' pricing and feature pages, to see what they
     tried and dropped.
   - *International:* search in the top 1 or 2 non-English markets, in their language.
   - *Adjacent questions:* one step upstream (what the buyer does before) and downstream (what
     they do after), where competitors and substitutes hide.
   - *People:* founder interviews, podcasts and conference talks from the leaders, which say
     how they really got customers.
   - *Failure:* the strongest dead competitor, read to the post mortem.
5. **Stop** when the done gate passes, or the depth budget is spent. If stopping on budget,
   everything unfinished moves to Open Questions with the cheapest way to close it.

## Phase 4: Challenge (deep and max)

Run in parallel with the brief in `references/agent-briefs.md`:
- **Skeptic**: attacks the draft Bottom Line and Key Findings, and hunts for the strongest counter
  case, failed predecessors and survivorship bias.
- **Verifier**: re-opens the source behind every number in the Bottom Line, Key Findings and
  Numbers, and marks each confirmed, off (with the correct figure) or unsupported.
Fix what they find. Anything that did not survive gets cut or downgraded, never quietly kept.

## Phase 5: Synthesize

Fill `report.md` from the template. Rules that matter most (the rest are in `rigor.md`):
- The Bottom Line is written last. It is 3 to 5 sentences with the answer, the recommendation and
  the one number that matters. A reader who stops there should be able to decide.
- Every claim carries `[S#]` pointing into `sources.md`, plus a confidence level.
- Every number shows its arithmetic and labels each input as measured, reported or assumed.
- Use a framework only where it earns its place (see `rigor.md`). Never fill a framework just to
  have one.
- Separate what is known from what is inferred, and say so in the text.
- **Build Handoff** is mandatory for anything the team might build: target user and job to be done,
  must have features (each traced to a competitor gap or a complaint heard from customers),
  differentiators, what to leave out, pricing anchor, integrations and stack notes, distribution
  channel to test first, the riskiest assumption and the cheapest test of it.
- Business recommendations also meet the checklist in `rigor.md` (problem in the customer's words,
  jobs, why they pay, focus features, channel, live competitors, cheapest test).
- Set frontmatter: `verdict` (one line), `confidence`, `status: done` or `partial`, `sources: N`,
  `depth`.

## Phase 6: Check, file, deliver

1. `python "$MR/tools/done_check.py" "<report folder>"` and fix what fails, or explain in Open
   Questions why something cannot pass.
2. `python "$MR/tools/lib.py" index`.
3. In chat: the Bottom Line, the verdict, and the path. Keep it short; the substance lives in the
   report.
4. Offer in one line to publish it for the team (the `research-handoff` skill turns it into a
   shareable brief page). When the user said it is for the team, publish without asking.

## Rules That Always Apply

- **No skipping.** Follow the No-Skip Rule in `references/rigor.md`: when a source is blocked, fall
  back to the next one and keep going; read the full sample asked for; send agents back when they
  return a light pass.
- **Source coverage.** If `OWNER.md` lists corpora the user relies on (transcript libraries,
  podcasts, YouTube channels, newsletters), check each is complete for the topic before leaning on
  it, fill gaps first, and read matching items in full rather than skimming. Split big corpora
  across sub agents (about 30 items each), one structured note per source, and check the count
  processed against the list.
- **Source discovery.** On business research runs, expand the source list: find accounts, channels
  and communities that share real numbers and tactics on the topic, and add them to the source list
  named in `OWNER.md` if there is one.
