#!/usr/bin/env python3
from netmiko import ConnectHandler
from inventory import PE_DEVICES

def verify_vrf(device):
    params = {k: v for k, v in device.items() if k != 'name'}
    conn = ConnectHandler(**params)

    vrf_a = conn.send_command("show ip route vrf VRF-A")
    vrf_b = conn.send_command("show ip route vrf VRF-B")

    a_routes = [l.strip() for l in vrf_a.splitlines() if l.strip().startswith("B")]
    b_routes = [l.strip() for l in vrf_b.splitlines() if l.strip().startswith("B")]

    a_leak = any("192.168.20" in r for r in a_routes)
    b_leak = any("192.168.10" in r for r in b_routes)

    conn.disconnect()
    return {
        'vrf_a_bgp_routes': len(a_routes),
        'vrf_b_bgp_routes': len(b_routes),
        'vrf_a_leaks_customer_b': a_leak,
        'vrf_b_leaks_customer_a': b_leak,
    }

print("\n[ VRF ISOLATION VERIFICATION ]\n")
for device in PE_DEVICES:
    result = verify_vrf(device)
    print(f"  {device['name']}:")
    print(f"    VRF-A BGP routes          : {result['vrf_a_bgp_routes']}")
    print(f"    VRF-B BGP routes          : {result['vrf_b_bgp_routes']}")
    print(f"    VRF-A leaks Cust-B routes : {'FAIL' if result['vrf_a_leaks_customer_b'] else 'PASS'}")
    print(f"    VRF-B leaks Cust-A routes : {'FAIL' if result['vrf_b_leaks_customer_a'] else 'PASS'}")
    print()
