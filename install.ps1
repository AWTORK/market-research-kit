# One-time setup on Windows. Run from the cloned folder:
#   powershell -ExecutionPolicy Bypass -File install.ps1          # skills, env var, config files, Python package
#   powershell -ExecutionPolicy Bypass -File install.ps1 -Mcp     # also install the research MCP servers
#   add -Force to replace skills of the same name already in ~/.claude/skills
param([switch]$Mcp, [switch]$Force)
$ErrorActionPreference = "Stop"
$root = $PSScriptRoot

# 1. Personal files from the examples (both are git-ignored)
foreach ($pair in @(@(".env.example", ".env"), @("OWNER.example.md", "OWNER.md"))) {
    $dst = Join-Path $root $pair[1]
    if (-not (Test-Path $dst)) { Copy-Item (Join-Path $root $pair[0]) $dst; Write-Output "created $($pair[1])" }
}

# 2. Link each skill into ~/.claude/skills so it works from any folder
$skillsHome = Join-Path $HOME ".claude\skills"
New-Item -ItemType Directory -Force $skillsHome | Out-Null
Get-ChildItem (Join-Path $root ".claude\skills") -Directory | ForEach-Object {
    $link = Join-Path $skillsHome $_.Name
    if (Test-Path $link) {
        $item = Get-Item $link -Force
        if ($item.Target -and ($item.Target -eq $_.FullName -or $item.Target -contains $_.FullName)) { Write-Output "skill $($_.Name): already linked"; return }
        if (-not $Force) { Write-Output "skill $($_.Name): $link already exists, left alone (use -Force to replace)"; return }
        if ($item.LinkType) { $item.Delete() } else { $bak = "$link.bak-$(Get-Date -Format yyyyMMddHHmmss)"; Rename-Item $link $bak; Write-Output "skill $($_.Name): old folder kept as $bak" }
    }
    New-Item -ItemType Junction -Path $link -Target $_.FullName | Out-Null
    Write-Output "skill $($_.Name): linked"
}

# 3. Tell the skills where the kit lives
[Environment]::SetEnvironmentVariable("MARKET_RESEARCH_HOME", $root, "User")
$env:MARKET_RESEARCH_HOME = $root
Write-Output "MARKET_RESEARCH_HOME = $root"

# 4. Python package for Google Trends (everything else is standard library)
$py = if (Get-Command python -ErrorAction SilentlyContinue) { "python" } elseif (Get-Command py -ErrorAction SilentlyContinue) { "py" } else { $null }
if ($py) { & $py -m pip install --quiet -r (Join-Path $root "requirements.txt"); Write-Output "python packages installed" }
else { Write-Output "Python not found: install Python 3.10+ and rerun" }

# 5. Build the empty index
if ($py) { & $py (Join-Path $root "tools\lib.py") index | Out-Null }

if ($Mcp) { & (Join-Path $root "tools\setup_mcps.ps1") }

Write-Output "`nDone. Next: fill in OWNER.md, add any keys to .env, then restart Claude Code and try: /research <topic>"
if (-not (Get-Command gh -ErrorAction SilentlyContinue)) { Write-Output "Optional: install the GitHub CLI (gh) and run 'gh auth login' for signals.py github/repo." }
