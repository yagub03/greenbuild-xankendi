param(
    [Parameter(Mandatory = $true)]
    [string]$TiffPath,

    [Parameter(Mandatory = $true)]
    [string]$MetadataDirectory
)

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$Python = Join-Path $ProjectRoot ".venv\Scripts\python.exe"

if (-not (Test-Path -LiteralPath $Python)) { throw "Virtual mühit tapılmadı." }
if (-not (Test-Path -LiteralPath $TiffPath)) { throw "TIFF tapılmadı: $TiffPath" }
if (-not (Test-Path -LiteralPath $MetadataDirectory)) { throw "Metadata qovluğu tapılmadı: $MetadataDirectory" }

Push-Location $ProjectRoot
try {
    & $Python -m app.cli inspect-raster $TiffPath --json reports/tiff_audit.json --md reports/tiff_audit.md --sidecar-dir $MetadataDirectory
    & $Python -m app.cli make-preview $TiffPath --audit reports/tiff_audit.json --out derived/band_1_2_3_preview.png
    & $Python -m app.cli build-cog $TiffPath --out derived/Khankendi_Clip.cog.tif
    & $Python -m app.cli compute-indices $TiffPath --audit reports/tiff_audit.json --out-dir derived/indices
    & $Python -m app.cli classify-clusters $TiffPath --audit reports/tiff_audit.json --out-dir derived/classification
    & $Python -m app.cli score-suitability $TiffPath --audit reports/tiff_audit.json --confidence derived/classification/cluster_confidence.tif --out-dir derived/suitability
    & $Python -m app.cli analyze-aoi derived/classification/spectral_clusters.tif --audit reports/tiff_audit.json --kind clusters --json reports/aoi_cluster_statistics.json --csv reports/aoi_cluster_statistics.csv
    & $Python -m app.cli generate-report --audit reports/tiff_audit.json --clusters derived/classification/spectral_clusters.tif --decisions derived/suitability/suitability_decision.tif
    Write-Host "Pipeline tamamlandı. Nəticələr derived/ və reports/ qovluqlarındadır." -ForegroundColor Green
}
finally {
    Pop-Location
}
