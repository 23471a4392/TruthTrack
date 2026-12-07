$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Push-Location $root
try {
    Write-Host "Running TruthTrack Backend Pytest..."
    & ".\backend\.venv\Scripts\python.exe" -m pytest backend\tests -v
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    Push-Location frontend
    Write-Host "Running Frontend Vitest..."
    npm test
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    Write-Host "Running Frontend TypeScript Check..."
    npm run typecheck
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

    Write-Host "Building Frontend Production Bundle..."
    npm run build
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    Pop-Location
    Write-Host "All TruthTrack CI checks passed!"
} finally {
    Pop-Location
}
