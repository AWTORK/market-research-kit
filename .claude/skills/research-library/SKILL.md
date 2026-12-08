---
name: research-library
description: Find, file and organize the user's research in the research library - "what have I researched on X", "do we already have research on X", "file this research", "organize my research", "add this folder to the library", "reindex", or saving research done elsewhere (a chat answer, a doc, another project's Research folder) into one place.
---

# Research Library

Everything the user has researched is in one searchable place.
**Home (`$MR`):** `$MARKET_RESEARCH_HOME` if set, otherwise three folders above this file
(`<kit>/.claude/skills/<skill>/`). Reports live in `library/<category>/`.
Research that lives inside other projects is registered in `library/external.json`, so it is
indexed and searched without being moved. `INDEX.md` is the generated table of contents.

Categories: business-ideas, competitors, tools-products, github-repos, ai-agents,
markets-sizing, distribution-gtm, pmf-validation, web-design-integrations, trends, other.
To add one, create the folder `library/<new-category>/`; the tools pick it up.

## Find

`python "$MR/tools/lib.py" search <term> [<term> ...] --n 10` ranks reports and external
research, and prints matching snippets. Read the top hits before answering. Always cite the path.
For business topics, also run the Private Sources in `OWNER.md`.
`python "$MR/tools/lib.py" list [--category x]` lists everything.

## File

- **Research done in chat or a scratch file.** Run
  `python "$MR/tools/lib.py" new "<Title>" --category <cat> --tags a,b --question "..."`, then
  fill `report.md` from the template, keeping the content and adding sources and a verdict.
  Finish with `lib.py index`. Do not invent sources the chat did not have; mark the gaps instead.
- **A folder in `inbox/`.** Run `python "$MR/tools/lib.py" file inbox/<folder> --category <cat>`.
- **Research inside another project** (for example `SomeApp/Research/`). Register it in place,
  so the project keeps working:
  `python "$MR/tools/lib.py" register "<path>" --title "..." --category <cat> --tags a,b --verdict "..."`.
  Move files only when the user asks, because other projects' docs and skills may point at them.
- **Organize.** To sweep the user's projects folder for research that is not yet registered, search for
  `Research/`, `research/`, `reports/`, `Reviews/ideas/`, and `Business Brainstorm/` folders,
  and compare them against `library/external.json`. Register the new ones, skip copies
  (template examples and "- Copy" folders duplicate originals), and report what was added in
  one line.

## Rules

- One entry per research effort, not per file. Register the folder or its top brief.
- Pick the category by the decision the research feeds, not by its subject.
- Run `lib.py index` after every change. Never hand-edit INDEX.md.
