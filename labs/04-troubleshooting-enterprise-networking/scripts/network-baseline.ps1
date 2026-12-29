Write-Host "Date: $(Get-Date -Format o)"
Write-Host "Host: $env:COMPUTERNAME"
Write-Host "`n== IP configuration =="; ipconfig /all
Write-Host "`n== Routes =="; Get-NetRoute -AddressFamily IPv4 |
    Sort-Object DestinationPrefix | Format-Table DestinationPrefix,NextHop,InterfaceAlias
foreach ($target in '192.168.10.1','192.168.10.10','192.168.20.1','10.10.0.1') {
    Write-Host "`n== Ping $target =="
    Test-Connection $target -Count 2 -ErrorAction SilentlyContinue
}
Write-Host "`n== DNS checks =="
Resolve-DnsName lab.local -Server 192.168.10.10 -ErrorAction SilentlyContinue
Resolve-DnsName example.com -Server 192.168.10.10 -ErrorAction SilentlyContinue
