param([string[]]$Cmds, [string]$Port)
if (-not $Port) {
  $dev = Get-PnpDevice -PresentOnly | Where-Object { $_.FriendlyName -match 'CH340 \((COM\d+)\)' } | Select-Object -First 1
  if ($dev -and $dev.FriendlyName -match '\((COM\d+)\)') { $Port = $Matches[1] } else { "NO CH340 PORT FOUND"; exit 1 }
}
"Port: $Port"
$p = New-Object System.IO.Ports.SerialPort $Port,115200,'None',8,'One'
$p.NewLine = "`n"; $p.DtrEnable = $false
try { $p.Open() } catch { "OPEN FAILED: $($_.Exception.Message)"; exit 1 }
Start-Sleep -Seconds 2; $null = $p.ReadExisting()
function Send-Cmd($c, $secs) {
  $p.WriteLine($c); $deadline = (Get-Date).AddSeconds($secs); $buf = ''
  while ((Get-Date) -lt $deadline) { Start-Sleep -Milliseconds 250; $buf += $p.ReadExisting(); if ($buf -match '(?m)^ok\s*$' -or $buf -match 'Error|Kill|Halt|Failed') { Start-Sleep -Milliseconds 250; $buf += $p.ReadExisting(); break } }
  "=== $c ===`n" + (($buf -split "`n" | Where-Object { $_ -notmatch 'busy: processing' -and $_.Trim() -ne '' }) -join "`n")
  if ($buf -match 'Error|Kill|Halt|Failed' -or $buf -eq '') { throw "STOP after $c" }
}
try { foreach ($c in $Cmds) { $t = 10; if ($c -match '^G28|^G29') { $t = 300 } elseif ($c -eq 'M400') { $t = 60 }; Send-Cmd $c $t } }
catch { ">>> $($_.Exception.Message)" }
$p.Close()
