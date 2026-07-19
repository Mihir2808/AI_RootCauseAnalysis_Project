$ErrorActionPreference = "Stop"
$baseUrl = "http://127.0.0.1:8080/api/v1"
$sampleLog = Join-Path $PSScriptRoot "..\data\sample_logs\cog_provisioning_failure.log"
$logs = [System.IO.File]::ReadAllText($sampleLog)

Write-Host "Health check..."
Invoke-RestMethod -Uri "$baseUrl/health" | ConvertTo-Json

Write-Host "Running RCA analysis..."
$body = @{
    logs = $logs
    service_name = "cog-provisioning-gateway"
    environment = "production"
    transaction_id = "TXN-884422991"
    incident_context = "Spike in addSubscriber failures observed in Kibana alarm dashboard"
} | ConvertTo-Json -Depth 5 -Compress

$result = Invoke-RestMethod -Uri "$baseUrl/analyze" -Method Post -Body $body -ContentType "application/json; charset=utf-8" -TimeoutSec 600
$result | ConvertTo-Json -Depth 8
