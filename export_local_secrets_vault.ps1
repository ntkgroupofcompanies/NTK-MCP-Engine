<#
.SYNOPSIS
    Exports NTK's live local MCP secrets & OAuth files into an AES-256 encrypted
    portable vault (.ntkvault) stored OUTSIDE git for USB / Google Drive transfer.
.DESCRIPTION
    NEVER commits secrets to GitHub. Uses native Windows .NET AES-256-CBC +
    PBKDF2-SHA256 (100,000 iterations) with a passphrase you type interactively.
.PARAMETER OutputPath
    Destination path for the encrypted vault file. Defaults to
    <RepoRoot>\_LOCAL_SECRETS_DO_NOT_PUSH\ntk_mcp_secrets.ntkvault (gitignored).
.PARAMETER IncludeSecretesTxt
    Also include documents\Secretes.txt if present.
.EXAMPLE
    .\export_local_secrets_vault.ps1
    .\export_local_secrets_vault.ps1 -OutputPath "E:\ntk_mcp_secrets.ntkvault" -IncludeSecretesTxt
#>
[CmdletBinding()]
param(
    [string]$OutputPath = "",
    [switch]$IncludeSecretesTxt
)

$ErrorActionPreference = "Stop"
$RepoRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
if ([string]::IsNullOrWhiteSpace($OutputPath)) {
    $LocalVaultDir = Join-Path $RepoRoot "_LOCAL_SECRETS_DO_NOT_PUSH"
    New-Item -ItemType Directory -Path $LocalVaultDir -Force | Out-Null
    $OutputPath = Join-Path $LocalVaultDir "ntk_mcp_secrets.ntkvault"
}

$GeminiConfig = Join-Path $env:USERPROFILE ".gemini\config"
$AgyDir = Join-Path $env:USERPROFILE ".gemini\antigravity"

$filesToPack = [ordered]@{
    "gemini_config/mcp_config.json"        = Join-Path $GeminiConfig "mcp_config.json"
    "gemini_config/colab_mcp_oauth.json"   = Join-Path $GeminiConfig "colab_mcp_oauth.json"
    "antigravity/mcp_oauth_tokens.json"    = Join-Path $AgyDir "mcp_oauth_tokens.json"
}
if ($IncludeSecretesTxt) {
    $filesToPack["workspace/documents/Secretes.txt"] = Join-Path $RepoRoot "documents\Secretes.txt"
}

$bundle = [ordered]@{
    version       = 1
    exported_at   = (Get-Date).ToString("o")
    source_user   = $env:USERNAME
    source_home   = $env:USERPROFILE
    source_repo   = $RepoRoot
    files         = [ordered]@{}
}

Write-Host "=== Exporting Encrypted NTK MCP Secrets Vault ===" -ForegroundColor Cyan
foreach ($key in $filesToPack.Keys) {
    $srcPath = $filesToPack[$key]
    if (Test-Path $srcPath) {
        $bytes = [System.IO.File]::ReadAllBytes($srcPath)
        $bundle.files[$key] = [Convert]::ToBase64String($bytes)
        Write-Host "  [+] Packed $key" -ForegroundColor Green
    } else {
        Write-Host "  [-] Skipped (not found): $key" -ForegroundColor DarkGray
    }
}

if ($bundle.files.Count -eq 0) {
    throw "No credential files found to export."
}

$secPass1 = Read-Host "Enter a strong vault passphrase" -AsSecureString
$secPass2 = Read-Host "Confirm vault passphrase" -AsSecureString

$bstr1 = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secPass1)
$bstr2 = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secPass2)
try {
    $p1 = [Runtime.InteropServices.Marshal]::PtrToStringAuto($bstr1)
    $p2 = [Runtime.InteropServices.Marshal]::PtrToStringAuto($bstr2)
    if ([string]::IsNullOrEmpty($p1) -or $p1 -ne $p2) {
        throw "Passphrases did not match or were empty."
    }

    $plainBytes = [System.Text.Encoding]::UTF8.GetBytes(($bundle | ConvertTo-Json -Depth 10))
    $salt = New-Object byte[] 32
    $iv = New-Object byte[] 16
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    $rng.GetBytes($salt)
    $rng.GetBytes($iv)

    $kdf = New-Object System.Security.Cryptography.Rfc2898DeriveBytes($p1, $salt, 100000, [System.Security.Cryptography.HashAlgorithmName]::SHA256)
    $aesKey = $kdf.GetBytes(32)
    $hmacKey = $kdf.GetBytes(32)

    $aes = [System.Security.Cryptography.Aes]::Create()
    $aes.KeySize = 256
    $aes.Mode = [System.Security.Cryptography.CipherMode]::CBC
    $aes.Padding = [System.Security.Cryptography.PaddingMode]::PKCS7
    $aes.Key = $aesKey
    $aes.IV = $iv

    $ms = New-Object System.IO.MemoryStream
    $cs = New-Object System.Security.Cryptography.CryptoStream($ms, $aes.CreateEncryptor(), [System.Security.Cryptography.CryptoStreamMode]::Write)
    $cs.Write($plainBytes, 0, $plainBytes.Length)
    $cs.FlushFinalBlock()
    $cipherBytes = $ms.ToArray()
    $cs.Dispose()
    $ms.Dispose()
    $aes.Dispose()

    # Authenticate (salt || iv || ciphertext) with HMAC-SHA256
    $authData = New-Object byte[] ($salt.Length + $iv.Length + $cipherBytes.Length)
    [Buffer]::BlockCopy($salt, 0, $authData, 0, $salt.Length)
    [Buffer]::BlockCopy($iv, 0, $authData, $salt.Length, $iv.Length)
    [Buffer]::BlockCopy($cipherBytes, 0, $authData, $salt.Length + $iv.Length, $cipherBytes.Length)

    $hmac = New-Object System.Security.Cryptography.HMACSHA256(, $hmacKey)
    $tag = $hmac.ComputeHash($authData)
    $hmac.Dispose()

    $vaultObj = [ordered]@{
        format     = "NTK-VAULT-AES256-CBC-HMACSHA256-V1"
        iterations = 100000
        salt       = [Convert]::ToBase64String($salt)
        iv         = [Convert]::ToBase64String($iv)
        hmac       = [Convert]::ToBase64String($tag)
        ciphertext = [Convert]::ToBase64String($cipherBytes)
    }

    $outParent = Split-Path -Parent $OutputPath
    if ($outParent -and -not (Test-Path $outParent)) {
        New-Item -ItemType Directory -Path $outParent -Force | Out-Null
    }
    [System.IO.File]::WriteAllText($OutputPath, ($vaultObj | ConvertTo-Json -Depth 5), [System.Text.UTF8Encoding]::new($false))
} finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr1)
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($bstr2)
}

Write-Host "`n[OK] Encrypted vault saved to: $OutputPath" -ForegroundColor Green
Write-Host "Copy ONLY that .ntkvault file via USB or private Drive to your new PC (NEVER push it to GitHub)." -ForegroundColor Yellow
