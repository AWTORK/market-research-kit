# Playbooks

Pick the playbook that matches the question; a question can use two. Each playbook lists its sub
questions, the agent split, the table to build and the type-specific part of the done gate.
The items x fields method (Weizhena/Deep-Research-skills, from the RhinoInsight paper) runs
through all of them: fix the rows (entities) and columns (fields) before searching, and the
research is done when every cell is filled or marked "unknown, looked in X".

---

## competitors
Competitive landscape for a product or idea.
- **Sub questions:**
  - Who are the direct competitors?
  - Who are the adjacent alternatives: broader platforms, spreadsheets, manual work, doing
    nothing?
  - What does each charge, and on what value metric?
  - What do their users love, hate and leave them over?
  - How does each one acquire customers?
  - Who is growing and who is stalling?
  - Where is the gap?
- **Agents, in 3 waves:**
  - **Wave 1: profiles plus pricing.** Reverse-engineer each pricing model: the value metric,
    tier fences, anchoring, and switching costs.
  - **Wave 2: sentiment.** Mine reviews (G2, Capterra, app stores, the 2 and 3 star ones) and
    forums (Reddit, HN, Indie Hackers, niche communities). Build a *language map* of the exact
    words customers use, and list the *churn reasons*.
  - **Wave 3: GTM plus growth signals.** Cover channels, sales motion, content footprint,
    funding and hiring. Hiring tells you the stage: engineering heavy means building, sales
    heavy means scaling, support heavy means struggling.
  - Adapted from ferdinandobons/startup-skill `startup-competitors`, cloned in repos/.
- **Tables:**
  - A competitor matrix of name, URL, ICP, price and value metric, traction number, top praise,
    top complaint, channel, and last shipped.
  - A feature matrix rating each feature strong, adequate, weak or missing, with the gap row
    highlighted.
  - A channel opportunity map comparing competitor saturation against the opening on each
    channel.
- **Done when:**
  - every competitor that turns up in 2 or more "X alternatives" sources is in the matrix;
  - at least 2 adjacent alternatives are included;
  - each competitor has a price, a traction number and 3 verbatim reviews.
- **Deliverable extras:** a one-paragraph battle card per top 3 competitor, covering where they
  win, where they lose, and the line to use against them.

## tools-products
Finding the best tool, app or product for a job ("what should we use for X", "find apps that
do X").
- **Sub questions:**
  - What is the full set of options, including open source?
  - What does each actually do, as against its marketing page?
  - What does it cost at our scale?
  - What do real users report after 6 or more months?
  - How well does it integrate with our stack?
  - Is the company or project healthy?
- **Channels:**
  - G2 and Capterra category pages, AlternativeTo and Product Hunt;
  - Reddit "what do you use for X" threads and HN;
  - `signals.py appstore` for mobile and `signals.py github` for open source;
  - the vendor's docs and changelog, to see how fast it ships.
- **Table:** name, URL, what it does, price at our usage, open source (y/n), rating and count,
  integrations we need (y/n each), last update, strongest complaint, and verdict.
- **Done when:** the table has at least 10 candidates cut down to a shortlist of 3 with reasons,
  every shortlisted tool has been checked against its docs, and the pick is justified for our
  own use case.

## github-repos
Finding and judging repos to use, fork or learn from.
- **Sub questions:**
  - What exists?
  - Which projects are alive?
  - Which are good: code quality, docs, issue response?
  - Can we use it: license, stack fit?
  - What do users say?
- **Tools:**
  - `signals.py github "<q>" --n 30` with several phrasings, plus GitHub topics;
  - `signals.py repo a/b c/d` for health: commits in the last 90 days, contributors, bus
    factor, releases, issues opened against closed;
  - awesome lists; HN (`signals.py hn "<repo>"`); npm and PyPI downloads for real usage.
- **Red flags:**
  - archived;
  - no commits in 90 days;
  - a single maintainer doing over 80% of commits;
  - a star spike with no downloads;
  - no license (you can read it but not copy it);
  - AGPL when the plan is a closed SaaS.
- **Table:** repo, stars, commits in 90 days, last release, license, downloads, what it is, how
  we would use it (install, fork, port an idea, reference), and priority A/B/C.
- **Done when:** at least 3 search phrasings have been run and have saturated, and the health
  check has run on every A and B candidate. Clone the A picks into `repos/` shallowly
  (`git clone --depth 1`).

## ai-agents
AI agent products, frameworks, models and integration pieces.
- **Sub questions:**
  - What is the architecture: models, tools, orchestration, memory?
  - What products and frameworks exist, both open and closed?
  - What are the real capabilities, per benchmarks and user reports, not demos?
  - What are the costs per task?
  - How mature is the API or SDK?
  - What is the lock-in?
- **Recency:** 6 months maximum on anything used as evidence. Check changelogs and release
  dates. Model names and SDK APIs change fast, so verify each against current docs, not memory.
- **Channels:** official docs and changelogs, GitHub health, HN, arXiv for methods, X and
  Discord for practitioner reports, npm and PyPI downloads.
- **Table:** name, type (model, framework, product, MCP), what it does, pricing, open or closed,
  maturity signal, integration effort, and verdict.

## markets-sizing
How big, how fast, who pays.
- **Method:**
  - Build the size bottom up: count of target buyers (from Census, BLS, industry bodies, app
    rating counts, LinkedIn counts) × realistic reachable share × price × purchase frequency.
  - Cross-check top down against the revenue of public comps, GetLatka SaaS figures and analyst
    figures (tier D unless their method is shown).
  - Show bear, base and bull cases.
- **Sub questions:**
  - Who exactly is the buyer, and how many are there?
  - What do they spend today on the problem, including workarounds?
  - What is the growth driver?
  - What is the realistic obtainable share in 3 years?
- **Done when:** the bottom-up and top-down figures agree within 3x or the gap is explained,
  every input is labelled measured, reported or assumed, and there is a sensitivity table on the
  2 biggest assumptions.

## business-ideas
"Is X a good idea?"
- **Order:**
  1. Comparables with real revenue (Private Sources in `OWNER.md`, founder interviews, broker listings).
  2. Base rates from YC and Failory.
  3. Competitors (a light version of the competitors playbook).
  4. Demand evidence: search volume, paying alternatives, workarounds.
  5. Unit economics.
  6. Distribution.
  7. Founder fit with the skills and assets in `OWNER.md`.
- **Verdict format:** strong or weak on each of demand, competition, economics, distribution and
  fit. Then the sharper version of the idea, the kill criteria, and the cheapest true test.
  This matches the user's idea chat flow: library evidence first, then verdict and comparables,
  then strong and weak points, then the sharper version.

## pmf-validation
Testing whether something has, or could get, product market fit, and the tools and services to
test it with.
- **Sub questions:**
  - What signal would prove demand for this specific product?
  - What is the cheapest test that produces that signal: fake door, landing page with
    preorders, concierge, waitlist with a deposit, a small paid ad test?
  - Which tools and services run those tests: survey tools, landing page builders, user
    interview recruiting (User Interviews, Respondent), prototype testing (Maze, Lyssna),
    analytics (PostHog, Amplitude), PMF survey tools?
  - What benchmarks count as a pass (the Sean Ellis 40% bar, retention curves, conversion
    rates by channel)?
- **Channels:** tool review sites, Lenny's and Reforge material (tier B/C), founder write-ups of
  validation tests and waitlists, and founder postmortems.
- **Deliverable extras:** a test plan with the hypothesis, the test, the tool, the cost, the
  duration, and the pass or fail threshold, stated before running.

## distribution-gtm
How to reach buyers, and the distribution layer: channels, partners, marketplaces, platforms.
- **Sub questions:**
  - Where do the target buyers already gather, and in what numbers?
  - Which channels won for comparable products, with evidence?
  - What does each channel cost per reach and per customer?
  - What marketplaces, integrations or partners carry distribution built in (app stores,
    Shopify, Zapier, Slack, Chrome Web Store, agencies, affiliates)?
  - What is the first channel to test and its success threshold?
- **Channels:** founder interviews and revenue reports that say how the first customers came,
  Private Sources in `OWNER.md`; competitors' traffic sources (SimilarWeb free pages),
  their content and SEO footprint, their ad libraries (Meta Ad Library, Google Ads Transparency).
- **Table:** channel, evidence that it worked for a comparable product (with number and source),
  cost signal, fit with our product, and effort.

## web-design-integrations
Site and app building blocks, integrations, APIs and design patterns.
- **Sub questions:**
  - What are the options: services, SDKs, component libraries, templates?
  - What is the docs quality and developer experience?
  - What is the pricing at our scale?
  - What are the limits: rate limits, quotas, gotchas?
  - How well does it fit the stack? The user's default stack is Next.js on Vercel with
    Supabase unless `OWNER.md` names another; check the platform's marketplace first.
  - What do the best-in-class examples do?
- **Channels:** official docs and API references (tier A), npm downloads, GitHub health, the
  Vercel and Shopify marketplaces, BuiltWith for adoption, galleries of live sites (for design
  patterns, fetch and study 5 or more real examples).
- **Deliverable extras:** an integration sketch covering the auth, the data flow, the webhook or
  API calls, the env vars needed and the known gotchas, so a builder can start without redoing
  the research.

## trends
Covers what is trending, what businesses are being started, and whether X is rising or just a
fad. The category is usually markets-sizing or business-ideas. Tag it `trends`.

**The core rule:** one signal is noise. Call something a trend only when three or more
independent signals move the same way.

- **Sweep** (for "what's trending" with no topic):
  - `trends.py now` (today's searches);
  - `trends.py bfs` (which sectors of new business applications are growing, US level);
  - `trends.py formd --days 14` (who just raised money, grouped by industry);
  - `trends.py apps --chart topgrossing --genre <id>` (what people pay for);
  - `trends.py github --since weekly` (what developers are adopting);
  - `trends.py hn`;
  - the reddit-mcp-buddy trending and browse tools.
  Then cluster the results into themes. A theme that shows up in 2 or more sources is a
  candidate.
- **Validate** a candidate or a named topic, one signal from each row:

| Signal | Tool | What counts |
|---|---|---|
| Search demand | `trends.py google "<term>" "<synonym>" --timeframe "today 5-y"`, and `related` for rising queries | Last 12 months above the prior 12, and not just one spike. Check the shape. |
| Sustained interest | `trends.py wiki "<Article>"` | Year-on-year growth over 3 months, not a single-month spike |
| Supply response | `trends.py bfs --sector <NAICS>`, `formd --q "<term>"` | New businesses or raises in the space are increasing |
| Money | App Store top grossing, Form D amounts, comparables' revenue | People are paying, not just looking |
| Builders | `trends.py github`, `signals.py github/npm/pypi` | Real usage growth, for tech trends |
| Conversation | reddit-mcp-buddy, `signals.py hn` | Complaints, how-to questions, "what do you use for", not just news |

- **Trend or fad:**
  - A fad spikes and then falls below half of its peak within 6 months, and the spike tracks a
    news event (check the news items in `trends.py now`).
  - A trend steps up and holds a higher base, and supply follows: new businesses, raises and
    apps.
  - Always report "now X% of peak" alongside growth.
  - For seasonal terms, compare the same months year on year.
- **What makes sense:** end with a small table: theme, signals agreeing (n of 6), stage (early:
  search is rising but supply is thin; crowded: both search and supply are up; late: search
  is flat or falling while supply is still rising), and verdict. Early means act; crowded
  means find a niche slice; late or fad means skip.
- **Limits to state in the report:**
  - Google Trends is relative (0 to 100), not volume.
  - Census sector data is national only; states have totals only.
  - Form D covers only companies that file, which excludes most bootstrapped businesses.
  - Wikipedia skews to informational interest.
