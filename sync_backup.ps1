<#
.SYNOPSIS
    Syncs NTK's Antigravity global preferences, standing memory, custom skills,
    sanitized MCP config templates, and workspace folder skeletons into this repo
    for GitHub backup (zero media, zero plaintext secrets).
.EXAMPLE
    .\sync_backup.ps1
#>
[CmdletBinding()]
param()

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$PortableRoot = Join-Path $RepoRoot "_antigravity_portable"
$GeminiConfig = Join-Path $env:USERPROFILE ".gemini\config"
$AgentsSkills = Join-Path $env:USERPROFILE ".agents\skills"

Write-Host "=== NTK MCP Engine Sync ===" -ForegroundColor Cyan
Write-Host "Repo root     : $RepoRoot"
Write-Host "Gemini config : $GeminiConfig"

# 1. Recreate _antigravity_portable cleanly so removed files don't linger
if (Test-Path $PortableRoot) {
    Remove-Item -Path $PortableRoot -Recurse -Force
}
$GlobalOut = Join-Path $PortableRoot "global_config"
$TemplatesOut = Join-Path $GlobalOut "templates"
$KnowledgeOut = Join-Path $PortableRoot "knowledge"
$SkillsGeminiOut = Join-Path $PortableRoot "skills_gemini"
$SkillsAgentsOut = Join-Path $PortableRoot "skills_agents"
$McpTemplatesOut = Join-Path $PortableRoot "mcp_templates"
$StudiosOut = Join-Path $PortableRoot "studios"

foreach ($d in @($GlobalOut, $TemplatesOut, $KnowledgeOut, $SkillsGeminiOut, $SkillsAgentsOut, $McpTemplatesOut, $StudiosOut)) {
    New-Item -ItemType Directory -Path $d -Force | Out-Null
}

# 2. Copy Global Preferences & Operating Standards
$GlobalFiles = @(
    "AGENTS.md",
    "USER-PREFERENCES.md",
    "MASTER_OPERATING_STANDARD.md",
    "DEVELOPMENT-STANDARDS.md",
    "WORKFLOWS.md",
    "PROJECT-REGISTRY.md"
)
foreach ($f in $GlobalFiles) {
    $src = Join-Path $GeminiConfig $f
    if (Test-Path $src) {
        Copy-Item -Path $src -Destination (Join-Path $GlobalOut $f) -Force
    }
}
if (Test-Path (Join-Path $GeminiConfig "templates")) {
    Copy-Item -Path (Join-Path $GeminiConfig "templates\*") -Destination $TemplatesOut -Recurse -Force
}

# 3. Copy Standing Personal Intelligence / Memory (NTK_V5_Transfer_Kit)
$KnowledgeSrc = Join-Path $GeminiConfig "knowledge"
if (Test-Path $KnowledgeSrc) {
    Copy-Item -Path (Join-Path $KnowledgeSrc "*") -Destination $KnowledgeOut -Recurse -Force
}

# Helper to copy a skill folder without .venv / node_modules / __pycache__ / rendered videos
function Copy-CleanSkill {
    param(
        [string]$SourceDir,
        [string]$DestDir
    )
    if (-not (Test-Path $SourceDir)) { return }
    New-Item -ItemType Directory -Path $DestDir -Force | Out-Null
    $excludeDirs = @(".venv", "venv", "node_modules", "__pycache__", ".git", ".pytest_cache", "dist", "build")
    $excludeExts = @(".mp4", ".mov", ".mkv", ".avi", ".wav", ".mp3", ".m4a", ".flac", ".pyc", ".pyo", ".zip")

    Get-ChildItem -Path $SourceDir -Recurse -Force | ForEach-Object {
        $rel = $_.FullName.Substring($SourceDir.Length).TrimStart('\')
        $parts = $rel -split '\\'
        foreach ($p in $parts) {
            if ($excludeDirs -contains $p) { return }
        }
        $target = Join-Path $DestDir $rel
        if ($_.PSIsContainer) {
            New-Item -ItemType Directory -Path $target -Force | Out-Null
        } else {
            if ($excludeExts -contains $_.Extension.ToLowerInvariant()) { return }
            $parent = Split-Path -Parent $target
            if (-not (Test-Path $parent)) {
                New-Item -ItemType Directory -Path $parent -Force | Out-Null
            }
            Copy-Item -Path $_.FullName -Destination $target -Force
        }
    }
}

# 4. Copy NTK MCP Custom Skills
$GeminiSkillsList = @(
    "ai-micro-drama",
    "bigwiz-cartoon-stories",
    "stickman-explainer",
    "browseros-neo",
    "browser-audio-ai-studio",
    "scout",
    "security-audit"
)
foreach ($skill in $GeminiSkillsList) {
    $src = Join-Path $GeminiConfig "skills\$skill"
    if (Test-Path $src) {
        Copy-CleanSkill -SourceDir $src -DestDir (Join-Path $SkillsGeminiOut $skill)
        Write-Host "  [OK] Synced ~/.gemini/config/skills/$skill" -ForegroundColor Green
    }
}

$AgentsSkillsList = @(
    "media-toolbox",
    "user-operating-workflows"
)
foreach ($skill in $AgentsSkillsList) {
    $src = Join-Path $AgentsSkills $skill
    if (Test-Path $src) {
        Copy-CleanSkill -SourceDir $src -DestDir (Join-Path $SkillsAgentsOut $skill)
        Write-Host "  [OK] Synced ~/.agents/skills/$skill" -ForegroundColor Green
    }
}

# 4b. Copy Clean Snapshots of Embedded Studio Repos (NTK_AI_Studios & NTK_Kaggle_Studio, minus .git and media)
foreach ($studio in @("NTK_AI_Studios", "NTK_Kaggle_Studio")) {
    $src = Join-Path $RepoRoot $studio
    if (Test-Path $src) {
        Copy-CleanSkill -SourceDir $src -DestDir (Join-Path $StudiosOut $studio)
        Write-Host "  [OK] Synced studio snapshot $studio" -ForegroundColor Green
    }
}

# 5. Generate Sanitized mcp_config.template.json (ZERO SECRETS)
$McpSrc = Join-Path $GeminiConfig "mcp_config.json"
if (Test-Path $McpSrc) {
    $raw = Get-Content -Path $McpSrc -Raw | ConvertFrom-Json
    $sanitized = [ordered]@{ mcpServers = [ordered]@{} }
    foreach ($p in $raw.mcpServers.PSObject.Properties) {
        $srv = [ordered]@{}
        foreach ($k in $p.Value.PSObject.Properties) {
            if ($k.Name -eq "headers") {
                $hdr = [ordered]@{}
                foreach ($hk in $k.Value.PSObject.Properties) {
                    $tokenName = ($p.Name.ToUpper() -replace '[^A-Z0-9]', '_') + "_" + ($hk.Name.ToUpper() -replace '[^A-Z0-9]', '_')
                    $hdr[$hk.Name] = "{{SET_${tokenName}}}"
                }
                $srv[$k.Name] = $hdr
            } elseif ($k.Name -eq "env") {
                $envMap = [ordered]@{}
                foreach ($ek in $k.Value.PSObject.Properties) {
                    $envMap[$ek.Name] = "{{SET_$($ek.Name)}}"
                }
                $srv[$k.Name] = $envMap
            } elseif ($k.Name -eq "args") {
                $newArgs = @()
                foreach ($a in $k.Value) {
                    $s = [string]$a
                    $s = $s -replace [regex]::Escape($RepoRoot), "{{NTK_MCP_DIR}}"
                    $s = $s -replace [regex]::Escape($GeminiConfig), "{{GEMINI_CONFIG_DIR}}"
                    $s = $s -replace [regex]::Escape($env:USERPROFILE), "{{USER_HOME}}"
                    $newArgs += $s
                }
                $srv[$k.Name] = $newArgs
            } elseif ($k.Name -eq "command") {
                $s = [string]$k.Value
                if ($s -match "python(\.exe)?$") {
                    $s = "{{PYTHON_EXE}}"
                } elseif ($s -match "npx(\.cmd)?$") {
                    $s = "{{NPX_CMD}}"
                } else {
                    $s = $s -replace [regex]::Escape($env:USERPROFILE), "{{USER_HOME}}"
                }
                $srv[$k.Name] = $s
            } else {
                $srv[$k.Name] = $k.Value
            }
        }
        $sanitized.mcpServers[$p.Name] = $srv
    }
    $sanitizedJson = $sanitized | ConvertTo-Json -Depth 10
    [System.IO.File]::WriteAllText((Join-Path $McpTemplatesOut "mcp_config.template.json"), $sanitizedJson, [System.Text.UTF8Encoding]::new($false))
    Write-Host "  [OK] Generated sanitized mcp_config.template.json" -ForegroundColor Green
}

# 6. Generate Sanitized colab_mcp_oauth.template.json (ZERO SECRETS)
$colabTemplate = [ordered]@{
    client_id     = "{{GOOGLE_OAUTH_CLIENT_ID_FROM_GCP_PROJECT_NTK_NOTE}}"
    client_secret = "{{GOOGLE_OAUTH_CLIENT_SECRET_FROM_GCP_PROJECT_NTK_NOTE}}"
    redirect_uri  = "http://127.0.0.1"
    scopes        = @(
        "https://www.googleapis.com/auth/colaboratory",
        "openid",
        "email"
    )
    access_token  = ""
    refresh_token = ""
    expires_at    = 0
} | ConvertTo-Json -Depth 5
[System.IO.File]::WriteAllText((Join-Path $McpTemplatesOut "colab_mcp_oauth.template.json"), $colabTemplate, [System.Text.UTF8Encoding]::new($false))
Write-Host "  [OK] Generated sanitized colab_mcp_oauth.template.json" -ForegroundColor Green

# 7. Ensure Folder Structure Skeleton (.gitkeep in every working folder)
$SkeletonDirs = @(
    "audio",
    "audio\Stories",
    "audio\Stories\Kingmakers - Corridor Seven",
    "audio\Stories\Tori of Sorrowful Vibes",
    "audio\Stories\Truth",
    "audio\Voice samples",
    "documents",
    "download",
    "download\adverts",
    "download\adverts\7gk_security_30s",
    "download\adverts\prea_enterprise",
    "download\colab",
    "download\colab\avatar",
    "download\colab\cutout",
    "download\colab\i2v",
    "download\colab\images",
    "download\colab\music",
    "download\colab\sfx",
    "download\colab\soulx_flashhead_pro",
    "download\colab\stt",
    "download\colab\t2v",
    "download\colab\tts",
    "download\colab\tts_english",
    "download\colab\upscale",
    "download\hf",
    "download\kaggle",
    "download\kaggle\nigeria_election_story_narration",
    "download\kaggle\prea_enterprise_audio_advert",
    "download\kaggle\radio_drama_dec2026",
    "download\ntk_yarngpt2_test",
    "images",
    "images\PREA",
    "images\The 7th Gatekeepers Limited",
    "music",
    "videos",
    "AI-MICRO-DRAMA",
    "AI-MICRO-DRAMA\heir_to_hales_billions_trailer\02_references",
    "AI-MICRO-DRAMA\heir_to_hales_billions_trailer\03_clips",
    "AI-MICRO-DRAMA\heir_to_hales_billions_trailer\04_audio",
    "AI-MICRO-DRAMA\preabeauty_street_talk_ep01\02_references",
    "AI-MICRO-DRAMA\preabeauty_street_talk_ep01\03_clips",
    "AI-MICRO-DRAMA\preabeauty_street_talk_ep01\04_audio",
    "AI-MICRO-DRAMA\preabeauty_street_talk_forgive_cheating_10m\02_references",
    "AI-MICRO-DRAMA\preabeauty_street_talk_forgive_cheating_10m\03_clips",
    "AI-MICRO-DRAMA\preabeauty_street_talk_promo_advert\02_references",
    "AI-MICRO-DRAMA\preabeauty_street_talk_promo_advert\03_clips",
    "AI-MICRO-DRAMA\preabeauty_street_talk_promo_advert\04_audio",
    "AI-MICRO-DRAMA\prea_december_50_off\02_references",
    "AI-MICRO-DRAMA\prea_december_50_off\03_clips",
    "AI-MICRO-DRAMA\prea_december_50_off\04_audio",
    "AI-MICRO-DRAMA\prea_hollywood_flagship\02_references",
    "AI-MICRO-DRAMA\prea_hollywood_flagship\03_clips",
    "AI-MICRO-DRAMA\prea_hollywood_flagship\04_audio"
)
foreach ($relDir in $SkeletonDirs) {
    $fullDir = Join-Path $RepoRoot $relDir
    if (-not (Test-Path $fullDir)) {
        New-Item -ItemType Directory -Path $fullDir -Force | Out-Null
    }
    $keepFile = Join-Path $fullDir ".gitkeep"
    if (-not (Test-Path $keepFile)) {
        [System.IO.File]::WriteAllText($keepFile, "", [System.Text.UTF8Encoding]::new($false))
    }
}
Write-Host "  [OK] Refreshed $($SkeletonDirs.Count) folder .gitkeep skeletons" -ForegroundColor Green

# 8. Built-in Secret Leak Guard on _antigravity_portable
$secretPattern = "GOCSPX-[A-Za-z0-9_-]{15,}|hf_[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_-]{30,}|ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|KGAT_[A-Za-z0-9]{10,}|Bearer [A-Za-z0-9._-]{25,}|sk-[A-Za-z0-9]{20,}"
$leaks = Get-ChildItem -Path $PortableRoot -Recurse -File |
    Where-Object { $_.Extension -notin @(".png", ".jpg", ".jpeg", ".pdf") } |
    Select-String -Pattern $secretPattern -CaseSensitive:$true
if ($leaks) {
    Write-Error "SECRET LEAK DETECTED inside _antigravity_portable! Aborting sync:`n$($leaks | Out-String)"
    exit 1
}

Write-Host "`n[PASS] Sync complete and verified clean (0 secrets in _antigravity_portable)." -ForegroundColor Cyan
Write-Host "Next: run 'git status' then 'git add -A; git commit -m `"Sync NTK MCP engine`"; git push'" -ForegroundColor Yellow
