# Pre-upload secret scan for GitHub
$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent

$patterns = @(
    "amdocs",
    "Amdocs",
    "AMDOCS",
    "ai-framework",
    "8085/api",
    "80bc2a92",
    "mihirk@",
    "password\s*=",
    "jdbc:",
    "postgres://",
    "mongodb://"
)

$skipDirs = @(".venv", ".pytest_cache", "__pycache__", ".git")
$skipFiles = @("verify_no_secrets.ps1")
$issues = @()

Get-ChildItem -Path $root -Recurse -File | Where-Object {
    $rel = $_.FullName.Substring($root.Length + 1)
    -not ($skipDirs | Where-Object { $rel -like "$_*\\*" -or $rel -like "$_*" })
} | ForEach-Object {
    if ($_.Name -eq ".env") { return }
    if ($skipFiles -contains $_.Name) { return }
    $content = Get-Content $_.FullName -Raw -ErrorAction SilentlyContinue
    if (-not $content) { return }
    foreach ($pattern in $patterns) {
        if ($content -match $pattern) {
            $issues += "$($_.FullName): matched '$pattern'"
        }
    }
}

if ($issues.Count -eq 0) {
    Write-Host "OK: No known secret patterns found in project files."
    if (Test-Path (Join-Path $root ".env")) {
        Write-Host "NOTE: Local .env exists - keep it private (already in .gitignore)."
    }
    exit 0
}

Write-Host "POTENTIAL ISSUES FOUND:"
$issues | ForEach-Object { Write-Host " - $_" }
exit 1
