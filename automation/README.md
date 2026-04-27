# Automation

Python scripts using Netmiko to connect to all six lab devices via Telnet,
collect structured state data, and validate network health programmatically.
No manual CLI required after initial lab setup.

---

## Requirements

```
pip install netmiko
```

Python 3.8 or higher. All scripts tested on Windows 11 and Ubuntu 20.04.

---

## Device Inventory

`inventory.py` defines all devices and connection parameters. Update IPs here
if management addresses change.

```python
DEVICES     # all six devices
PE_DEVICES  # PE1 and PE2 only
P_DEVICES   # P1 and P2 only
```

Management subnet: `192.168.66.0/24`
Transport: Telnet (IOSv image does not include crypto subsystem)

---

## Scripts

### health_check.py

Connects to all devices and produces a structured health report covering:

- Interface status - flags any interface in down state
- OSPF neighbors - lists all FULL adjacencies per router with interface
- MPLS forwarding table - counts label entries on P routers
- BGP VPNv4 summary - neighbor state, uptime, and prefix count per PE
- QoS counters - VOICE class packet count on PE CE-facing interfaces

Usage:
```
python health_check.py
```

Expected output when lab is healthy:
```
============================================================
  CARRIER LAB HEALTH REPORT
  2026-04-27 20:00:00
============================================================
[ INTERFACE STATUS - ALL DEVICES ]
  P1       All interfaces UP
  P2       All interfaces UP
  PE1      All interfaces UP
  PE2      All interfaces UP
  CE-A     All interfaces UP
  CE-B     All interfaces UP
------------------------------------------------------------
[ OSPF NEIGHBORS - P AND PE ROUTERS ]
  P1:
    FULL  4.4.4.4         via GigabitEthernet0/3
    FULL  3.3.3.3         via GigabitEthernet0/2
    FULL  2.2.2.2         via GigabitEthernet0/1
  ...
------------------------------------------------------------
[ MPLS FORWARDING TABLE - P ROUTERS ]
  P1       5 label entries
  P2       5 label entries
------------------------------------------------------------
[ BGP VPNv4 SUMMARY - PE ROUTERS ]
  PE1:
    Neighbor 4.4.4.4     AS 65000  Uptime 00:17:42  Prefixes 6
    Neighbor 10.1.1.2    AS 65001  Uptime 00:18:43  Prefixes 2
    Neighbor 10.2.1.2    AS 65002  Uptime 00:18:34  Prefixes 2
  ...
```

---

### vrf_verify.py

Connects to PE1 and PE2, pulls VRF routing tables, and checks for route leakage
between Customer A and Customer B.

Usage:
```
python vrf_verify.py
```

Expected output:
```
[ VRF ISOLATION VERIFICATION ]

  PE1:
    VRF-A BGP routes          : 3
    VRF-B BGP routes          : 3
    VRF-A leaks Cust-B routes : PASS
    VRF-B leaks Cust-A routes : PASS

  PE2:
    VRF-A BGP routes          : 3
    VRF-B BGP routes          : 3
    VRF-A leaks Cust-B routes : PASS
    VRF-B leaks Cust-A routes : PASS
```

A `FAIL` result means a customer route has leaked into the wrong VRF -
investigate RT import/export config on the affected PE.

---

### save_configs.py

Pulls `show running-config` from all six devices and saves to `../configs/<device>/running-config.txt`.
Strips prompt and command echo. Captures from the first `version` or `!` line onward.

Usage:
```
python save_configs.py
```

Run this after any config change to keep the configs directory current.
Commit the configs directory to Git after running.

---

## Troubleshooting

**OSError: No route to host**
Management interface is unreachable. Check:
- All nodes are running in GNS3
- Cloud node is bound to the correct host interface (eth0 / VMnet1)
- tap0 or eth0 promiscuous mode is enabled on the GNS3 VM

**OSPF/BGP sections empty in health report**
Parser expects `login local` on VTY lines so Netmiko lands at privilege 15 prompt.
Verify with `show run | include login` - must show `login local` not `login`.

**ValueError: Failed to enter enable mode**
Remove `secret` key from device dict and remove `conn.enable()` calls.
Router is configured with `username admin privilege 15` - no enable password needed.

**Config saved as 2 lines / shows % Invalid input**
Router VTY is using `login` with plain password, dropping session to user exec.
Fix: `line vty 0 4 / login local` on all routers.
