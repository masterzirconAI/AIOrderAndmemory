$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$schemaFile = Join-Path $repoRoot "supabase/schema/mie_core.sql"
$migrationsDir = Join-Path $repoRoot "supabase/migrations"

if (-not (Get-Command supabase -ErrorAction SilentlyContinue)) {
    throw "Supabase CLI is not installed. Install it, then retry."
}
if (-not (Test-Path $schemaFile)) {
    throw "SQL baseline not found: $schemaFile"
}

Push-Location $repoRoot
try {
    supabase migration new mie_v1_1_core
    if ($LASTEXITCODE -ne 0) {
        throw "supabase migration new failed with exit code $LASTEXITCODE"
    }

    $migration = Get-ChildItem -Path $migrationsDir -Filter "*_mie_v1_1_core.sql" |
        Sort-Object LastWriteTimeUtc -Descending |
        Select-Object -First 1

    if (-not $migration) {
        throw "The Supabase CLI did not create the expected migration file."
    }

    Copy-Item -Path $schemaFile -Destination $migration.FullName -Force
    Write-Host "Migration prepared: $($migration.FullName)" -ForegroundColor Green
    Write-Host "Next: run supabase start, supabase db reset and supabase db lint."
    Write-Host "Do not push to remote until the target project and its schema have been verified."
}
finally {
    Pop-Location
}
