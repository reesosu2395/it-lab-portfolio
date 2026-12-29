param([string]$Peer)
Write-Host "== IP configuration =="; ipconfig /all
$gateway = (Get-NetRoute -DestinationPrefix '0.0.0.0/0' | Sort-Object RouteMetric | Select-Object -First 1).NextHop
if ($gateway) { Write-Host "`n== Gateway $gateway =="; Test-Connection $gateway -Count 3 }
if ($Peer) { Write-Host "`n== Peer $Peer =="; Test-Connection $Peer -Count 3 }
Write-Host "`n== DNS =="; Resolve-DnsName example.com
Write-Host "`n== HTTPS =="; Test-NetConnection example.com -Port 443
