$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
        throw 'Install uv from https://docs.astral.sh/uv/getting-started/installation/ and restart PowerShell.'
    }
    uv sync --locked --no-dev --python 3.13
    if ($LASTEXITCODE -ne 0) { throw 'Failed to set up the environment' }
    & .\.venv\Scripts\brilliant.exe init @args
    if ($LASTEXITCODE -ne 0) { throw 'Failed to initialize Brilliant' }
    & .\.venv\Scripts\brilliant.exe doctor
    if ($LASTEXITCODE -ne 0) { throw 'Diagnostics failed' }
} finally {
    Pop-Location
}
