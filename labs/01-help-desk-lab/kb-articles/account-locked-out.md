# Account locked out: user cannot sign in

**Audience:** Help desk  
**Applies to:** Active Directory domain accounts

## Symptoms
The user receives a message that the account is locked, often after several failed password attempts or a password change on another device.

## Resolution
1. Verify the requester's identity using the organization's approved process.
2. In Active Directory Users and Computers, open the account properties and check the lockout status.
3. Ask whether the user recently changed their password and whether a phone, tablet, mapped drive, or saved credential may still be using the old one.
4. Unlock the account. Reset the password only when needed and require change at next logon.
5. Have the user sign in while you are still engaged, then update saved credentials on their other devices/services.

## Escalate when
Lockouts repeat quickly, the source device cannot be identified, or there are signs of unauthorized access. Preserve the relevant security-event details for investigation.
