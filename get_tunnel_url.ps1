param([int]$Seconds = 90)
# Ждёт появления адреса *.trycloudflare.com в tunnel.log (до 90 секунд)
$end = (Get-Date).AddSeconds($Seconds)
while ((Get-Date) -lt $end) {
  if (Test-Path 'tunnel.log') {
    $hits = Select-String -Path 'tunnel.log' -Pattern 'https://[a-z0-9-]+\.trycloudflare\.com' -AllMatches -ErrorAction SilentlyContinue
    foreach ($h in $hits) {
      foreach ($m in $h.Matches) {
        if ($m.Value -notlike 'https://api.*') { Write-Output $m.Value; exit 0 }
      }
    }
  }
  Start-Sleep -Seconds 1
}
exit 1
