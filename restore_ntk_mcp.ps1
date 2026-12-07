<#
.SYNOPSIS
    Restores the full NTK MCP Antigravity Brain, Preferences, Memory, Custom Skills,
    and MCP Config Template onto a new Windows PC.
.PARAMETER OverwriteMcpConfig
    If set, overwrites an existing ~/.gemini/config/mcp_config.json with the freshly generated template.
.PARAMETER SetupVenvs
    If set, also creates Python virtual environments and installs dependencies for
    stickman-explainer and bigwiz-cartoon-stories skills.
.EXAMPLE
    .\restore_ntk_mcp.ps1
    .\restore_ntk_mcp.ps1 -SetupVenvs
#>
[CmdletBinding()]
param(
    [switch]$OverwriteMcpConfig,
    [switch]$SetupVenvs
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$PortableRoot = Join-Path $RepoRoot "_antigravity_portable"
$GeminiConfig = Join-Path $env:USERPROFILE ".gemini\config"
$AgentsSkills = Join-Path $env:USERPROFILE ".agents\skills"

if (-not (Test-Path $PortableRoot)) {
    throw "Missing _antigravity_portable directory in $RepoRoot. Make sure you cloned the full NTK-MCP-Engine repo."
}

Write-Host "=== Restoring NTK MCP Engine onto $env:COMPUTERNAME ===" -ForegroundColor Cyan
Write-Host "Workspace     : $RepoRoot"
Write-Host "Gemini Config : $GeminiConfig"
Write-Host "Agents Skills : $AgentsSkills"

# Ensure target directories exist
foreach ($d in @(
    $GeminiConfig,
    (Join-Path $GeminiConfig "templates"),
    (Join-Path $GeminiConfig "knowledge"),
    (Join-Path $GeminiConfig "skills"),
    $AgentsSkills
)) {
    New-Item -ItemType Directory -Path $d -Force | Out-Null
}

# 1. Backup any pre-existing global AGENTS.md or mcp_config.json before modifying
$BackupStamp = Get-Date -Format "yyyyMMdd_HHmmss"
$PreBackupDir = Join-Path $GeminiConfig "ARCHIVE\pre_restore_$BackupStamp"
$backedUp = $false
foreach ($f in @("AGENTS.md", "USER-PREFERENCES.md", "mcp_config.json")) {
    $existing = Join-Path $GeminiConfig $f
    if (Test-Path $existing) {
        if (-not $backedUp) {
            New-Item -ItemType Directory -Path $PreBackupDir -Force | Out-Null
            $backedUp = $true
        }
        Copy-Item -Path $existing -Destination (Join-Path $PreBackupDir $f) -Force
    }
}
if ($backedUp) {
    Write-Host "  [INFO] Existing configs backed up to $PreBackupDir" -ForegroundColor DarkGray
}

# 2. Restore Global Preferences, Standards & Templates
$GlobalSrc = Join-Path $PortableRoot "global_config"
if (Test-Path $GlobalSrc) {
    Copy-Item -Path (Join-Path $GlobalSrc "*") -Destination $GeminiConfig -Recurse -Force
    Write-Host "  [OK] Restored global AGENTS.md, preferences, standards & templates" -ForegroundColor Green
}

# 3. Restore Standing Memory (NTK_V5_Transfer_Kit)
$KnowledgeSrc = Join-Path $PortableRoot "knowledge"
if (Test-Path $KnowledgeSrc) {
    Copy-Item -Path (Join-Path $KnowledgeSrc "*") -Destination (Join-Path $GeminiConfig "knowledge") -Recurse -Force
    Write-Host "  [OK] Restored NTK_V5_Transfer_Kit standing memory" -ForegroundColor Green
}

# 4. Restore Custom Skills (~/.gemini/config/skills & ~/.agents/skills)
$SkillsGeminiSrc = Join-Path $PortableRoot "skills_gemini"
if (Test-Path $SkillsGeminiSrc) {
    Get-ChildItem -Path $SkillsGeminiSrc -Directory | ForEach-Object {
        $dest = Join-Path $GeminiConfig "skills\$($_.Name)"
        New-Item -ItemType Directory -Path $dest -Force | Out-Null
        Copy-Item -Path (Join-Path $_.FullName "*") -Destination $dest -Recurse -Force
        Write-Host "  [OK] Restored skill ~/.gemini/config/skills/$($_.Name)" -ForegroundColor Green
    }
}

$SkillsAgentsSrc = Join-Path $PortableRoot "skills_agents"
if (Test-Path $SkillsAgentsSrc) {
    Get-ChildItem -Path $SkillsAgentsSrc -Directory | ForEach-Object {
        $dest = Join-Path $AgentsSkills $_.Name
        New-Item -ItemType Directory -Path $dest -Force | Out-Null
        Copy-Item -Path (Join-Path $_.FullName "*") -Destination $dest -Recurse -Force
        Write-Host "  [OK] Restored skill ~/.agents/skills/$($_.Name)" -ForegroundColor Green
    }
}

# 4b. Restore Studio Folders (NTK_AI_Studios & NTK_Kaggle_Studio) to Workspace Root if not already present
$StudiosSrc = Join-Path $PortableRoot "studios"
if (Test-Path $StudiosSrc) {
    foreach ($studio in @("NTK_AI_Studios", "NTK_Kaggle_Studio")) {
        $src = Join-Path $StudiosSrc $studio
        $dest = Join-Path $RepoRoot $studio
        if ((Test-Path $src) -and -not (Test-Path $dest)) {
            New-Item -ItemType Directory -Path $dest -Force | Out-Null
            Copy-Item -Path (Join-Path $src "*") -Destination $dest -Recurse -Force
            Write-Host "  [OK] Restored studio folder $studio to workspace root" -ForegroundColor Green
        } elseif (Test-Path $dest) {
            Write-Host "  [INFO] $studio already exists in workspace root (kept intact)" -ForegroundColor DarkGray
        }
    }
}

# 5. Detect local Python and npx for mcp_config.json generation
$pythonCmd = Get-Command python -ErrorAction SilentlyContinue
$pythonPath = if ($pythonCmd) { $pythonCmd.Source } else { "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe" }
$npxCmd = Get-Command npx.cmd -ErrorAction SilentlyContinue
if (-not $npxCmd) { $npxCmd = Get-Command npx -ErrorAction SilentlyContinue }
$npxPath = if ($npxCmd) { $npxCmd.Source } else { "C:\Program Files\nodejs\npx.cmd" }

$McpTemplate = Join-Path $PortableRoot "mcp_templates\mcp_config.template.json"
$McpTarget = Join-Path $GeminiConfig "mcp_config.json"

if (Test-Path $McpTemplate) {
    $tplText = Get-Content -Path $McpTemplate -Raw
    $escapedRepo = $RepoRoot.Replace('\', '\\')
    $escapedGemini = $GeminiConfig.Replace('\', '\\')
    $escapedHome = $env:USERPROFILE.Replace('\', '\\')
    $escapedPy = $pythonPath.Replace('\', '\\')
    $escapedNpx = $npxPath.Replace('\', '\\')

    $rendered = $tplText.
        Replace("{{NTK_MCP_DIR}}", $escapedRepo).
        Replace("{{GEMINI_CONFIG_DIR}}", $escapedGemini).
        Replace("{{USER_HOME}}", $escapedHome).
        Replace("{{PYTHON_EXE}}", $escapedPy).
        Replace("{{NPX_CMD}}", $escapedNpx)

    if (-not (Test-Path $McpTarget) -or $OverwriteMcpConfig) {
        [System.IO.File]::WriteAllText($McpTarget, $rendered, [System.Text.UTF8Encoding]::new($false))
        Write-Host "  [OK] Generated $McpTarget (with this PC's paths)" -ForegroundColor Green
    } else {
        $altTarget = Join-Path $GeminiConfig "mcp_config.ntk_mcp_generated.json"
        [System.IO.File]::WriteAllText($altTarget, $rendered, [System.Text.UTF8Encoding]::new($false))
        Write-Host "  [INFO] Existing mcp_config.json preserved. Generated copy saved at $altTarget" -ForegroundColor Yellow
        Write-Host "         Re-run with -OverwriteMcpConfig or import your encrypted vault to replace it." -ForegroundColor Yellow
    }
}

# 6. Create colab_mcp_oauth.json template if missing
$ColabTemplate = Join-Path $PortableRoot "mcp_templates\colab_mcp_oauth.template.json"
$ColabTarget = Join-Path $GeminiConfig "colab_mcp_oauth.json"
if ((Test-Path $ColabTemplate) -and -not (Test-Path $ColabTarget)) {
    Copy-Item -Path $ColabTemplate -Destination $ColabTarget -Force
    Write-Host "  [OK] Created template $ColabTarget (fill client_id/secret or import vault)" -ForegroundColor Green
}

# 7. Optional: Rebuild Python .venvs for video skills
if ($SetupVenvs) {
    Write-Host "`n=== Setting up Python virtual environments for skills ===" -ForegroundColor Cyan
    if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
        Write-Warning "Python not found on PATH. Install Python 3.11+ first, then re-run with -SetupVenvs."
    } else {
        # Ensure httpx is available for colab_mcp_bridge.py
        Write-Host "  Installing httpx for colab_mcp_bridge.py..."
        & python -m pip install --quiet httpx

        foreach ($skill in @("stickman-explainer", "bigwiz-cartoon-stories")) {
            $skillDir = Join-Path $GeminiConfig "skills\$skill"
            $reqFile = Join-Path $skillDir "requirements.txt"
            $venvDir = Join-Path $skillDir ".venv"
            if (Test-Path $reqFile) {
                Write-Host "  Creating .venv for $skill..."
                if (-not (Test-Path $venvDir)) {
                    & python -m venv $venvDir
                }
                $venvPy = Join-Path $venvDir "Scripts\python.exe"
                & $venvPy -m pip install --upgrade pip --quiet
                & $venvPy -m pip install -r $reqFile
                Write-Host "  [OK] $skill .venv ready" -ForegroundColor Green
            }
        }
    }
}

Write-Host "`n=== RESTORE COMPLETE ===" -ForegroundColor Cyan
Write-Host "Next steps (see RESTORE_ON_NEW_PC.md):" -ForegroundColor Yellow
Write-Host "  1. Restore credentials: run '.\import_local_secrets_vault.ps1 -VaultPath <path\to\ntk_mcp_secrets.ntkvault>'"
Write-Host "     OR sign in fresh (Kaggle token in mcp_config.json, 'python colab_mcp_bridge.py --login', HF OAuth click)."
Write-Host "  2. If not run yet, run '.\restore_ntk_mcp.ps1 -SetupVenvs' to build skill Python environments."
Write-Host "  3. Restart Antigravity so all restored MCP servers and global skills reload cleanly."
