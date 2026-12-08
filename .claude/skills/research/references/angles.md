# Angle Map

The checklist that stops a report from missing whole angles. For each angle, mark it
**covered**, **skipped** (with the reason), or **not applicable**. Write the result as a table in
Method. Angles marked ★ are the ones past reports missed; cover them by default for any product,
app or business idea.

## Product and competitors

| Angle | What "covered" means | How |
|---|---|---|
| ★ Competitor teardown | For the top 3 to 5 rivals: the onboarding flow step by step; what is free and what is paid; the paywall screen (price, trial, anchor, copy); the aha moment; the retention hooks (streaks, notifications, reminders) | App Store screenshots and descriptions (mcp-appstore); Firecrawl on their site and pricing page; YouTube "app walkthrough" videos; Reddit "onboarding" and "paywall" complaints |
| ★ Paywall and pricing pages | The actual prices, tiers, trial length and copy, with the date checked, and their price history | Firecrawl the pricing page; App Store in-app purchase list (signals.py appstore / listing); Wayback snapshots for history |
| ★ Ad creatives | What the leaders run right now: formats, hooks, offers, how long ads have been live (a long run means it works) | Meta Ad Library (facebook.com/ads/library, search the brand); TikTok Creative Center top ads; Google Ads Transparency Center |
| ★ App store listing (ASO) | Title, subtitle, keywords implied, screenshot story, rating, rating count, update cadence, top review themes | mcp-appstore; signals.py appstore; Apple Search Ads keyword popularity |
| Feature matrix | Features as rows, rivals as columns, the gap row highlighted | Listings, help centres, changelogs |
| Adjacent and free substitutes | Platform features, spreadsheets, doing nothing, open source | "X alternative" searches; Reddit "what do you use for X" |
| Failed predecessors | Who tried this and died, and why | Failory; "shut down"; App Store apps not updated in 2+ years; Private Sources in `OWNER.md` |

## Customers and demand

| Angle | What "covered" means | How |
|---|---|---|
| Voice of customer | Quotes, a pain ranking with counts, a language map | `signals.py reviews --max-stars 3` on each top competitor; `signals.py reddit --sub`; HN comments; YouTube comments |
| Willingness to pay | Evidence of paying or workarounds, not complaints alone | Reviews that mention price; forum threads; competitor revenue |
| ★ Segments | Which subgroup feels the pain most (age, life stage, device, profession), with a size for each | Surveys; Census; subreddit sizes; wearable and device data |
| Trend and timing | Rule of 3 signals, stage label | `/trends` validate |
| ★ International | Top 3 non-US markets: demand, pricing power, local competitors, language | Google Trends by country (`--geo`); App Store charts by country (`--country`); RevenueCat regional benchmarks |

## Money

| Angle | What "covered" means | How |
|---|---|---|
| Market size | Bottom up with a top-down check | Census, surveys, comps' revenue |
| Unit economics | CAC by channel, conversion, retention, LTV per install, payback | RevenueCat and Adapty benchmarks; CPI benchmarks |
| Competitor revenue and funding | Estimates labelled by source; rounds; investors | Form D; press; GetLatka; Private Sources in `OWNER.md` |
| Business model options | Subscription vs ads vs hardware vs B2B vs licensing, each with a real example | Comps |

## Go to market

| Angle | What "covered" means | How |
|---|---|---|
| Channel map | Where the buyers are, what worked for comps, and the cost per channel | Founder interviews on how comparables got their first customers; competitor traffic sources |
| ★ Creators and influencers | The top 10 creators in the niche, their audience size, whether competitors sponsor them | YouTube Data API; TikTok search; Instagram hashtags |
| ★ SEO and content gap | The queries competitors rank for and the ones nobody answers well | Google Keyword Planner; SerpApi; "people also ask" |
| Partnerships and distribution | Platforms, marketplaces and integrations that carry built-in reach | Partner directories, integration marketplaces |
| Launch moments | PR hooks, news cycles, seasonality | Trends seasonality; news |

## Build and risk

| Angle | What "covered" means | How |
|---|---|---|
| Tech and data access | APIs, their terms (read the legal terms, not only the docs), limits, cost | Developer docs plus the API agreement |
| Regulation and privacy | What claims are allowed, state laws, platform rules | Regulators, law firm notes |
| Platform risk | Could Apple, Google or the incumbent ship this for free? What have they shipped in the last 12 months? | Release notes, keynotes |
| Team and cost to build | Rough build effort, the people needed, run costs | Similar open source; stack pricing |
| ★ Fit with the user's assets | How this plugs into what the user already runs (the products, data, audiences and skills listed in `OWNER.md`) | `OWNER.md`, memory, the user's project folders |
