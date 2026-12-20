"""
Generate a realistic sample PCAP capture file with Scapy
for testing universal Wireshark file uploads.
"""

import os
from scapy.all import wrpcap, Ether, IP, TCP, Raw

def create_sample_pcap(output_path):
    packets = []
    
    # 1. Normal HTTPS handshake & TLS stream (IP 192.168.1.10 -> 104.21.5.2:443)
    t = 1700000000.0
    mac_src = "00:11:22:33:44:55"
    mac_dst = "66:77:88:99:aa:bb"
    
    # SYN
    p1 = Ether(src=mac_src, dst=mac_dst)/IP(src="192.168.1.10", dst="104.21.5.2")/TCP(sport=51234, dport=443, flags="S", seq=1000)
    p1.time = t
    packets.append(p1)
    
    # SYN-ACK
    p2 = Ether(src=mac_dst, dst=mac_src)/IP(src="104.21.5.2", dst="192.168.1.10")/TCP(sport=443, dport=51234, flags="SA", seq=2000, ack=1001)
    p2.time = t + 0.015
    packets.append(p2)
    
    # ACK
    p3 = Ether(src=mac_src, dst=mac_dst)/IP(src="192.168.1.10", dst="104.21.5.2")/TCP(sport=51234, dport=443, flags="A", seq=1001, ack=2001)
    p3.time = t + 0.020
    packets.append(p3)
    
    # TLS Client Hello / Application Data (PSH-ACK)
    p4 = Ether(src=mac_src, dst=mac_dst)/IP(src="192.168.1.10", dst="104.21.5.2")/TCP(sport=51234, dport=443, flags="PA", seq=1001, ack=2001)/Raw(load=b"X"*517)
    p4.time = t + 0.025
    packets.append(p4)
    
    # TLS Server Data (PSH-ACK)
    p5 = Ether(src=mac_dst, dst=mac_src)/IP(src="104.21.5.2", dst="192.168.1.10")/TCP(sport=443, dport=51234, flags="PA", seq=2001, ack=1518)/Raw(load=b"Y"*1420)
    p5.time = t + 0.040
    packets.append(p5)
    
    # 2. Simulated DDoS SYN flood (IP 45.33.32.1 -> 192.168.1.100:80)
    t_syn = t + 0.100
    for i in range(25):
        p_syn = Ether(src=mac_src, dst=mac_dst)/IP(src="45.33.32.1", dst="192.168.1.100")/TCP(sport=40000+i, dport=80, flags="S", seq=3000+i)
        p_syn.time = t_syn + (i * 0.0005)
        packets.append(p_syn)
        
    wrpcap(output_path, packets)
    print(f"Sample PCAP successfully written to {output_path} with {len(packets)} packets.")

if __name__ == '__main__':
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    target = os.path.join(base_dir, 'data', 'sample_capture.pcap')
    create_sample_pcap(target)
