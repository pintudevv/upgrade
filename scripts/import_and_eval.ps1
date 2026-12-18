param(
    [Parameter(Mandatory = $true)]
    [string]$GgufPath,

    [string]$ModelName = "qwen3.5-rust-lora:4b",

    [string]$Tag = "lora_sft_v1"
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
$ResolvedGguf = (Resolve-Path $GgufPath).Path

$ModelfilePath = Join-Path $Root "Modelfile.rust-lora"
$ModelfileContent = @"
FROM $ResolvedGguf
RENDERER qwen3.5
PARSER qwen3.5
PARAMETER temperature 0
PARAMETER top_k 20
PARAMETER top_p 0.95
"@

Set-Content -Path $ModelfilePath -Value $ModelfileContent -Encoding UTF8
Write-Host "Wrote $ModelfilePath"

Write-Host "Registering $ModelName in Ollama..."
ollama create $ModelName -f $ModelfilePath
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "Running 10-task Rust hard exam on $ModelName..."
Set-Location $Root
python -u runner\evaluate.py --model $ModelName --track rust --tag $Tag --num-predict 2500 --num-gpu 33
