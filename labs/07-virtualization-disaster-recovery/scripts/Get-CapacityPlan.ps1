# Capacity check for the lab VM inventory against a host's resources.
param(
    [int]$HostCores = 8,
    [int]$HostRamGb = 32,
    [string]$Inventory = (Join-Path $PSScriptRoot '..\vm-inventory.csv')
)
$vms = Import-Csv $Inventory
$vcpu = ($vms | Measure-Object vcpu -Sum).Sum
$ram  = ($vms | Measure-Object ram_gb -Sum).Sum
$disk = ($vms | Measure-Object disk_gb -Sum).Sum
Write-Host "VMs: $($vms.Count)  vCPU: $vcpu/$HostCores cores ($([math]::Round($vcpu/$HostCores,2)):1)"
Write-Host "RAM: $ram GB of $HostRamGb GB   Disk (thin): $disk GB"
if ($ram -gt $HostRamGb) { Write-Warning 'RAM overcommitted: stage VM power-on or add memory.' }
else { Write-Host 'RAM fits with headroom for the hypervisor.' }
