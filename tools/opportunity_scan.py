#!/usr/bin/env python3
"""Opportunity scanner (optional): finds proven, revenue-earning businesses in a private company library whose core
delivery AI can now do much more cheaply, and whose customers were won through channels the owner
will use (email, outreach, SEO, marketplaces, written posts), not on-camera video or in-person sales.

  python tools/opportunity_scan.py                       # top 40, writes library/opportunities/<date>_scan.md
  python tools/opportunity_scan.py --min 15000 --n 60    # monthly revenue floor, rows
  python tools/opportunity_scan.py --json                # raw rows

Scores (0 to 10 each), then combined:
  ai      share of the dossier's deliverable words that are AI-doable (writing, transcription, design,
          bookkeeping, research, listings, data work...) minus physical-presence work
  channel first-customer evidence that fits the owner (cold email, SEO, Upwork/Fiverr, referrals,
          partnerships, directories) minus face-dependent channels (on-camera video, events, door-to-door)
  proof   revenue band and trust (verified corrections and broker figures score higher)
These are keyword heuristics over founder-written dossiers: a shortlist generator, not a verdict.
Every candidate still goes through /research.

Needs a company library: set BUSINESS_LIBRARY to a folder holding data/catalogue.json (a list of
companies with name, niche, model, monthlyRevenue, revenueDisplay, path) and <path>/DOSSIER.md per
company. Without one, the /opportunity skill discovers candidates from trends.py and web research.
"""
import argparse, datetime as dt, json, math, os, re, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
BL = Path(os.environ.get("BUSINESS_LIBRARY") or ROOT.parent / "BusinessLibrary")

AI_WORK = {
    "transcri": 3, "translat": 3, "copywrit": 3, "writing": 2, "content writ": 3, "editing": 2, "proofread": 3,
    "bookkeep": 3, "accounting": 2, "reconcil": 2, "payroll": 1, "tax prep": 2, "invoice": 1,
    "data entry": 3, "research": 2, "report": 1, "analytics": 1, "dashboard": 1,
    "seo": 2, "listing": 2, "product description": 3, "a+ content": 3, "keyword": 2,
    "graphic design": 2, "design": 1, "logo": 2, "illustrat": 1, "video edit": 2, "thumbnail": 2, "photo edit": 2,
    "resume": 3, "cover letter": 3, "proposal": 2, "grant": 2, "document": 1, "paperwork": 2, "forms": 1,
    "virtual assistant": 2, "customer support": 2, "email management": 2, "scheduling": 1, "lead gen": 2,
    "social media manag": 2, "newsletter": 2, "ghostwrit": 3, "summar": 2, "tutor": 1, "course": 1,
    "legal document": 3, "contract": 1, "compliance": 1, "audit": 1, "caption": 3, "subtitle": 3,
}
PHYSICAL = {
    "cleaning": 3, "plumb": 3, "hvac": 3, "roof": 3, "construction": 3, "landscap": 3, "moving": 3, "junk": 3,
    "restaurant": 3, "food truck": 3, "salon": 3, "gym": 2, "clinic": 2, "dental": 2, "warehouse": 2,
    "install": 2, "repair": 2, "event": 2, "wedding": 2, "photograph": 1, "on-site": 2, "in person": 2,
    "manufactur": 3, "inventory": 2, "retail store": 3, "truck": 2, "driver": 2, "nurse": 2, "caregiv": 3,
}
GOOD_CHANNEL = {
    "cold email": 3, "cold outreach": 3, "outreach": 2, "email": 1, "seo": 2, "google search": 2, "organic search": 2,
    "upwork": 3, "fiverr": 3, "freelancer": 2, "referral": 2, "word of mouth": 2, "partnership": 2, "partner": 1,
    "directory": 2, "marketplace": 1, "linkedin": 1, "blog": 2, "content marketing": 2, "newsletter": 2,
    "reddit": 1, "forum": 1, "google ads": 1, "ppc": 1, "cold call": 1, "affiliate": 1, "white label": 2,
}
FACE_CHANNEL = {
    "networking event": 2, "trade show": 2, "door to door": 3, "door-to-door": 3, "in person": 2, "tiktok": 1,
    "youtube channel": 1, "on camera": 2, "podcast guest": 1, "speaking": 1, "conference": 1, "vlog": 2,
}
SERVICE_MODELS = ("Services-And-Agency",)


def section(text, names):
    out = []
    for m in re.finditer(r"^#+\s*(.+)$", text, re.M):
        if any(n in m.group(1).lower() for n in names):
            start = m.end()
            nxt = re.search(r"^#+\s", text[start:], re.M)
            out.append(text[start:start + (nxt.start() if nxt else len(text))])
    return "\n".join(out)


def weigh(text, table):
    t = text.lower()
    hits = {k: t.count(k) for k in table if k in t}
    return sum(table[k] * min(3, c) for k, c in hits.items()), sorted(hits, key=lambda k: -table[k] * hits[k])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--min", type=float, default=15000)
    ap.add_argument("--max", type=float, default=2_000_000, help="skip giants whose playbook a solo founder can't copy")
    ap.add_argument("--n", type=int, default=40)
    ap.add_argument("--all-models", action="store_true", help="include non-service models")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    if not (BL / "data/catalogue.json").exists():
        sys.exit(f"No company library at {BL}. Set BUSINESS_LIBRARY (see the docstring), or skip this step.")
    cat = json.loads((BL / "data/catalogue.json").read_text(encoding="utf-8"))
    items = next(v for v in cat.values() if isinstance(v, list))
    rows = []
    for c in items:
        rev = c.get("monthlyRevenue") or 0
        if not (a.min <= rev <= a.max):
            continue
        if not a.all_models and c.get("model") not in SERVICE_MODELS:
            continue
        doss = BL / c["path"] / "DOSSIER.md"
        if not doss.exists():
            continue
        text = doss.read_text(encoding="utf-8", errors="ignore")
        what = section(text, ["origin", "building", "what they", "product", "service"]) or text[:6000]
        cust = section(text, ["actually got customers", "customers", "launch", "marketing", "growth"])
        ai_pts, ai_terms = weigh(what + " " + c.get("name", ""), AI_WORK)
        phys_pts, phys_terms = weigh(what + " " + c.get("niche", ""), PHYSICAL)
        good_pts, good_terms = weigh(cust, GOOD_CHANNEL)
        face_pts, face_terms = weigh(cust, FACE_CHANNEL)
        ai = max(0.0, min(10.0, ai_pts / 3 - phys_pts / 2))
        channel = max(0.0, min(10.0, (good_pts - 1.5 * face_pts) / 2))
        trust = 1.0 if c.get("revenueCorrection") and c["revenueCorrection"].get("provenance") in ("company-reported", "broker-verified") else 0.6 if not c.get("exportUnverified") else 0.4
        proof = min(10.0, math.log10(max(rev, 1)) * 2 - 6) * trust + 2 * trust
        score = round(0.45 * ai + 0.35 * channel + 0.20 * proof, 2)
        if ai < 2:
            continue
        rows.append({"score": score, "ai": round(ai, 1), "channel": round(channel, 1), "proof": round(proof, 1),
                     "name": c.get("name"), "revenue": c.get("revenueDisplay"), "monthly": rev, "niche": c.get("niche"),
                     "revenueSource": c.get("revenueSource"), "aiTerms": ai_terms[:5], "channelTerms": good_terms[:5],
                     "faceTerms": face_terms[:3], "physical": phys_terms[:3], "path": c["path"]})
    rows.sort(key=lambda r: -r["score"])
    rows = rows[: a.n]
    if a.json:
        print(json.dumps(rows, indent=2))
        return
    today = dt.date.today().isoformat()
    out = ROOT / "library" / "opportunities"
    out.mkdir(parents=True, exist_ok=True)
    lines = [f"# Opportunity Scan {today}", "",
             "Proven service businesses in the company library (revenue floor ${:,.0f}/mo) ranked by how much of the work AI can now do, "
             "and whether their first customers came through channels the owner will use (email, outreach, SEO, marketplaces, written posts). "
             "Keyword heuristics over founder-written dossiers; shortlist only. Revenue is founder-stated unless the source says otherwise.".format(a.min), "",
             "| # | Score | AI | Channel | Business | Revenue | Niche | AI-doable work | How customers came | Dossier |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        lines.append(f"| {i} | {r['score']} | {r['ai']} | {r['channel']} | {r['name'][:60]} | {r['revenue']} | {r['niche']} | "
                     f"{', '.join(r['aiTerms'])} | {', '.join(r['channelTerms']) or '?'}{' (face: ' + ', '.join(r['faceTerms']) + ')' if r['faceTerms'] else ''} | "
                     f"{r['path']} |")
    (out / f"{today}_scan.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    for r in rows[:25]:
        print(f"{r['score']:5}  ai {r['ai']:4} ch {r['channel']:4}  {r['revenue']:>11}  {r['name'][:55]:55} [{r['niche']}] ai:{','.join(r['aiTerms'][:3])} ch:{','.join(r['channelTerms'][:3])}")
    print(f"\nsaved library/opportunities/{today}_scan.md ({len(rows)} rows)")


if __name__ == "__main__":
    main()
