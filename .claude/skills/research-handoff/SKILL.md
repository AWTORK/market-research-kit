---
name: research-handoff
description: Turn a finished research report into a shareable team brief the builders can act on - decision, evidence, competitor landscape, and a build spec (users, must-have features traced to evidence, non-goals, stack and integrations, launch channel, riskiest assumption and its test). Publishes it as a private Artifact page and records the link in the report. Use for "share this with the team", "make a brief from the research", "handoff", "turn this into a spec", "/research-handoff <report>".
---

# Research Handoff

The team builds apps, sites and products from research. This skill turns a report
into the page they read before building. Builders need to know what to build, why, and
what to leave out. Keep the analyst's hedging out of it; the evidence stays one click away.

**Home (`$MR`):** `$MARKET_RESEARCH_HOME` if set, otherwise three folders above this file
(`<kit>/.claude/skills/<skill>/`).

## Steps

1. **Find the report.** If none is named, run `python "$MR/tools/lib.py" list` and pick the most
   recent, or ask when two are plausible. Read `report.md`, `sources.md`, and any `raw/` file the
   brief needs.
2. **Check it is ready.** Run `python "$MR/tools/done_check.py" "<folder>"`. If it fails on
   something material, such as an empty Build Handoff, uncited findings or too few sources, say
   so in one line and offer to finish the research first. Do not dress up weak research as a
   confident brief.
3. **Write the brief** as `<folder>/brief.html`. If a design or artifact skill is installed, load it before writing; otherwise write a clean,
   self-contained HTML page with no external dependencies.
   Sections, in order:
   - **Decision:** the verdict in one sentence, the confidence, and the one number that matters.
   - **Why:** the 3 to 5 findings that carry the decision, each with its source link.
   - **The field:** the competitor or options table, trimmed to the columns a builder cares
     about: what it does, price, what users love, what users hate.
   - **What we build:** target user and their job; must-have features, each tagged with the
     evidence behind it; the differentiator; non-goals; the pricing anchor.
   - **How we build it:** stack, integrations, APIs, the gotchas found in research, and the env
     and services needed.
   - **How we launch:** the first channel, the success threshold, and the timeline to judge it.
   - **Riskiest assumption:** the cheapest test, run before or alongside the build, with its
     pass or fail line.
   - **Open questions:** each with an owner-shaped next step.
   - **Footer:** research date, depth, source count, and the report path.
   Write in plain, specific language, with no filler adjectives.
4. **Publish** with the Artifact tool if one is available (`icon: "document"` or similar) and a
   one-sentence description. It starts private; the user shares it with the team when they
   choose. Without an Artifact tool, leave `brief.html` in the folder and give its path.
5. **Record the link:** add `artifact: <url>` to the report's frontmatter, then run
   `python "$MR/tools/lib.py" index`.
6. **Build kit (optional):** if the user is starting a build and `OWNER.md` names a build kit,
   offer to seed its project brief with the What We Build and How We Build It sections.
7. **Chat:** give the link and one line on what the brief recommends.
