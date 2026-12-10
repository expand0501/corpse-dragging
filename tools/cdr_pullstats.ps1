<#
  Summarizes the [CDR] pull debug lines of an autotest game log per scenario (corpse-dragging tuning).
  Usage: powershell -ExecutionPolicy Bypass -File mods\corpse-dragging\tools\cdr_pullstats.ps1 -Log reports\autotest-<id>.xray.log
  Columns: n = seconds logged; jit = per-update jitter (m/s); jps = jitter summed per second (m/s per s, frame-rate
  independent); upd = pull updates per second; gap = hand to grip/held part (m); near = nearest body part to the NPC
  axis (m, min); inside = part-frames within 0.3 m (in_grip / in_head: the grip part / head among them; *_grab: the skipped first seconds; *_sum: totals); back = chest distance behind (anim) / in front (no anim); anchor = held part max distance.
  Values are median (p90). The first 2 s after the grab are skipped (settling).
#>
param([Parameter(Mandatory)][string]$Log, [int]$Skip = 2)

$scen = 'start'; $data = [ordered]@{}
function Add($k, $v) { if (-not $data.Contains($scen)) { $data[$scen] = @{} }; if (-not $data[$scen].ContainsKey($k)) { $data[$scen][$k] = New-Object System.Collections.ArrayList }; [void]$data[$scen][$k].Add([double]$v) }
$sec = 0
foreach ($line in Get-Content $Log) {
    if ($line -match '\] SCENARIO (\S+)') { $scen = $Matches[1]; $sec = 0; continue }
    if ($line -match '\[CDR\] pull: holding') { $sec = 0; continue }
    if ($line -match '\[CDR\] pull: jitter ([\d.]+) m/s per frame(?: \(([\d.]+) m/s per s\))?, held part ([\d.]+) m') {
        $sec++
        if ($sec -le $Skip) { continue }
        Add 'jit' $Matches[1]; Add 'anchor' $Matches[3]
        if ($Matches[2]) { Add 'jps' $Matches[2] }
        $script:lastjit = [double]$Matches[1]
        continue
    }
    $inRe = 'part-frames inside 0\.3 m (\d+)(?: \(grip part (\d+), head (\d+)\))?'
    if ($sec -le $Skip) {
        if ($line -match $inRe) { Add 'in_grab' $Matches[1]; if ($Matches[2]) { Add 'grip_grab' $Matches[2]; Add 'head_grab' $Matches[3] } }
        continue
    }
    if ($line -match '\[CDR\] pull: stats updates (\d+), worst gap (\d+) ms, hand to [a-z ]+ ([\-\d.]+) m, nearest part ([\-\d.]+) m') {
        Add 'upd' $Matches[1]; Add 'gap' $Matches[3]; Add 'near' $Matches[4]
        if ($line -match $inRe) { Add 'inside' $Matches[1]; if ($Matches[2]) { Add 'in_grip' $Matches[2]; Add 'in_head' $Matches[3] } }
        if (-not $data[$scen].ContainsKey('jps_calc')) { }
        Add 'jps_calc' ($script:lastjit * [double]$Matches[1])
        continue
    }
    if ($line -match '\[CDR\] pull: chest in the NPC frame (?:fwd|back) ([\-\d.]+) side ([\-\d.]+) up ([\-\d.]+)') {
        Add 'back' $Matches[1]; Add 'side' $Matches[2]; Add 'up' $Matches[3]
    }
}
function Q($a, $p) { if (-not $a -or $a.Count -eq 0) { return $null }; $s = $a | Sort-Object; $s[[math]::Min($s.Count - 1, [math]::Floor($p * ($s.Count - 1) + 0.5))] }
foreach ($k in $data.Keys) {
    $d = $data[$k]; $parts = @()
    $n = if ($d.ContainsKey('jit')) { $d['jit'].Count } else { 0 }
    foreach ($m in 'jit', 'jps_calc', 'jps', 'upd', 'gap', 'near', 'inside', 'back', 'side', 'up', 'anchor') {
        if ($d.ContainsKey($m)) { $parts += ('{0}={1:0.00}({2:0.00})' -f $m, (Q $d[$m] 0.5), (Q $d[$m] 0.9)) }
    }
    foreach ($m in 'inside', 'in_grip', 'in_head', 'in_grab', 'grip_grab', 'head_grab') {
        if ($d.ContainsKey($m)) { $parts += ('{0}_sum={1:0}' -f $m, ($d[$m] | Measure-Object -Sum).Sum) }
    }
    if ($d.ContainsKey('jit')) { $parts += ('jit_mean={0:0.000}' -f (($d['jit'] | Measure-Object -Average).Average)) }
    "{0,-22} n={1,-3} {2}" -f $k, $n, ($parts -join ' ')
}
