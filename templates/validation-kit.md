---
opportunity: "{{name}}"
date: {{date}}
status: draft
---

# Validation Kit: {{name}}

A 14-day test that proves or kills the idea before any real build. By default it uses email and
written outreach only; adjust to the channels in OWNER.md. Fill every section; the pass and fail lines are set before
the test starts and are not moved afterward.

## The Offer
- **Who:** the exact buyer role and company type (e.g. "office manager at a 2 to 10 lawyer personal injury firm").
- **Outcome:** one sentence, in the buyer's words, from the voice-of-customer research.
- **Package and price:** a fixed scope at a fixed price, anchored to what they pay today.
- **Free sample:** the thing we deliver free to earn a reply, e.g. one file done, one audit, one teardown.
  It must be producible by agents in under 30 minutes.

## Lead List
- **Source:** directories, public registries, marketplaces, scrapers. Name each one and its terms.
- **Size:** 150 to 300 named contacts, each with an email and a reason they fit.
- **Built with:** the command or tool used, saved to `raw/leads.csv`, which is git-ignored if it holds personal data.

## Outreach Sequence (3 Emails)

Set pass lines from per-industry reply benchmarks for cold email, not from cross-industry averages. Check the current sending rules (CAN-SPAM in the US, GDPR and PECR in the EU and UK) before the first send.

1. **Day 1:** a specific observation about their business, plus the free sample offer. No attachment. Under 90 words.
2. **Day 4:** the sample itself, or a mock-up made from their public data.
3. **Day 9:** a short breakup note with the price of the paid package.

Sending rules:
- Send from a separate domain that is warmed up.
- At most 20 to 25 cold sends a day per inbox (ramp from 5 to 10 in week 1); grow by adding inboxes.
- Keep bounces under 2% (pause at 5%) and spam complaints under 0.3% (aim under 0.1%).
- Include a plain opt-out line.

## Written Proof
- A one-page site with the offer, a sample before-and-after, the price, and a booking or checkout link (a fake door is fine).
- One written case study once the first sample is delivered.
- Optional: 5 written posts in the communities where buyers already gather, useful first and promotional second.

## Metrics And Lines

| Metric | Pass | Kill |
|---|---|---|
| Reply rate | 5% or more | under 2% |
| Sample accepted | 15+ | under 5 |
| Paid after sample | 3+ paying customers | 0 paying |
| Price held | At or above the anchor | Only sells at a discount |

## Schedule

| Day | Work | Who |
|---|---|---|
| 1 | Domain, mailbox, sending tool | Owner (sign-up and approval) |
| 1 to 2 | Lead list, offer page, sample pipeline | Agents |
| 3 to 12 | Sequence runs; samples delivered within 24 hours | Agents; owner approves each outgoing sample in the first week |
| 13 to 14 | Numbers, decision memo | Agents; **owner decides** |

## Owner Actions
- [ ] Approve the offer and the price
- [ ] Create the sending domain and mailbox, or approve a tool
- [ ] Paste any new keys into `.env`
- [ ] Approve the first 5 outgoing samples
- [ ] Decide build, pivot or kill on day 14
