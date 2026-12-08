#!/usr/bin/env bash
# Installs the research MCP servers for Claude Code (user scope, so every session has them),
# using the keyed version of each server whose key is in .env and the free mode otherwise.
# Safe to re-run: each server is removed and re-added.
#   bash tools/setup_mcps.sh
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ENV_FILE="$ROOT/.env"
key() { [ -f "$ENV_FILE" ] && grep -E "^$1=" "$ENV_FILE" | head -1 | cut -d= -f2- | sed 's/^"//; s/"$//' ; }
command -v claude >/dev/null || { echo "Claude Code CLI not found on PATH. Install it first."; exit 1; }

readd() {
  local name="$1"; shift
  claude mcp remove -s user "$name" >/dev/null 2>&1
  echo "$name: $(claude mcp add -s user "$@" 2>&1 | head -1)"
}

EXA="$(key EXA_API_KEY)"; FIRE="$(key FIRECRAWL_API_KEY)"; TAV="$(key TAVILY_API_KEY)"
SERP="$(key SERPAPI_API_KEY)"; APIFY="$(key APIFY_TOKEN)"
RID="$(key REDDIT_CLIENT_ID)"; RSEC="$(key REDDIT_CLIENT_SECRET)"; RUSER="$(key REDDIT_USERNAME)"; RPASS="$(key REDDIT_PASSWORD)"

if [ -n "$EXA" ]; then readd exa --transport http exa "https://mcp.exa.ai/mcp?exaApiKey=$EXA"
else readd exa --transport http exa "https://mcp.exa.ai/mcp"; fi

if [ -n "$FIRE" ]; then readd firecrawl --transport http firecrawl "https://mcp.firecrawl.dev/v2/mcp" --header "Authorization: Bearer $FIRE"
else readd firecrawl --transport http firecrawl "https://mcp.firecrawl.dev/v2/mcp"; fi

if [ -n "$RID" ] && [ -n "$RSEC" ]; then
  readd reddit-mcp-buddy reddit-mcp-buddy -e "REDDIT_CLIENT_ID=$RID" -e "REDDIT_CLIENT_SECRET=$RSEC" \
    -e "REDDIT_USERNAME=$RUSER" -e "REDDIT_PASSWORD=$RPASS" -- npx -y reddit-mcp-buddy
else readd reddit-mcp-buddy reddit-mcp-buddy -- npx -y reddit-mcp-buddy; fi

APPSTORE="$ROOT/mcp/mcp-appstore"
if [ ! -f "$APPSTORE/server.js" ] && command -v git >/dev/null && command -v npm >/dev/null; then
  git clone --depth 1 https://github.com/appreply-co/mcp-appstore "$APPSTORE" >/dev/null 2>&1 && (cd "$APPSTORE" && npm install --silent >/dev/null 2>&1)
fi
if [ -f "$APPSTORE/server.js" ]; then readd mcp-appstore mcp-appstore -- node "$APPSTORE/server.js"
else echo "mcp-appstore: skipped (needs git and Node.js)"; fi

if command -v uvx >/dev/null; then readd idea-reality idea-reality -- uvx idea-reality-mcp
else echo "idea-reality: skipped (install uv first: https://docs.astral.sh/uv/)"; fi

[ -n "$TAV" ] && readd tavily --transport http tavily "https://mcp.tavily.com/mcp/?tavilyApiKey=$TAV"
[ -n "$SERP" ] && readd serpapi --transport http serpapi "https://mcp.serpapi.com/$SERP/mcp"
[ -n "$APIFY" ] && readd apify --transport http apify "https://mcp.apify.com" --header "Authorization: Bearer $APIFY"

echo
echo "Restart Claude Code for new servers to load. Check them with: claude mcp list"
