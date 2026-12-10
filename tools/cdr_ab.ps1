<#
  A/B launches for pull tuning: for each variant, copies its cdr_pull.script into the live-linked src, runs the cdr
  suite, retries a launch that died before its first scenario (load crash), then restores the current file.
  Usage (workspace root, PowerShell):
    powershell -ExecutionPolicy Bypass -File mods\corpse-dragging\tools\cdr_ab.ps1 -Variants "v2=C:\...\cdr_pull_v2.script,v3=current" -Scenarios "drag,mutant_dog"
  "current" = the file now in src. Prints the runner JIT lines per variant at the end.
#>
param([Parameter(Mandatory)][string]$Variants, [string]$Scenarios = 'drag,drag_face_s10,mutant_dog', [int]$Retries = 3)
$ErrorActionPreference = 'Stop'
$root = 'F:\Claude Code'
$live = Join-Path $root 'mods\corpse-dragging\src\gamedata\scripts\cdr_pull.script'
$keep = Join-Path $env:TEMP ('cdr_pull_keep_{0}.script' -f (Get-Date -Format 'HHmmss'))
Copy-Item $live $keep -Force
$out = @()
try {
    foreach ($v in $Variants.Split(',')) {
        $name, $file = $v.Split('=', 2)
        if ($file -eq 'current') { Copy-Item $keep $live -Force } else { Copy-Item $file $live -Force }
        for ($try = 1; $try -le $Retries; $try++) {
            $txt = & powershell -ExecutionPolicy Bypass -File (Join-Path $root 'tools\autotest\run.ps1') -Suite cdr -Scenarios $Scenarios 2>&1 | Out-String
            $id = [regex]::Match($txt, 'run (\d{8}-\d{6})').Groups[1].Value
            $rep = Join-Path $root "reports\autotest-$id.txt"
            $started = (Test-Path $rep) -and (Select-String $rep -Pattern 'SCENARIO' -Quiet)
            Write-Host "[cdr_ab] $name try $try run $id started=$started"
            if ($started) { break }
        }
        $out += "== $name run $id"
        if (Test-Path $rep) { $out += (Select-String $rep -Pattern 'SCENARIO|RESULT|JIT ' | ForEach-Object { $_.Line }) }
    }
} finally {
    Copy-Item $keep $live -Force
    Write-Host "[cdr_ab] restored the current cdr_pull.script"
}
$out
