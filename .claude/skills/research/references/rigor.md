# Rigor

What separates a decision grade report from a well written summary.

## Standards

1. **Answer first.** The Bottom Line states the answer, the recommendation and the number that
   matters. No throat clearing.
2. **Every claim has a source, a date and a confidence level.** Confidence means:
   - **High**: 3 or more independent sources, at least 1 tier A, consistent with each other, and
     under 12 months old.
   - **Medium**: 2 sources, or tier B/C only, or some disagreement that has been explained.
   - **Low**: 1 source, a vendor claim, an inference, or stale data. Say which.
3. **Known vs inferred.** Mark inference in the text: "Inferred from X and Y:". Never let an
   inference read like a fact.
4. **Numbers show their work.** Write every figure as inputs, then arithmetic, then result, and
   label each input as measured, reported or assumed. Round honestly. Give ranges when the
   inputs are uncertain.
5. **Bottom up beats top down.** Size a market as the number of reachable buyers × the share
   you can realistically win × the price × the purchase frequency. A top-down analyst figure is
   only a cross check. If the two differ by more than 3x, explain why.
6. **Base rates before stories.** Before judging a specific idea, say how often ideas like it
   succeed. Sources: YC outcomes, Failory, and category churn benchmarks.
7. **Traction is behaviour, not attention.** Rank evidence from strongest to weakest: paid
   usage and retention, then reviews, rating counts and downloads, then stars and signups, then
   press and hype. A repo with 20k stars and no commits in 90 days is dead.
8. **Recency.** Flag any key fact older than 12 months. For AI tools and agents, flag anything
   older than 6 months, because the field turns over faster than that.
9. **Counter evidence is searched for, not stumbled on.** Run at least one explicit
   counter-evidence query per key finding. The report must contain a real Counter Evidence
   section.
10. **Distinguish complaint from willingness to pay.** "People hate X" is not demand. Demand is
    people paying for a bad solution, building workarounds, or switching.

## Frameworks: use one only when it answers the question

| Question | Framework |
|---|---|
| Will anyone want this? | Jobs to be done (the job, the current solution, what hurts about it, how often), plus the "hair on fire" test: are they already paying or hacking around it? |
| How big is it? | Bottom-up TAM/SAM/SOM, cross-checked against comps' revenue |
| Can we win? | Competitor matrix with a gap column; positioning map on the 2 axes buyers actually choose on |
| Is it defensible? | 7 Powers: scale economies, network effects, counter-positioning, switching costs, brand, cornered resource, process power |
| How attractive is the market structure? | Porter's five forces, only for markets with established players |
| Will the economics work? | Unit economics: CAC by channel, gross margin, payback in months, LTV/CAC, with every input labelled |
| How do we reach people? | Channel map: where the buyers already gather, cost per reach, the proof that a similar product won there (founder interviews on first customers) |
| Is it product market fit? | Sean Ellis test (40% "very disappointed"), retention curve flattening, organic share of acquisition, and the cheapest true test (a fake door, a concierge MVP, a preorder) |
| Which option? | A weighted decision matrix with its weights stated up front, plus a sensitivity check (does the winner change if the top weight moves ±20%?) |
| What could happen? | Scenarios (bear, base, bull) with the one or two drivers that separate them and the probability of each |

## Done gate

Research is done when all of these hold, or when the depth budget is spent and every
unmet item is recorded under Open Questions with the reason and the cheapest way to close it.

1. **Answered:** each sub question is marked answered, or is in Open Questions with a reason.
2. **Definitive:** the Bottom Line can be stated without hedging words (Jina check).
3. **Independent:** each key finding has 3+ independent sources, at least 1 tier A or B.
4. **Plural:** every list meets its target, e.g. "every competitor with over 1k users" or
   "top 10 by rating count" (Jina plurality check).
5. **Complete:** every entity the user named is covered (Jina completeness check).
6. **Saturated:** the last round of searches added no material new entity, number or argument.
7. **Challenged:** counter evidence was searched for, and at deep depth or above the skeptic ran.
8. **Verified:** every figure in the Bottom Line, Key Findings and Numbers was re-checked
   against its source (the verifier at deep and above; the lead itself at standard).
9. **Fresh:** key facts are dated; stale ones are flagged.
10. **Actionable:** the Build Handoff is filled wherever a build is plausible.

`tools/done_check.py` checks the mechanical parts: sections filled, citation counts, source
tiers, URLs present, frontmatter, dates. Checks 2, 6 and 7 are judgement calls, so record them in
the Method section.

## Writing

- Lead each section with its conclusion, then the evidence.
- Tables for comparisons, prose for reasoning.
- Name specific numbers, companies and dates. Delete every sentence that would be equally true
  of any other market.
- No filler adjectives: "robust", "cutting edge", "seamless", "game-changing".
- Keep the whole report about 1,500 to 4,000 words. Push detail into raw/ and link to it.

## No-Skip Rule

Skipping research steps is not allowed. Every agent and every run completes every step it was given.
- If a source is blocked, rate limited or out of quota, switch to the next one and keep going:
  - `tools/search.py`: Brave, then Tavily, then SerpApi;
  - Firecrawl or Exa;
  - the Reddit MCP;
  - the Arctic Shift archive;
  - the App Store MCP or the iTunes API.
  Note what was blocked; never stop there.
- Read the full sample requested, for example 25 to 40 dossiers. A "light pass" is a failed run. Resume or relaunch the agent until it is complete.
- Every claim needs a checked source. Anything still unverified after trying every route goes in Open Questions, with the routes tried.
- The orchestrator checks each agent's return for skipped steps and sends it back to finish before using its results.

## Business Recommendation Checklist

Every business recommendation states:
- the problem in the customer's words, who has it, and the trigger moment;
  - the practical and the emotional job;
- why they pay and the price;
- the 1 or 2 focus features and how simple the interface is;
- how it gets customers through the channels allowed in `OWNER.md`;
- competitors (checked live) and our edge;
- the cheapest test, with pass and kill lines.
