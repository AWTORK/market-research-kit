# Installs the research MCP servers for Claude Code (user scope, so every session has them),
# using the keyed version of each server whose key is in .env and the free mode otherwise.
# Safe to re-run: each server is removed and re-added.
#   powershell -ExecutionPolicy Bypass -File tools\setup_mcps.ps1
$ErrorActionPreference = "Continue"
$root = Split-Path $PSScriptRoot -Parent
$envFile = Join-Path $root ".env"
$keys = @{}
if (Test-Path $envFile) {
    Get-Content $envFile | Where-Object { $_ -match '^\s*([A-Z_]+)=(.+)$' } | ForEach-Object {
        $null = $_ -match '^\s*([A-Z_]+)=(.+)$'; $keys[$Matches[1]] = $Matches[2].Trim().Trim('"')
    }
}
if (-not (Get-Command claude -ErrorAction SilentlyContinue)) { Write-Output "Claude Code CLI not found on PATH. Install it first."; exit 1 }

function Readd($name, [string[]]$addArgs) {
    claude mcp remove -s user $name 2>$null | Out-Null
    $out = claude mcp add -s user @addArgs 2>&1 | Select-Object -First 1
    Write-Output "${name}: $out"
}

# Exa: neural search and "companies like X"
if ($keys.EXA_API_KEY) { Readd "exa" @("--transport", "http", "exa", "https://mcp.exa.ai/mcp?exaApiKey=$($keys.EXA_API_KEY)") }
else { Readd "exa" @("--transport", "http", "exa", "https://mcp.exa.ai/mcp") }

# Firecrawl: read pricing and feature pages as clean markdown
if ($keys.FIRECRAWL_API_KEY) { Readd "firecrawl" @("--transport", "http", "firecrawl", "https://mcp.firecrawl.dev/v2/mcp", "--header", "Authorization: Bearer $($keys.FIRECRAWL_API_KEY)") }
else { Readd "firecrawl" @("--transport", "http", "firecrawl", "https://mcp.firecrawl.dev/v2/mcp") }

# Reddit: threads, subreddits, trending
if ($keys.REDDIT_CLIENT_ID -and $keys.REDDIT_CLIENT_SECRET) {
    Readd "reddit-mcp-buddy" @("reddit-mcp-buddy",
        "-e", "REDDIT_CLIENT_ID=$($keys.REDDIT_CLIENT_ID)", "-e", "REDDIT_CLIENT_SECRET=$($keys.REDDIT_CLIENT_SECRET)",
        "-e", "REDDIT_USERNAME=$($keys.REDDIT_USERNAME)", "-e", "REDDIT_PASSWORD=$($keys.REDDIT_PASSWORD)",
        "--", "cmd", "/c", "npx", "-y", "reddit-mcp-buddy")
} else { Readd "reddit-mcp-buddy" @("reddit-mcp-buddy", "--", "cmd", "/c", "npx", "-y", "reddit-mcp-buddy") }

# App Store and Google Play search, details and reviews (cloned locally into mcp/)
$appstore = Join-Path $root "mcp\mcp-appstore"
if (-not (Test-Path (Join-Path $appstore "server.js"))) {
    if (Get-Command git -ErrorAction SilentlyContinue) {
        git clone --depth 1 https://github.com/appreply-co/mcp-appstore $appstore 2>&1 | Out-Null
        Push-Location $appstore; npm install --silent 2>&1 | Out-Null; Pop-Location
    }
}
if (Test-Path (Join-Path $appstore "server.js")) { Readd "mcp-appstore" @("mcp-appstore", "--", "node", (Join-Path $appstore "server.js")) }
else { Write-Output "mcp-appstore: skipped (needs git and Node.js)" }

# idea-reality: "does this already exist?" across GitHub, HN, npm, PyPI and Product Hunt
if (Get-Command uvx -ErrorAction SilentlyContinue) { Readd "idea-reality" @("idea-reality", "--", "uvx", "idea-reality-mcp") }
else { Write-Output "idea-reality: skipped (install uv first: https://docs.astral.sh/uv/)" }

# Keyed only
if ($keys.TAVILY_API_KEY) { Readd "tavily" @("--transport", "http", "tavily", "https://mcp.tavily.com/mcp/?tavilyApiKey=$($keys.TAVILY_API_KEY)") }
if ($keys.SERPAPI_API_KEY) { Readd "serpapi" @("--transport", "http", "serpapi", "https://mcp.serpapi.com/$($keys.SERPAPI_API_KEY)/mcp") }
if ($keys.APIFY_TOKEN) { Readd "apify" @("--transport", "http", "apify", "https://mcp.apify.com", "--header", "Authorization: Bearer $($keys.APIFY_TOKEN)") }

Write-Output "`nRestart Claude Code for new servers to load. Check them with: claude mcp list"
