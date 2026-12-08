#!/usr/bin/env python3
"""Research library manager. Standard library only.

  python tools/lib.py new "<title>" --category competitors --tags a,b --question "..."
  python tools/lib.py search <term> [<term> ...] [--n 10]
  python tools/lib.py index                      # rebuild INDEX.md
  python tools/lib.py register <path> --title "..." --category ai-agents [--tags a,b] [--date 2026-09-01]
  python tools/lib.py list [--category x]
  python tools/lib.py file <folder> --category x  # move an inbox/ folder into the library

Every report lives at library/<category>/<YYYY-MM-DD>_<slug>/report.md with YAML-ish
frontmatter. Research that lives elsewhere on disk is registered in library/external.json
so it is indexed and searchable without being moved.
"""
import argparse, datetime as dt, json, os, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "library"
EXTERNAL = LIB / "external.json"
TEMPLATE = ROOT / "templates" / "report.md"
CATEGORIES = [
    "business-ideas", "competitors", "tools-products", "github-repos", "ai-agents",
    "markets-sizing", "distribution-gtm", "pmf-validation", "web-design-integrations",
    "trends", "other",
]
# Any other folder you create under library/ is picked up too (see all_categories).
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
TEXT_EXT = {".md", ".txt", ".html", ".json", ".csv"}


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:60] or "untitled"


def parse_frontmatter(text):
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    meta = {}
    if not m:
        return meta
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            v = v.strip().strip('"')
            if v.startswith("[") and v.endswith("]"):
                v = [t.strip().strip('"') for t in v[1:-1].split(",") if t.strip()]
            meta[k.strip()] = v
    return meta


def load_external():
    if EXTERNAL.exists():
        return json.loads(EXTERNAL.read_text(encoding="utf-8"))
    return []


def entries():
    out = []
    for rep in LIB.glob("*/*/report.md"):
        meta = parse_frontmatter(rep.read_text(encoding="utf-8", errors="ignore"))
        meta.setdefault("title", rep.parent.name)
        meta.setdefault("category", rep.parent.parent.name)
        meta.setdefault("date", rep.parent.name[:10])
        meta["path"] = str(rep.relative_to(ROOT)).replace("\\", "/")
        meta["kind"] = "report"
        out.append(meta)
    for md in sorted((LIB / "trends").glob("*.md")):  # sweeps, watch runs and trend briefs
        first = next((l for l in md.read_text(encoding="utf-8", errors="ignore").splitlines() if l.startswith("# ")), md.stem)
        out.append({"title": first.lstrip("# ").strip(), "category": "trends", "date": md.name[:10],
                    "path": md.relative_to(ROOT).as_posix(), "kind": "report"})
    for e in load_external():
        e = dict(e)
        e["kind"] = "external"
        out.append(e)
    return sorted(out, key=lambda e: str(e.get("date", "")), reverse=True)


def all_categories():
    extra = sorted(p.name for p in LIB.iterdir() if p.is_dir() and p.name not in CATEGORIES and p.name != "opportunities") if LIB.exists() else []
    return CATEGORIES + extra


def cmd_new(a):
    if a.category not in all_categories():
        sys.exit(f"category must be one of: {', '.join(all_categories())} (or mkdir library/<new-category> first)")
    today = dt.date.today().isoformat()
    folder = LIB / a.category / f"{today}_{slugify(a.title)}"
    if folder.exists():
        sys.exit(f"exists: {folder}")
    (folder / "raw").mkdir(parents=True)
    tags = ", ".join(t.strip() for t in (a.tags or "").split(",") if t.strip())
    body = TEMPLATE.read_text(encoding="utf-8") if TEMPLATE.exists() else "---\n---\n"
    body = (body.replace("{{title}}", a.title).replace("{{date}}", today)
                .replace("{{category}}", a.category).replace("{{tags}}", tags)
                .replace("{{question}}", a.question or a.title))
    (folder / "report.md").write_text(body, encoding="utf-8")
    (folder / "sources.md").write_text(
        f"# Sources: {a.title}\n\n| # | Source | URL | Type | Date | Tier | Used for |\n|---|---|---|---|---|---|---|\n",
        encoding="utf-8")
    print(folder)


def cmd_index(a=None):
    LIB.mkdir(exist_ok=True)
    es = entries()
    lines = ["# Research Index", "",
             f"{len(es)} entries. Rebuilt {dt.datetime.now():%Y-%m-%d %H:%M} by `python tools/lib.py index`. "
             "Do not edit by hand.", ""]
    for cat in all_categories() + sorted({str(e.get("category")) for e in es} - set(all_categories())):
        rows = [e for e in es if e.get("category") == cat]
        if not rows:
            continue
        lines += [f"## {cat} ({len(rows)})", "", "| Date | Title | Verdict | Conf | Where |", "|---|---|---|---|---|"]
        for e in rows:
            path = e["path"].replace(" ", "%20")
            where = f"[report]({path})" if e["kind"] == "report" else f"[external]({path})"
            verdict = str(e.get("verdict", "")).replace("|", "/")[:140]
            lines.append(f"| {e.get('date','')} | {e.get('title','')} | {verdict} | {e.get('confidence','')} | {where} |")
        lines.append("")
    (ROOT / "INDEX.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"INDEX.md: {len(es)} entries")


def _read(p):
    p = Path(p)
    if not p.is_absolute():
        p = ROOT / p
    files = [p] if p.is_file() else [f for f in p.rglob("*") if f.suffix.lower() in TEXT_EXT
                                     and "node_modules" not in f.parts and f.stat().st_size < 2_000_000][:200]
    for f in files:
        try:
            yield f, f.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue


def cmd_search(a):
    terms = [t.lower() for t in a.terms]
    hits = []
    for e in entries():
        base = e["path"] if e["kind"] == "external" else str(Path(e["path"]).parent)
        score, snippets = 0, []
        head = " ".join(str(e.get(k, "")) for k in ("title", "tags", "verdict", "question")).lower()
        score += 5 * sum(head.count(t) for t in terms)
        for f, text in _read(base):
            low = text.lower()
            s = sum(low.count(t) for t in terms)
            if s and all(t in low for t in terms):
                s *= 2
            score += s
            if s and len(snippets) < a.quotes:
                i = low.find(terms[0]) if terms[0] in low else low.find(next(t for t in terms if t in low))
                snippets.append(f"{f.name}: ...{' '.join(text[max(0, i-120):i+180].split())}...")
        if score:
            hits.append((score, e, snippets))
    hits.sort(key=lambda h: -h[0])
    if not hits:
        print("no matches")
    for score, e, snips in hits[: a.n]:
        print(f"[{score}] {e.get('date','')} {e.get('title','')} ({e.get('category')}, {e['kind']})\n    {e['path']}")
        if e.get("verdict"):
            print(f"    verdict: {e['verdict']}")
        for s in snips:
            print(f"    > {s}")


def cmd_register(a):
    p = Path(a.path).expanduser().resolve()
    if not p.exists():
        sys.exit(f"not found: {p}")
    if a.category not in all_categories():
        sys.exit(f"category must be one of: {', '.join(all_categories())}")
    ext = [e for e in load_external() if Path(e["path"]) != p]
    date = a.date or dt.date.fromtimestamp(p.stat().st_mtime).isoformat()
    ext.append({"title": a.title, "path": p.as_posix(), "category": a.category, "date": date,
                "tags": [t.strip() for t in (a.tags or "").split(",") if t.strip()],
                "verdict": a.verdict or ""})
    EXTERNAL.write_text(json.dumps(ext, indent=2), encoding="utf-8")
    print(f"registered {p}")
    cmd_index()


def cmd_list(a):
    for e in entries():
        if a.category and e.get("category") != a.category:
            continue
        print(f"{e.get('date','')}  {e.get('category',''):24} {e.get('title','')}  [{e['kind']}]")


def cmd_file(a):
    src = Path(a.folder)
    if not src.is_absolute():
        src = ROOT / src
    if a.category not in all_categories():
        sys.exit(f"category must be one of: {', '.join(all_categories())}")
    name = src.name if re.match(r"\d{4}-\d{2}-\d{2}_", src.name) else f"{dt.date.today().isoformat()}_{slugify(src.name)}"
    dst = LIB / a.category / name
    shutil.move(str(src), str(dst))
    print(f"filed -> {dst}")
    cmd_index()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("new"); p.add_argument("title"); p.add_argument("--category", required=True)
    p.add_argument("--tags"); p.add_argument("--question"); p.set_defaults(fn=cmd_new)
    p = sub.add_parser("index"); p.set_defaults(fn=cmd_index)
    p = sub.add_parser("search"); p.add_argument("terms", nargs="+"); p.add_argument("--n", type=int, default=10)
    p.add_argument("--quotes", type=int, default=2); p.set_defaults(fn=cmd_search)
    p = sub.add_parser("register"); p.add_argument("path"); p.add_argument("--title", required=True)
    p.add_argument("--category", required=True); p.add_argument("--tags"); p.add_argument("--date")
    p.add_argument("--verdict"); p.set_defaults(fn=cmd_register)
    p = sub.add_parser("list"); p.add_argument("--category"); p.set_defaults(fn=cmd_list)
    p = sub.add_parser("file"); p.add_argument("folder"); p.add_argument("--category", required=True)
    p.set_defaults(fn=cmd_file)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
