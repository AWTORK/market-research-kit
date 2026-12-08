#!/usr/bin/env python3
"""Mechanical done gate for a research report. Checks what a script can check; the judgement
checks (definitive, saturated, challenged) are recorded by the researcher in the Method section.

  python tools/done_check.py library/<category>/<folder>
  python tools/done_check.py library/<category>/<folder> --urls   # also check each URL resolves (slower)

Exit code 0 = PASS, 1 = FAIL. Warnings do not fail the gate.
"""
import argparse, datetime as dt, re, sys, urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
REQUIRED = ["Bottom Line", "The Question", "Key Findings", "Landscape", "Counter Evidence",
            "Open Questions", "Method", "Build Handoff"]
MIN_SOURCES = {"quick": 5, "standard": 20, "deep": 40, "max": 60}
# per key finding: distinct sources cited, distinct domains among them
MIN_PER_FINDING = {"quick": 1, "standard": 2, "deep": 3, "max": 3}
MIN_RAW_NOTES = {"quick": 0, "standard": 2, "deep": 4, "max": 6}


def source_table(stext):
    """Map source number -> (domain, tier) from table rows (| S1 | ... |) or list rows (S1. ... | tier A)."""
    out = {}
    for line in stext.splitlines():
        m = re.match(r"^\|?\s*S?(\d+)[\s.|]", line.strip())
        if not m or not re.search(r"[|]", line):
            continue
        url = re.search(r"https?://(?:www\.)?([^/\s|)\]]+)", line)
        tier = re.search(r"\|\s*(?:tier\s*)?([ABCD])\s*(?:\||$)", line, re.I)
        out[int(m.group(1))] = ((url.group(1).lower() if url else None), (tier.group(1).upper() if tier else None))
    return out


def sections(text):
    parts = re.split(r"^## +(.+?)\s*$", text, flags=re.M)
    out = {}
    for i in range(1, len(parts), 2):
        body = re.sub(r"<!--.*?-->", "", parts[i + 1], flags=re.S).strip()
        out[parts[i].strip()] = body
    return out


def frontmatter(text):
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    meta = {}
    for line in (m.group(1).splitlines() if m else []):
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"')
    return meta


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--urls", action="store_true")
    a = ap.parse_args()
    folder = Path(a.folder)
    if not folder.is_absolute():
        folder = ROOT / folder
    rep, src = folder / "report.md", folder / "sources.md"
    if not rep.exists():
        sys.exit(f"no report.md in {folder}")
    text = rep.read_text(encoding="utf-8")
    stext = src.read_text(encoding="utf-8") if src.exists() else ""
    meta, secs = frontmatter(text), sections(text)
    fails, warns = [], []

    for k in ("verdict", "confidence", "status", "depth"):
        if not meta.get(k):
            fails.append(f"frontmatter '{k}' empty")
    for s in REQUIRED:
        body = secs.get(s, "")
        if len(re.sub(r"[\s|\-:*#]", "", body)) < 40:
            fails.append(f"section '{s}' missing or near empty")

    bl = secs.get("Bottom Line", "")
    hedges = re.findall(r"\b(it depends|may or may not|hard to say|unclear whether|further research is needed)\b", bl, re.I)
    if hedges:
        warns.append(f"Bottom Line hedges: {', '.join(set(hedges))}")
    if len(bl.split()) > 140:
        warns.append(f"Bottom Line is {len(bl.split())} words; aim for under 120")

    src_rows = [l for l in stext.splitlines() if re.match(r"^\|\s*S?\d+\s*\|", l)]
    src_rows += [l for l in stext.splitlines() if re.match(r"^S\d+\.", l)]
    n_src = len(src_rows)
    need = MIN_SOURCES.get(meta.get("depth", "standard"), 20)
    (fails if n_src < need else []).append(f"{n_src} sources logged, depth '{meta.get('depth')}' needs {need}")
    tiers = re.findall(r"\|\s*([ABCD])\s*\|", stext)
    if src_rows and not tiers:
        warns.append("no tiers recorded in sources.md")
    elif tiers and sum(t in "AB" for t in tiers) < max(1, len(tiers) // 5):
        warns.append(f"only {sum(t in 'AB' for t in tiers)} of {len(tiers)} sources are tier A/B")

    cited = set(re.findall(r"\[S(\d+)\]", text))
    cited |= {n for grp in re.findall(r"\[(S\d+(?:\s*,\s*S\d+)+)\]", text) for n in re.findall(r"\d+", grp)}
    table = source_table(stext)
    dangling = sorted(int(c) for c in cited if table and int(c) not in table)
    if dangling:
        fails.append(f"{len(dangling)} citations point to no row in sources.md: " + ", ".join(f"S{d}" for d in dangling[:10]))
    if table and len(cited) < len(table) / 2:
        warns.append(f"only {len(cited)} of {len(table)} logged sources are cited; padding or unused research")
    if len(cited) < min(5, n_src):
        fails.append(f"only {len(cited)} distinct [S#] citations in report")
    kf = secs.get("Key Findings", "")
    # one finding = a top level numbered (or top level bullet) item plus its continuation lines
    starter = r"^\d+\.\s+\S" if re.search(r"^\d+\.\s", kf, re.M) else r"^-\s+\S"
    items = []
    for line in kf.splitlines():
        if re.match(starter, line):
            items.append(line)
        elif items and line.strip():
            items[-1] += " " + line.strip()
    uncited = [l for l in items if not re.search(r"\[[^\]]*S\d+[^\]]*\]", l)]
    if uncited:
        fails.append(f"{len(uncited)} Key Findings without a citation")
    depth = meta.get("depth", "standard")
    need_pf = MIN_PER_FINDING.get(depth, 2)
    thin, samesite, lowtier = [], [], []
    for i, l in enumerate(items, 1):
        nums = {int(n) for n in re.findall(r"S(\d+)", " ".join(re.findall(r"\[[^\]]*S\d+[^\]]*\]", l)))}
        if not nums:
            continue
        if len(nums) < need_pf:
            thin.append(i)
        doms = {table.get(n, (None, None))[0] for n in nums} - {None}
        if table and len(nums) >= 2 and len(doms) < min(2, len(nums)):
            samesite.append(i)
        if table and not any(table.get(n, (None, None))[1] in ("A", "B") for n in nums):
            lowtier.append(i)
    if thin:
        msg = f"Key Findings {thin} cite fewer than {need_pf} distinct sources (depth '{depth}')"
        (fails if depth in ("deep", "max") else warns).append(msg)
    if samesite:
        warns.append(f"Key Findings {samesite} rest on a single website; sources are not independent")
    if lowtier:
        (fails if depth in ("deep", "max") else warns).append(f"Key Findings {lowtier} have no tier A or B source")
    unconf = [l for l in items if not re.search(r"\b(High|Med|Medium|Low)\b", l, re.I)]
    if unconf:
        warns.append(f"{len(unconf)} Key Findings without a confidence label")

    land = secs.get("Landscape", "")
    rows = [l for l in land.splitlines() if l.startswith("|") and not re.match(r"^\|[\s\-|:]+\|$", l)][1:]
    no_url = [r for r in rows if not re.search(r"https?://|\[S\d+\]", r)]
    if rows and no_url:
        warns.append(f"{len(no_url)} Landscape rows without a URL or source")

    years = [int(y) for y in re.findall(r"\b(20[12]\d)\b", stext)]
    this = dt.date.today().year
    if years and sum(y < this - 1 for y in years) > len(years) / 3:
        warns.append("over a third of dated sources are more than a year old")

    if "measured" not in text.lower() and "assumed" not in text.lower() and secs.get("Numbers"):
        warns.append("Numbers section does not label inputs measured/reported/assumed")
    method = secs.get("Method", "").lower()
    for word, label in (("saturat", "saturation check"), ("counter", "counter evidence search")):
        if word not in method:
            warns.append(f"Method does not record the {label}")
    if meta.get("depth") in ("standard", "deep", "max") and "angle" not in method:
        warns.append("Method has no angle map (references/angles.md)")
    raw = folder / "raw"
    notes = [f for f in raw.glob("*") if f.is_file()] if raw.exists() else []
    if len(notes) < MIN_RAW_NOTES.get(depth, 2):
        warns.append(f"raw/ holds {len(notes)} files; depth '{depth}' expects at least {MIN_RAW_NOTES.get(depth, 2)} agent notes")
    if depth in ("deep", "max") and not (raw / "coverage.md").exists():
        warns.append("no raw/coverage.md ledger (sub question x status x sources x confidence, per round)")
    if "- [ ]" in secs.get("Done Gate", ""):
        warns.append(f"{secs['Done Gate'].count('- [ ]')} Done Gate boxes unticked")

    if a.urls:
        urls = sorted(set(re.findall(r"https?://[^\s|)\]>]+", stext + land)))
        dead = []
        for u in urls:
            try:
                req = urllib.request.Request(u, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
                urllib.request.urlopen(req, timeout=12)
            except urllib.error.HTTPError as e:
                if e.code in (404, 410):
                    dead.append(f"{e.code} {u}")
            except Exception:
                pass
        if dead:
            warns.append(f"{len(dead)} dead URLs: " + "; ".join(dead[:8]))

    print(f"Done check: {folder.name}  ({n_src} sources, {len(cited)} cited, depth {meta.get('depth')})")
    for f in fails:
        print(f"  FAIL  {f}")
    for w in warns:
        print(f"  warn  {w}")
    print("PASS" if not fails else "FAIL")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
