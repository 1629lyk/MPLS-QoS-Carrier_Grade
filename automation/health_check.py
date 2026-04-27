#!/usr/bin/env python3
from netmiko import ConnectHandler
from inventory import DEVICES, PE_DEVICES, P_DEVICES
from datetime import datetime
import re

SEP = "-" * 60

def get_output(device, command):
    try:
        params = {k: v for k, v in device.items() if k != 'name'}
        conn = ConnectHandler(**params)
        output = conn.send_command(command)
        conn.disconnect()
        return output
    except Exception as e:
        return f"ERROR: {e}"

def check_interfaces(device):
    output = get_output(device, "show ip interface brief")
    down = []
    for line in output.splitlines()[1:]:
        parts = line.split()
        if len(parts) >= 6 and "down" in parts[4].lower():
            down.append(parts[0])
    return down

def check_ospf(device):
    output = get_output(device, "show ip ospf neighbor")
    neighbors = []
    ip_pattern = re.compile(r'^\d+\.\d+\.\d+\.\d+$')
    for line in output.splitlines():
        parts = line.split()
        if len(parts) >= 6 and ip_pattern.match(parts[0]) and "FULL" in parts[2]:
            neighbor_id = parts[0]
            interface   = parts[-1]
            neighbors.append(f"{neighbor_id:<15} via {interface}")
    return neighbors

def check_mpls(device):
    output = get_output(device, "show mpls forwarding-table")
    count = 0
    for line in output.splitlines():
        parts = line.split()
        if parts and parts[0].isdigit():
            count += 1
    return count

def check_bgp(device):
    output = get_output(device, "show bgp vpnv4 unicast all summary")
    neighbors = []
    ip_pattern = re.compile(r'^\d+\.\d+\.\d+\.\d+$')
    for line in output.splitlines():
        parts = line.split()
        if len(parts) >= 10 and ip_pattern.match(parts[0]):
            neighbors.append({
                'neighbor': parts[0],
                'as':       parts[2],
                'uptime':   parts[8],
                'prefixes': parts[9],
            })
    return neighbors

def check_qos(device):
    results = []
    for intf in ['GigabitEthernet0/3', 'GigabitEthernet0/4']:
        output = get_output(device, f"show policy-map interface {intf} output")
        voice_pkts = "0"
        lines = output.splitlines()
        for i, line in enumerate(lines):
            if "Class-map: VOICE" in line:
                for j in range(i + 1, min(i + 5, len(lines))):
                    if "packets" in lines[j]:
                        parts = lines[j].split()
                        if len(parts) >= 1:
                            voice_pkts = parts[0]
                        break
        results.append(f"{intf}: VOICE pkts={voice_pkts}")
    return results

def main():
    print(f"\n{'='*60}")
    print(f"  CARRIER LAB HEALTH REPORT")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}\n")

    print("[ INTERFACE STATUS — ALL DEVICES ]")
    for device in DEVICES:
        down = check_interfaces(device)
        status = f"DOWN: {down}" if down else "All interfaces UP"
        print(f"  {device['name']:<8} {status}")

    print(f"\n{SEP}")
    print("[ OSPF NEIGHBORS — P AND PE ROUTERS ]")
    for device in P_DEVICES + PE_DEVICES:
        neighbors = check_ospf(device)
        print(f"\n  {device['name']}:")
        for n in neighbors:
            print(f"    FULL  {n}")

    print(f"\n{SEP}")
    print("[ MPLS FORWARDING TABLE — P ROUTERS ]")
    for device in P_DEVICES:
        count = check_mpls(device)
        print(f"  {device['name']:<8} {count} label entries")

    print(f"\n{SEP}")
    print("[ BGP VPNv4 SUMMARY — PE ROUTERS ]")
    for device in PE_DEVICES:
        neighbors = check_bgp(device)
        print(f"\n  {device['name']}:")
        for n in neighbors:
            print(f"    Neighbor {n['neighbor']:<18} AS {n['as']:<8} "
                  f"Uptime {n['uptime']:<12} Prefixes {n['prefixes']}")

    print(f"\n{SEP}")
    print("[ QoS POLICY COUNTERS — PE ROUTERS ]")
    for device in PE_DEVICES:
        results = check_qos(device)
        print(f"\n  {device['name']}:")
        for r in results:
            print(f"    {r}")

    print(f"\n{'='*60}")
    print("  END OF REPORT")
    print(f"{'='*60}\n")

if __name__ == "__main__":
    main()
