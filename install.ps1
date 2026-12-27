$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath $PSScriptRoot
try {
    if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
        throw 'Instala uv desde https://docs.astral.sh/uv/getting-started/installation/ y abre de nuevo PowerShell.'
    }
    uv sync --locked --no-dev --python 3.13
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo preparar el entorno' }
    & .\.venv\Scripts\brilliant.exe init @args
    if ($LASTEXITCODE -ne 0) { throw 'No se pudo inicializar Brilliant' }
    & .\.venv\Scripts\brilliant.exe doctor
    if ($LASTEXITCODE -ne 0) { throw 'El diagnóstico falló' }
} finally {
    Pop-Location
}
