# Runs every task in order. Only one model is loaded at a time, because the laptop has 4 GB of RAM.
#   .\run_all.ps1          everything, including the slow model runs
#   .\run_all.ps1 -Quick   only the parts without a language model (seconds)
param([switch]$Quick, [string]$Python = "C:\New folder\venv\Scripts\python.exe")
$ErrorActionPreference = "Stop"
$env:PYTHONIOENCODING = "utf-8"
$env:HF_HUB_DISABLE_PROGRESS_BARS = "1"
$env:TRANSFORMERS_VERBOSITY = "error"

$steps = @(@("task1", "tokens_cost.py"), @("task3", "attention.py"), @("task3", "positional_encoding.py"))
if (-not $Quick) {
    $steps += @(@("task3", "bert_vs_gpt2.py"), @("task2", "limits_lab.py"), @("task4", "classify.py"),
                @("task4", "cot.py"), @("task4", "sampling.py"), @("task4", "extract.py"), @("task4", "rewrites.py"))
}
foreach ($s in $steps) {
    Write-Host "`n===== $($s[0])\$($s[1]) =====" -ForegroundColor Cyan
    Push-Location (Join-Path $PSScriptRoot $s[0])
    try {
        & $Python $s[1]
        if ($LASTEXITCODE -ne 0) { throw "$($s[1]) failed" }
    } finally { Pop-Location }
}
Write-Host "`nAll steps ran." -ForegroundColor Green
