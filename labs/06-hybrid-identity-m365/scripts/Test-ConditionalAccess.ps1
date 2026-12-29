# Evaluates a sign-in scenario against the lab's Conditional Access intent.
# Mirrors conditional-access-matrix.csv; use it to predict policy outcomes
# before enforcing policies in a real tenant.
param(
    [switch]$LegacyAuth,
    [switch]$MfaCompleted,
    [switch]$CompliantDevice,
    [switch]$AdminPortal,
    [ValidateSet('none','low','medium','high')][string]$SignInRisk = 'none'
)
if ($LegacyAuth) { Write-Host 'BLOCK  CA02-Block-Legacy-Auth'; return }
if ($AdminPortal -and -not ($MfaCompleted -and $CompliantDevice)) {
    Write-Host 'CHALLENGE  CA04-Admin-Protection requires MFA + compliant device'; return
}
if ($SignInRisk -in 'medium','high') {
    Write-Host 'CHALLENGE  CA05-Risky-SignIn requires MFA + password change'; return
}
if (-not $CompliantDevice) { Write-Host 'BLOCK  CA03-Compliant-Device-M365'; return }
if (-not $MfaCompleted) { Write-Host 'CHALLENGE  CA01-Require-MFA'; return }
Write-Host 'ALLOW  All applicable policies satisfied'
