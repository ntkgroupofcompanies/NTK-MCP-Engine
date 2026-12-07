<#
.SYNOPSIS
    Decrypts an NTK MCP encrypted vault (.ntkvault) on a new PC and restores
    live MCP credentials, automatically rewriting Windows paths for this PC.
.PARAMETER VaultPath
    Path to the ntk_mcp_secrets.ntkvault file (e.g. from USB or local drive).
.EXAMPLE
    .\import_local_secrets_vault.ps1 -VaultPath "E:\ntk_mcp_secrets.ntkvault"
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)]
    [string]$VaultPath
)

$ErrorActionPreference = "Stop"
if (-not (Test-Path $VaultPath)) {
    throw "Vault file not found: $VaultPath"
}

$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$GeminiConfig = Join-Path $env:USERPROFILE ".gemini\config"
$AgyDir = Join-Path $env:USERPROFILE ".gemini\antigravity"
New-Item -ItemType Directory -Path $GeminiConfig -Force | Out-Null
New-Item -ItemType Directory -Path $AgyDir -Force | Out-Null

$vaultObj = Get-Content -Path $VaultPath -Raw | ConvertFrom-Json
if ($vaultObj.format -ne "NTK-VAULT-AES256-CBC-HMACSHA256-V1") {
    throw "Unsupported vault format: $($vaultObj.format)"
}

$secPass = Read-Host "Enter vault passphrase" -AsSecureString
$bstr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secPass)
try {
    $pass = [Runtime.InteropServices.Marshal]::PtrToStringAuto($bstr)

    $salt = [Convert]::FromBase64String($vaultObj.salt)
    $iv = [Convert]::FromBase64String($vaultObj.iv)
    $expectedTag = [Convert]::FromBase64String($vaultObj.hmac)
    $cipherBytes = [Convert]::FromBase64String($vaultObj.ciphertext)

    $kdf = New-Object System.Security.Cryptography.Rfc2898DeriveBytes($pass, $salt, [int]$vaultObj.iterations, [System.Security.Cryptography.HashAlgorithmName]::SHA256)
    $aesKey = $kdf.GetBytes(32)
    $hmacKey = $kdf.GetBytes(32)

    $authData = New-Object byte[] ($salt.Length + $iv.Length + $cipherBytes.Length)
    [Buffer]::BlockCopy($salt, 0, $authData, 0, $salt.Length)
    [Buffer]::BlockCopy($iv, 0, $authData, $salt.Length, $iv.Length)
    [Buffer]::BlockCopy($cipherBytes, 0, $authData, $salt.Length + $iv.Length, $cipherBytes.Length)

    $hmac = New-Object System.Security.Cryptography.HMACSHA256(, $hmacKey)
    $actualTag = $hmac.ComputeHash($authData)
    $hmac.Dispose()

    $diff = 0
    for ($i = 0; $i -lt $expectedTag.Length; $i++) {
        $diff = $diff -bor ($expectedTag[$i] -bxor $actualTag[$i])
    }
    if ($diff -ne 0) {
        throw "Invalid passphrase or corrupted vault file (HMAC verification failed)."
    }

    $aes = [System.Security.Cryptography.Aes]::Create()
    $aes.KeySize = 256
    $aes.Mode = [System.Security.Cryptography.CipherMode]::CBC
    $aes.Padding = [System.Security.Cryptography.PaddingMode]::PKCS7
    $aes.Key = $aesKey
    $aes.IV = $iv

    $ms = New-Object System.IO.MemoryStream(, $cipherBytes)
    $cs = New-Object System.Security.Cryptography.CryptoStream($ms, $aes.CreateDecryptor(), [System.Security.Cryptography.CryptoStreamMode]::Read)
    $sr = New-Object System.IO.StreamReader($cs, [System.Text.Encoding]::UTF8)
    $plainJson = $sr.ReadToEnd()
    $sr.Dispose()
    $cs.Dispose()
    $ms.Dispose()
    $aes.Dispose()
} finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr)
}

$bundle = $plainJson | ConvertFrom-Json
$sourceHome = [string]$bundle.source_home
$sourceRepo = [string]$bundle.source_repo

$pythonCmd = Get-Command python -ErrorAction SilentlyContinue
$pythonPath = if ($pythonCmd) { $pythonCmd.Source } else { "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe" }

Write-Host "=== Restoring Live Credentials onto $env:COMPUTERNAME ===" -ForegroundColor Cyan

foreach ($prop in $bundle.files.PSObject.Properties) {
    $key = $prop.Name
    $bytes = [Convert]::FromBase64String([string]$prop.Value)

    if ($key -eq "gemini_config/mcp_config.json") {
        $text = [System.Text.Encoding]::UTF8.GetString($bytes)
        if ($sourceRepo) {
            $text = $text.Replace($sourceRepo.Replace('\', '\\'), $RepoRoot.Replace('\', '\\'))
        }
        if ($sourceHome) {
            $text = $text.Replace($sourceHome.Replace('\', '\\'), $env:USERPROFILE.Replace('\', '\\'))
        }
        # Ensure colab python command points to valid Python on this machine if old path doesn't exist
        $obj = $text | ConvertFrom-Json
        if ($obj.mcpServers.colab -and -not (Test-Path $obj.mcpServers.colab.command)) {
            $obj.mcpServers.colab.command = $pythonPath
            $text = $obj | ConvertTo-Json -Depth 10
        }
        $dest = Join-Path $GeminiConfig "mcp_config.json"
        [System.IO.File]::WriteAllText($dest, $text, [System.Text.UTF8Encoding]::new($false))
        Write-Host "  [OK] Restored & path-adapted $dest" -ForegroundColor Green
    } elseif ($key -eq "gemini_config/colab_mcp_oauth.json") {
        $dest = Join-Path $GeminiConfig "colab_mcp_oauth.json"
        [System.IO.File]::WriteAllBytes($dest, $bytes)
        Write-Host "  [OK] Restored $dest" -ForegroundColor Green
    } elseif ($key -eq "antigravity/mcp_oauth_tokens.json") {
        $dest = Join-Path $AgyDir "mcp_oauth_tokens.json"
        [System.IO.File]::WriteAllBytes($dest, $bytes)
        Write-Host "  [OK] Restored $dest" -ForegroundColor Green
    } elseif ($key -eq "workspace/documents/Secretes.txt") {
        $dest = Join-Path $RepoRoot "documents\Secretes.txt"
        New-Item -ItemType Directory -Path (Split-Path -Parent $dest) -Force | Out-Null
        [System.IO.File]::WriteAllBytes($dest, $bytes)
        Write-Host "  [OK] Restored $dest" -ForegroundColor Green
    }
}

Write-Host "`n[PASS] Credentials restored. Restart Antigravity to load all live MCP servers." -ForegroundColor Cyan
