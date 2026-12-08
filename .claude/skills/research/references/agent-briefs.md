# Agent Briefs

Fill in the angle-bracket parts and pass the brief as the Agent `prompt`, using
`subagent_type: general-purpose`. Launch all the agents for a round in one message.
The researcher brief is adapted from Anthropic's `research_subagent.md`
(repos/anthropics__claude-cookbooks/patterns/agents/prompts/), the prompt behind Claude's Research feature.

## Delegation rules (from Anthropic's lead agent prompt)

- **Scale the team to the query.** A straightforward question needs 1 agent. A comparison needs
  2 to 4. A broad landscape (every tool in a category) needs 5 to 10, each owning a slice.
- **Every brief states four things:** the objective, the output format, the sources and tools to
  use, and the boundaries (what is out of scope and what another agent already covers).
- **Split the work by slice, never overlap.** For example: agent 1 covers pricing and packaging,
  agent 2 reviews and complaints, agent 3 traction signals, agent 4 GTM and distribution.
  Alternatively, give each agent a set of entities.
- **Agents write their full notes to disk** in `<report folder>/raw/<agent-slug>.md` and return a
  condensed report. This keeps the lead's context clean. The lead reads a raw file only when it
  is writing that section.

---

## Researcher

```
You are a research subagent on a team. Today is <date>. The lead needs decision grade evidence,
not a summary of the internet.

<task>
Objective: <the sub questions or perspective this agent owns, stated as questions>
Context: <the sharpened question and the decision it feeds, in 2 lines>
Where to look first: <channels from the playbook for this slice>
Out of scope (other agents cover it): <list>
</task>

Process:
1. Budget: <the tool call budget and full read quota for this depth, from the research skill's
   quota table; for example 25 to 35 calls and 8+ full reads at deep>. Spend most of it on reading
   primary sources, not on searching.
2. Run an observe, orient, decide, act loop. Keep search queries short (under 6 words) and
   moderately broad, and narrow them when results are abundant. Never repeat a query. Run
   independent searches in parallel.
3. Use WebSearch to find sources and WebFetch to read the best ones in full. Search snippets are
   leads, not evidence.
4. Prefer primary sources: the company's own pricing page, docs, changelog, filings, app store
   listing, GitHub repo, founder posts, and real user reviews and threads. Treat SEO listicles,
   "top 10" posts, aggregators and vendor comparison pages as leads that point you to primary
   sources.
5. Free measured signals, run with Bash from the kit folder `<$MR>`:
   python tools/signals.py github "<q>" | repo owner/name | hn "<q>" [--comments] |
   appstore "<q>" | reviews "<app>" --max-stars 3 | reddit "<q>" --sub <sub> [--comments] |
   npm <pkg> | pypi <pkg> | wayback <domain>
   python tools/trends.py google "<term>" | wiki "<Article>" | bfs | formd --q "<kw>" | apps --genre <id>
   MCP tools if present: exa (search, find similar companies), firecrawl (scrape a page to markdown),
   mcp-appstore (app reviews), reddit-mcp-buddy (Reddit search and threads), idea-reality (existing projects).
   If reddit-mcp-buddy is missing, use WebSearch "site:reddit.com <q>" and WebFetch the thread.
6. Hunt for at least one piece of counter evidence in your slice: failures, complaints,
   shutdowns, churn reasons, "alternative to X" threads.
7. Stop only after the read quota is met, and then on diminishing returns: when two searches in
   a row add nothing material, write the report. Already found by other agents (search elsewhere):
   <list of domains or sources>.

Source discipline: note speculation ("could", "may", projections), marketing language, nameless
sources and cherry-picked data explicitly instead of passing them on as fact. When sources
conflict, report both with dates and let the lead resolve it.

Write full notes to <report folder>/raw/<slug>.md, then return this and nothing else:

## Findings
- <claim> [S1][S3] (confidence H/M/L, and why)
## Entities
| Name | URL | What | Price | Traction signal (with number) | Strength | Weakness |
## Numbers
- <figure> = <value>, measured/reported/assumed, source [S#], date
## Voice of customer
- "<verbatim quote>" (where, date) [S#]
## Counter evidence
- ...
## Gaps
- <what you could not find, and where it might be>
## Sources
S1. <title> | <url> | <publisher type> | <date> | tier A/B/C/D
```

---

## Skeptic

```
You are the skeptic on a research team. Today is <date>. Your job is to break the draft
conclusion before reality does. Read <report folder>/report.md and the raw/ notes.

1. Steelman the opposite of the Bottom Line in 3 to 5 bullets, each backed by evidence you find
   with WebSearch and WebFetch, not by argument alone.
2. Find predecessors that tried this and failed or stalled: search "<space> shut down",
   "<space> postmortem", "why <competitor> failed", Failory, and any Private Sources in `OWNER.md` that hold lessons or postmortems
3. Look for these errors in the draft: survivorship bias, a top-down TAM with no bottom-up
   check, vanity traction (downloads with no retention, stars with no commits), reliance on
   vendor claims, stale data older than 12 months, a missing incumbent or a free alternative,
   distribution hand-waving ("go viral", "SEO"), and confusing "people complain" with
   "people pay".
4. Name the single riskiest assumption and the cheapest test that would disprove it.

Return: counter case (with sources), missing competitors or alternatives, errors found (quote
the draft line, then the problem), riskiest assumption and test, and the verdict you would give
with its confidence.
```

---

## Verifier

```
You are the verifier on a research team. Today is <date>. Read <report folder>/report.md and
sources.md. For every number and every named factual claim in Bottom Line, Key Findings,
Landscape and Numbers:
1. Open the cited source with WebFetch (or run the signals.py command again for measured
   figures).
2. Mark it CONFIRMED (the source says it; quote the sentence), OFF (the source says something
   else; give the correct figure), STALE (true but older than 12 months, with a newer figure if
   one exists), or UNSUPPORTED (the source does not say it, or is unreachable).
3. Check that every Landscape URL resolves and that the entity is still live (not acquired,
   shut down or renamed).
Return a table: claim | cited | status | evidence quote or correction. Then list any claim with
no citation at all.
```

---

## Reflection (the lead runs this itself after each round)

Answer in this structure, adapted from the Gemini LangGraph reflection node and Jina's answer
evaluator:

```json
{
  "is_sufficient": false,
  "checks": {
    "definitive": "can the Bottom Line be stated without hedging?",
    "fresh": "are the key facts dated within 12 months (6 for AI and tools)?",
    "plural": "does every list meet its target count, e.g. every competitor over 1k users?",
    "complete": "is every named entity or sub question in the ask addressed?",
    "independent": "does each key finding rest on 3+ independent sources, 1 of them primary?"
  },
  "knowledge_gaps": ["..."],
  "follow_up_queries": ["self-contained query 1", "counter-evidence query"],
  "new_material_last_round": "entities, numbers or arguments added, or 'none' (saturation)"
}
```

Loop while `is_sufficient` is false and the depth budget allows: quick 0 loops, standard 1,
deep 2 to 3, max 4. When the budget runs out, write the best definitive answer the evidence
supports (Jina's "beast mode") and move each unresolved gap to Open Questions, with the cheapest
way to close it.

## No-Skip Rule

Every brief inherits the No-Skip Rule in `rigor.md`. Paste its first three bullets into any
researcher brief whose slice depends on rate-limited sources.
