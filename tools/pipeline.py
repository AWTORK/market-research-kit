#!/usr/bin/env python3
"""Opportunity pipeline: every business idea moves through fixed stages, with the owner pulled in
only at the decision points. State lives in library/opportunities/pipeline.json; PIPELINE.md is
regenerated on every change.

  python tools/pipeline.py add "AI legal transcription" --source scan --note "Ditto $100k/mo comp"
  python tools/pipeline.py move ai-legal-transcription researched --evidence library/business-ideas/...
  python tools/pipeline.py next ai-legal-transcription "Send 50 audit emails" --owner   # owner action
  python tools/pipeline.py kill ai-legal-transcription "No replies from 150 firms"
  python tools/pipeline.py list

Stages (in order):
  discovered   found by a scan, sweep or the owner
  screened     scored on the unbiased scorecard; passes to research only if in the top few
  researched   full /research report with angle map, skeptic and verifier
  validating   the validation kit is live (outreach, fake door, paid pilot)
  decision     OWNER: build, pivot or kill, on the validation numbers
  building     handed to your build kit as a project brief
  launched     live with paying customers
  killed       stopped, with the reason kept for the record
"""
import argparse, datetime as dt, json, re, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "library" / "opportunities"
STATE = DIR / "pipeline.json"
STAGES = ["discovered", "screened", "researched", "validating", "decision", "building", "launched", "killed"]


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:50]


def load():
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except Exception:
        return {}


def save(p):
    DIR.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(p, indent=2), encoding="utf-8")
    now = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = ["# Opportunity Pipeline", "", f"Regenerated {now} by `python tools/pipeline.py`. Do not edit by hand.", ""]
    owner = [o for o in p.values() if o.get("next", {}).get("owner") and o["stage"] not in ("killed", "launched")]
    if owner:
        lines += ["## Waiting On You", ""]
        for o in owner:
            lines.append(f"- **{o['name']}** ({o['stage']}): {o['next']['text']}")
        lines.append("")
    for st in STAGES:
        rows = [o for o in p.values() if o["stage"] == st]
        if not rows:
            continue
        lines += [f"## {st.title()} ({len(rows)})", "", "| Opportunity | Since | Next | Evidence | Notes |", "|---|---|---|---|---|"]
        for o in sorted(rows, key=lambda o: o["history"][-1]["date"], reverse=True):
            nxt = o.get("next", {})
            nt = (("OWNER: " if nxt.get("owner") else "") + nxt.get("text", "")).replace("|", "/")
            ev = "; ".join(o.get("evidence", [])[-2:]).replace("|", "/")
            lines.append(f"| {o['name']} | {o['history'][-1]['date']} | {nt} | {ev} | {' / '.join(o.get('notes', [])[-2:]).replace('|', '/')} |")
        lines.append("")
    (DIR / "PIPELINE.md").write_text("\n".join(lines), encoding="utf-8")


def get(p, key):
    k = slug(key)
    if k not in p:
        sys.exit(f"no opportunity '{k}'. Known: {', '.join(p) or 'none'}")
    return p[k]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a1 = sub.add_parser("add"); a1.add_argument("name"); a1.add_argument("--source", default="owner"); a1.add_argument("--note")
    a2 = sub.add_parser("move"); a2.add_argument("key"); a2.add_argument("stage", choices=STAGES); a2.add_argument("--evidence"); a2.add_argument("--note")
    a3 = sub.add_parser("next"); a3.add_argument("key"); a3.add_argument("text"); a3.add_argument("--owner", action="store_true")
    a4 = sub.add_parser("kill"); a4.add_argument("key"); a4.add_argument("reason")
    a5 = sub.add_parser("note"); a5.add_argument("key"); a5.add_argument("text")
    sub.add_parser("list")
    a = ap.parse_args()
    p = load()
    today = dt.date.today().isoformat()
    if a.cmd == "add":
        k = slug(a.name)
        if k in p:
            sys.exit(f"exists: {k}")
        p[k] = {"name": a.name, "stage": "discovered", "source": a.source, "evidence": [], "notes": [a.note] if a.note else [],
                "history": [{"date": today, "stage": "discovered"}]}
    elif a.cmd == "move":
        o = get(p, a.key)
        o["stage"] = a.stage
        o["history"].append({"date": today, "stage": a.stage})
        if a.evidence:
            o["evidence"].append(a.evidence)
        if a.note:
            o["notes"].append(a.note)
        if a.stage == "decision":
            o["next"] = {"text": "Decide: build, pivot or kill, on the validation numbers", "owner": True}
    elif a.cmd == "next":
        get(p, a.key)["next"] = {"text": a.text, "owner": a.owner}
    elif a.cmd == "kill":
        o = get(p, a.key)
        o["stage"] = "killed"; o["history"].append({"date": today, "stage": "killed"}); o["notes"].append(f"Killed: {a.reason}"); o.pop("next", None)
    elif a.cmd == "note":
        get(p, a.key)["notes"].append(a.text)
    if a.cmd != "list":
        save(p)
    for o in p.values():
        nxt = o.get("next", {})
        print(f"{o['stage']:11} {o['name']:45} {('OWNER: ' if nxt.get('owner') else '') + nxt.get('text', '')}")


if __name__ == "__main__":
    main()
