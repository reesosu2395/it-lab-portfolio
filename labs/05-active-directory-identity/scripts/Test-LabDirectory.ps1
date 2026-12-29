#Requires -Modules ActiveDirectory
Write-Host '== Domain =='; Get-ADDomain | Select-Object DNSRoot,NetBIOSName,DomainMode
Write-Host "`n== Domain controllers =="; Get-ADDomainController | Select-Object HostName,IPv4Address,IsGlobalCatalog
Write-Host "`n== OUs =="; Get-ADOrganizationalUnit -Filter * | Select-Object Name,DistinguishedName
Write-Host "`n== Groups =="; Get-ADGroup -Filter "Name -like 'GG-*'" | Select-Object Name,GroupScope
Write-Host "`n== Users =="; Get-ADUser -Filter * -Properties Department,Title,Enabled |
    Select-Object SamAccountName,Department,Title,Enabled
Write-Host "`n== DNS SRV check =="; Resolve-DnsName _ldap._tcp.lab.local -Type SRV
