$ErrorActionPreference='Stop'
$old=$env:BRILLIANT_MODEL
try {
    $env:BRILLIANT_MODEL='gguf'
    uv run --no-project --python 3.12 --with-editable "$PSScriptRoot" --with llama-cpp-python==0.3.16 brilliant @args
    $code=$LASTEXITCODE
} finally {
    $env:BRILLIANT_MODEL=$old
}
exit $code
