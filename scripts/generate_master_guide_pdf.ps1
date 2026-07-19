# Generates docs/RCA_Master_Interview_Guide.pdf from HTML
$root = Split-Path $PSScriptRoot -Parent
$html = Join-Path $root "docs\RCA_Master_Interview_Guide.html"
$pdf = Join-Path $root "docs\RCA_Master_Interview_Guide.pdf"
$chrome = "C:\Program Files\Google\Chrome\Application\chrome.exe"

if (-not (Test-Path $html)) {
    Write-Error "HTML guide not found: $html"
    exit 1
}

$htmlUri = [System.Uri]::new($html).AbsoluteUri
& $chrome --headless --disable-gpu --no-pdf-header-footer --print-to-pdf="$pdf" $htmlUri 2>$null
Start-Sleep -Seconds 2
if (Test-Path $pdf) {
    $size = (Get-Item $pdf).Length
    Write-Host "PDF created: $pdf ($size bytes)"
    exit 0
}

Write-Error "PDF generation failed"
exit 1
