#Requires -Modules ActiveDirectory
[CmdletBinding(SupportsShouldProcess)]
param(
    [string]$CsvPath = (Join-Path $PSScriptRoot '..\users.csv'),
    [string]$Domain = 'lab.local'
)
$domainDn = ($Domain.Split('.') | ForEach-Object { "DC=$_" }) -join ','
$labOu = "OU=Lab,$domainDn"
$initialPassword = Read-Host 'Initial lab password for seeded users' -AsSecureString

function Ensure-Ou($Name, $Parent) {
    $dn = "OU=$Name,$Parent"
    if (-not (Get-ADOrganizationalUnit -LDAPFilter "(distinguishedName=$dn)" -ErrorAction SilentlyContinue)) {
        if ($PSCmdlet.ShouldProcess($dn, 'Create OU')) {
            New-ADOrganizationalUnit -Name $Name -Path $Parent | Out-Null
        }
    }
    return $dn
}
$departments = Ensure-Ou 'Departments' (Ensure-Ou 'Lab' $domainDn)
$office = Ensure-Ou 'Office' $departments
$sales = Ensure-Ou 'Sales' $departments
Ensure-Ou 'Workstations' $labOu | Out-Null
Ensure-Ou 'Admins' $labOu | Out-Null

foreach ($group in 'GG-Office-Users','GG-Sales-Users','GG-Helpdesk') {
    if (-not (Get-ADGroup -LDAPFilter "(sAMAccountName=$group)" -ErrorAction SilentlyContinue)) {
        if ($PSCmdlet.ShouldProcess($group, 'Create security group')) {
            New-ADGroup -Name $group -GroupScope Global -GroupCategory Security -Path $labOu | Out-Null
        }
    }
}
foreach ($user in Import-Csv $CsvPath) {
    $sam = ("{0}.{1}" -f $user.FirstName, $user.LastName).ToLower()
    if (Get-ADUser -LDAPFilter "(sAMAccountName=$sam)" -ErrorAction SilentlyContinue) { continue }
    $path = if ($user.OU -eq 'Office') { $office } else { $sales }
    if ($PSCmdlet.ShouldProcess($sam, 'Create user')) {
        New-ADUser -Name "$($user.FirstName) $($user.LastName)" -GivenName $user.FirstName `
            -Surname $user.LastName -SamAccountName $sam `
            -UserPrincipalName "$sam@$Domain" -Department $user.Department `
            -Title $user.Title -Path $path -AccountPassword $initialPassword `
            -ChangePasswordAtLogon $true -Enabled $true
        Add-ADGroupMember -Identity "GG-$($user.Department)-Users" -Members $sam
    }
}
Write-Host 'Lab directory seed complete. Review the results in Active Directory Users and Computers.'
