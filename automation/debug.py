from netmiko import ConnectHandler

device = {
    'device_type': 'cisco_ios_telnet',
    'host': '192.168.66.101',
    'username': 'admin',
    'password': 'cisco123',
}

conn = ConnectHandler(**device)

print("=== OSPF ===")
out = conn.send_command("show ip ospf neighbor")
print(repr(out))

print("\n=== MPLS ===")
out2 = conn.send_command("show mpls forwarding-table")
print(repr(out2))

print("\n=== BGP (from PE1) ===")
conn.disconnect()

device['host'] = '192.168.66.103'
conn2 = ConnectHandler(**device)
out3 = conn2.send_command("show bgp vpnv4 unicast all summary")
print(repr(out3[:500]))
conn2.disconnect()
