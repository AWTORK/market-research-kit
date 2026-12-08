#!/usr/bin/env bash
# One-time setup on Mac or Linux. Run from the cloned folder:
#   bash install.sh            # skills, env var, config files, Python package
#   bash install.sh --mcp      # also install the research MCP servers
#   add --force to replace skills of the same name already in ~/.claude/skills
set -eu
ROOT="$(cd "$(dirname "$0")" && pwd)"
MCP=0; FORCE=0
for a in "$@"; do case "$a" in --mcp) MCP=1;; --force) FORCE=1;; esac; done

# 1. Personal files from the examples (both are git-ignored)
[ -f "$ROOT/.env" ] || { cp "$ROOT/.env.example" "$ROOT/.env"; echo "created .env"; }
[ -f "$ROOT/OWNER.md" ] || { cp "$ROOT/OWNER.example.md" "$ROOT/OWNER.md"; echo "created OWNER.md"; }

# 2. Link each skill into ~/.claude/skills so it works from any folder
mkdir -p "$HOME/.claude/skills"
for d in "$ROOT"/.claude/skills/*/; do
  name="$(basename "$d")"; link="$HOME/.claude/skills/$name"; target="${d%/}"
  if [ -L "$link" ] && [ "$(readlink "$link")" = "$target" ]; then echo "skill $name: already linked"; continue; fi
  if [ -e "$link" ] || [ -L "$link" ]; then
    if [ "$FORCE" = 1 ]; then
      if [ -L "$link" ]; then rm "$link"; else mv "$link" "$link.bak-$(date +%Y%m%d%H%M%S)"; echo "skill $name: old folder kept as a .bak copy"; fi
    else echo "skill $name: $link already exists, left alone (use --force)"; continue; fi
  fi
  ln -s "$target" "$link"; echo "skill $name: linked"
done

# 3. Tell the skills where the kit lives
RC="$HOME/.zshrc"; [ -n "${BASH_VERSION:-}" ] && [ ! -f "$HOME/.zshrc" ] && RC="$HOME/.bashrc"
grep -q "MARKET_RESEARCH_HOME" "$RC" 2>/dev/null || echo "export MARKET_RESEARCH_HOME=\"$ROOT\"" >> "$RC"
export MARKET_RESEARCH_HOME="$ROOT"
echo "MARKET_RESEARCH_HOME = $ROOT (added to $RC)"

# 4. Python package for Google Trends (everything else is standard library)
PY="$(command -v python3 || command -v python || true)"
if [ -n "$PY" ]; then "$PY" -m pip install --quiet -r "$ROOT/requirements.txt" && echo "python packages installed"
  "$PY" "$ROOT/tools/lib.py" index >/dev/null
else echo "Python not found: install Python 3.10+ and rerun"; fi

[ "$MCP" = 1 ] && bash "$ROOT/tools/setup_mcps.sh"

echo
echo "Done. Next: fill in OWNER.md, add any keys to .env, then restart Claude Code and try: /research <topic>"
command -v gh >/dev/null || echo "Optional: install the GitHub CLI (gh) and run 'gh auth login' for signals.py github/repo."
