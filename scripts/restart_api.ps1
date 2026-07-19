# Stops stale RCA API workers and starts a fresh server on port 8080.
$ErrorActionPreference = "SilentlyContinue"
$projectRoot = Split-Path $PSScriptRoot -Parent
$port = 8080
$projectPattern = [regex]::Escape($projectRoot)

Get-CimInstance Win32_Process -Filter "Name='python.exe'" |
    Where-Object {
        $_.CommandLine -like "*uvicorn*" -and
        $_.CommandLine -like "*$projectPattern*"
    } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force }

Get-CimInstance Win32_Process -Filter "Name='python.exe'" |
    Where-Object { $_.CommandLine -like "*spawn_main(parent_pid=*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force }

Start-Sleep -Seconds 1

Set-Location $projectRoot
& "$projectRoot\.venv\Scripts\uvicorn.exe" app.main:app --host 127.0.0.1 --port $port
