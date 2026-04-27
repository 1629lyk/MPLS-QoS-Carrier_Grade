# Carrier Network Simulation Lab

A carrier-grade MPLS L3VPN lab built in GNS3 using Cisco IOSv, simulating how ISPs deliver
private WAN services to enterprise customers over a shared backbone. Covers MPLS label switching,
BGP VPNv4 multi-tenant routing, 4-class QoS, and Python-based network automation.

---

## What This Lab Proves

- MPLS LDP label switching across a full-mesh P router core
- Complete VRF isolation - two enterprise customers share the same PE routers with zero route leakage
- MP-BGP VPNv4 carrying customer routes between PE routers using Route Distinguishers and Route Targets
- 4-class QoS policy enforcing voice, video, data, and best-effort traffic treatment at the PE edge
- Python automation validating network state across all six devices without manual CLI

---

## Topology

![Topology](./Topology.png)

| Node | Image | Role |
|---|---|---|
| P1, P2 | Cisco IOSv 15.9(3)M2 | MPLS core - label switching only |
| PE1, PE2 | Cisco IOSv 15.9(3)M2 | VRF, BGP VPNv4, QoS policy |
| CE-A | IOU L3 i86bi-linux-l3 | Customer A edge - AS 65001 |
| CE-B | IOU L3 i86bi-linux-l3 | Customer B edge - AS 65002 |
| Host-A, Host-B | Ubuntu Docker | End hosts for traffic testing |
| SW-MGMT | IOU L2 adventerprise | Management switch |

---

## Addressing Plan

### Loopbacks

| Router | Loopback0 |
|---|---|
| P1 | 1.1.1.1/32 |
| P2 | 2.2.2.2/32 |
| PE1 | 3.3.3.3/32 |
| PE2 | 4.4.4.4/32 |

### Core Links (P-to-P and P-to-PE)

| Link | Subnet | Left | Right |
|---|---|---|---|
| P1 ↔ P2 | 10.0.12.0/30 | 10.0.12.1 | 10.0.12.2 |
| P1 ↔ PE1 | 10.0.13.0/30 | 10.0.13.1 | 10.0.13.2 |
| P1 ↔ PE2 | 10.0.14.0/30 | 10.0.14.1 | 10.0.14.2 |
| P2 ↔ PE1 | 10.0.23.0/30 | 10.0.23.1 | 10.0.23.2 |
| P2 ↔ PE2 | 10.0.24.0/30 | 10.0.24.1 | 10.0.24.2 |

### PE-to-CE Links

| Link | Subnet | PE | CE |
|---|---|---|---|
| PE1 ↔ CE-A (VRF-A) | 10.1.1.0/30 | 10.1.1.1 | 10.1.1.2 |
| PE2 ↔ CE-A (VRF-A) | 10.1.2.0/30 | 10.1.2.1 | 10.1.2.2 |
| PE1 ↔ CE-B (VRF-B) | 10.2.1.0/30 | 10.2.1.1 | 10.2.1.2 |
| PE2 ↔ CE-B (VRF-B) | 10.2.2.0/30 | 10.2.2.1 | 10.2.2.2 |

### Customer Subnets

| Customer | VRF | Subnet | Host IP | Gateway |
|---|---|---|---|---|
| Customer A | VRF-A | 192.168.10.0/24 | 192.168.10.10 | 192.168.10.1 |
| Customer B | VRF-B | 192.168.20.0/24 | 192.168.20.10 | 192.168.20.1 |

### Management

| Node | IP |
|---|---|
| P1 | 192.168.66.101 |
| P2 | 192.168.66.102 |
| PE1 | 192.168.66.103 |
| PE2 | 192.168.66.104 |
| CE-A | 192.168.66.105 |
| CE-B | 192.168.66.106 |
| GNS3 VM | 192.168.66.130 |

### BGP ASNs

| Entity | ASN |
|---|---|
| Carrier backbone | 65000 |
| Customer A | 65001 |
| Customer B | 65002 |


### Hosts IP

#### Host-A
```bash
ip addr add 192.168.10.10/24 dev eth0
ip link set eth0 up
ip route add default via 192.168.10.1
```

#### Host-B
```bash
ip addr add 192.168.20.10/24 dev eth0
ip link set eth0 up
ip route add default via 192.168.20.1
```

---

## Build Phases

### Phase 1 - OSPF Backbone + MPLS LDP
OSPF area 0 across all P and PE routers. MPLS LDP enabled on all core-facing interfaces.
Loopbacks used as LDP router-IDs and BGP update sources.

Verification:
```
show ip ospf neighbor
show mpls ldp neighbor
show mpls forwarding-table
```

### Phase 2 - VRF Definitions + BGP VPNv4
VRF-A and VRF-B defined on PE1 and PE2 with Route Distinguishers and Route Targets.
MP-BGP VPNv4 session established between PE loopbacks.

Verification:
```
show ip route vrf VRF-A
show ip route vrf VRF-B
show bgp vpnv4 unicast all summary
```

### Phase 3 - CE eBGP + Host Reachability
CE-A and CE-B peer eBGP to both PE routers (dual-homed).
Customer subnets advertised into VRF routing tables.
VRF isolation verified - cross-customer ping fails.

Verification:
```
show ip bgp summary                    (on CE-A)
ping -c3 192.168.10.1                  (Host-A gateway)
ping -c3 192.168.20.10                 (must fail - isolation)
```

### Phase 4 - QoS 4-Class Policy
Class maps matching DSCP EF, AF41, AF21, and default.
WAN-EDGE-OUT policy with LLQ, CBWFQ, WRED, and fair-queue.
WAN-EDGE-IN policy re-marking traffic at the PE trust boundary.
Applied on PE Gi0/3 and Gi0/4 (CE-facing interfaces).

Verification:
```
show policy-map interface GigabitEthernet0/3 output
show policy-map interface GigabitEthernet0/4 output
```

### Phase 5 - Python Automation
Netmiko-based scripts connecting to all six devices.
Health check report covering OSPF, MPLS, BGP, QoS, and interface status.
VRF isolation validator confirming zero route leakage.
Config backup script saving running configs per device.

---

## Stack

| Category | Tool |
|---|---|
| Emulator | GNS3 on Windows 11 |
| Router image | Cisco IOSv 15.9(3)M2 (QEMU) |
| Switch image | IOU L2/L3 i86bi-linux |
| Automation | Python 3.8 · Netmiko 4.x |
| Host OS | Ubuntu Docker Guest |
| Hypervisor | VMware Workstation |

---
