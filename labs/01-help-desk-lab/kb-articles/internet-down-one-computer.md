# “Internet is down” on one computer

**Audience:** Help desk  
**Applies to:** Windows domain clients

## First checks
1. Confirm whether other users/devices are affected.
2. Run `ipconfig /all` and record the address, gateway, and DNS servers.
3. Ping the gateway by IP.
4. Ping a known internal server by IP, then by name.
5. Resolve an external name with `Resolve-DnsName`.

## Interpretation
- No valid IP address: investigate link, switch port/VLAN, and DHCP.
- Gateway fails: investigate local network configuration and segment.
- IP works but names fail: investigate DNS server settings and DNS service health.
- Internal access works but external access fails: investigate gateway/firewall/WAN.

## Resolution
Correct the single identified fault, renew the lease or restart the affected service as appropriate, and verify both an internal resource and an external website with the user.
