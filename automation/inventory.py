DEVICES = [
    {'name': 'P1',   'device_type': 'cisco_ios_telnet', 'host': '192.168.66.101', 'username': 'admin', 'password': 'cisco123'},
    {'name': 'P2',   'device_type': 'cisco_ios_telnet', 'host': '192.168.66.102', 'username': 'admin', 'password': 'cisco123'},
    {'name': 'PE1',  'device_type': 'cisco_ios_telnet', 'host': '192.168.66.103', 'username': 'admin', 'password': 'cisco123'},
    {'name': 'PE2',  'device_type': 'cisco_ios_telnet', 'host': '192.168.66.104', 'username': 'admin', 'password': 'cisco123'},
    {'name': 'CE-A', 'device_type': 'cisco_ios_telnet', 'host': '192.168.66.105', 'username': 'admin', 'password': 'cisco123'},
    {'name': 'CE-B', 'device_type': 'cisco_ios_telnet', 'host': '192.168.66.106', 'username': 'admin', 'password': 'cisco123'},
]
PE_DEVICES = [d for d in DEVICES if d['name'] in ('PE1', 'PE2')]
P_DEVICES  = [d for d in DEVICES if d['name'] in ('P1', 'P2')]
