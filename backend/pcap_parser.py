"""
PCAP / PCAPNG Network Packet Parser
Extracts bidirectional 35-feature encrypted network flows from raw Wireshark/tcpdump capture files.
"""

import os
import numpy as np
import pandas as pd
from scapy.all import rdpcap, IP, IPv6, TCP, UDP

def parse_pcap_to_flows(pcap_path, max_packets=50000, flow_timeout=120.0):
    """
    Parses a .pcap or .pcapng file and reconstructs flow behavioral records.
    Returns:
        pd.DataFrame containing canonical flow features.
    """
    packets = rdpcap(pcap_path, count=max_packets)
    
    # Structure to hold packets grouped by bidirectional flow key
    # key: (min_ip, max_ip, min_port, max_port, proto)
    flows = {}
    
    for pkt in packets:
        if not (pkt.haslayer(IP) or pkt.haslayer(IPv6)):
            continue
            
        ip_layer = pkt[IP] if pkt.haslayer(IP) else pkt[IPv6]
        src_ip = ip_layer.src
        dst_ip = ip_layer.dst
        proto = ip_layer.proto if pkt.haslayer(IP) else ip_layer.nh
        
        sport = 0
        dport = 0
        flags = None
        hdr_len = len(ip_layer) - len(ip_layer.payload)
        
        if pkt.haslayer(TCP):
            sport = pkt[TCP].sport
            dport = pkt[TCP].dport
            flags = pkt[TCP].flags
            hdr_len += len(pkt[TCP]) - len(pkt[TCP].payload)
        elif pkt.haslayer(UDP):
            sport = pkt[UDP].sport
            dport = pkt[UDP].dport
            hdr_len += 8
        else:
            continue
            
        pkt_time = float(pkt.time)
        pkt_len = len(pkt)
        
        # Determine direction
        if (src_ip, sport) <= (dst_ip, dport):
            flow_key = (src_ip, dst_ip, sport, dport, proto)
            is_forward = True
        else:
            flow_key = (dst_ip, src_ip, dport, sport, proto)
            is_forward = False
            
        if flow_key not in flows:
            flows[flow_key] = {
                'dst_port': dport,
                'start_time': pkt_time,
                'last_time': pkt_time,
                'fwd_pkts': 0,
                'bwd_pkts': 0,
                'fwd_bytes': 0,
                'bwd_bytes': 0,
                'fwd_lens': [],
                'bwd_lens': [],
                'all_iats': [],
                'fwd_iats': [],
                'bwd_iats': [],
                'last_fwd_time': None,
                'last_bwd_time': None,
                'fwd_hdr_len': 0,
                'bwd_hdr_len': 0,
                'fin': 0, 'syn': 0, 'rst': 0, 'psh': 0, 'ack': 0, 'urg': 0
            }
            
        f = flows[flow_key]
        
        # Inter-arrival time
        iat = (pkt_time - f['last_time']) * 1e6 # microseconds
        f['all_iats'].append(max(iat, 0))
        f['last_time'] = pkt_time
        
        if is_forward:
            f['fwd_pkts'] += 1
            f['fwd_bytes'] += pkt_len
            f['fwd_lens'].append(pkt_len)
            f['fwd_hdr_len'] += hdr_len
            if f['last_fwd_time'] is not None:
                f['fwd_iats'].append(max((pkt_time - f['last_fwd_time']) * 1e6, 0))
            f['last_fwd_time'] = pkt_time
        else:
            f['bwd_pkts'] += 1
            f['bwd_bytes'] += pkt_len
            f['bwd_lens'].append(pkt_len)
            f['bwd_hdr_len'] += hdr_len
            if f['last_bwd_time'] is not None:
                f['bwd_iats'].append(max((pkt_time - f['last_bwd_time']) * 1e6, 0))
            f['last_bwd_time'] = pkt_time
            
        if flags is not None:
            if 'F' in str(flags): f['fin'] += 1
            if 'S' in str(flags): f['syn'] += 1
            if 'R' in str(flags): f['rst'] += 1
            if 'P' in str(flags): f['psh'] += 1
            if 'A' in str(flags): f['ack'] += 1
            if 'U' in str(flags): f['urg'] += 1

    # Convert flow stats to rows
    records = []
    for flow_key, f in flows.items():
        duration_us = max((f['last_time'] - f['start_time']) * 1e6, 1.0)
        duration_s = duration_us / 1e6
        
        tot_fwd = f['fwd_pkts']
        tot_bwd = f['bwd_pkts']
        tot_pkts = tot_fwd + tot_bwd
        tot_bytes = f['fwd_bytes'] + f['bwd_bytes']
        
        fwd_lens = f['fwd_lens'] if f['fwd_lens'] else [40]
        bwd_lens = f['bwd_lens'] if f['bwd_lens'] else [0]
        all_lens = fwd_lens + (bwd_lens if bwd_lens != [0] else [])
        
        iats = f['all_iats'][1:] if len(f['all_iats']) > 1 else [0.0]
        fwd_iats = f['fwd_iats'] if f['fwd_iats'] else [0.0]
        bwd_iats = f['bwd_iats'] if f['bwd_iats'] else [0.0]
        
        row = {
            'Destination_Port': int(f['dst_port']),
            'Flow_Duration': round(duration_us, 1),
            'Total_Fwd_Packets': tot_fwd,
            'Total_Backward_Packets': tot_bwd,
            'Total_Length_of_Fwd_Packets': round(f['fwd_bytes'], 1),
            'Total_Length_of_Bwd_Packets': round(f['bwd_bytes'], 1),
            'Fwd_Packet_Length_Max': float(np.max(fwd_lens)),
            'Fwd_Packet_Length_Min': float(np.min(fwd_lens)),
            'Fwd_Packet_Length_Mean': round(float(np.mean(fwd_lens)), 2),
            'Fwd_Packet_Length_Std': round(float(np.std(fwd_lens)), 2),
            'Bwd_Packet_Length_Max': float(np.max(bwd_lens)),
            'Bwd_Packet_Length_Min': float(np.min(bwd_lens)),
            'Bwd_Packet_Length_Mean': round(float(np.mean(bwd_lens)), 2),
            'Bwd_Packet_Length_Std': round(float(np.std(bwd_lens)), 2),
            'Flow_Bytes_s': round(tot_bytes / duration_s, 2),
            'Flow_Packets_s': round(tot_pkts / duration_s, 2),
            'Flow_IAT_Mean': round(float(np.mean(iats)), 2),
            'Flow_IAT_Std': round(float(np.std(iats)), 2),
            'Flow_IAT_Max': round(float(np.max(iats)), 2),
            'Flow_IAT_Min': round(float(np.min(iats)), 2),
            'Fwd_IAT_Total': round(float(np.sum(fwd_iats)), 2),
            'Bwd_IAT_Total': round(float(np.sum(bwd_iats)), 2),
            'Fwd_Header_Length': f['fwd_hdr_len'],
            'Bwd_Header_Length': f['bwd_hdr_len'],
            'Fwd_Packets_s': round(tot_fwd / duration_s, 2),
            'Bwd_Packets_s': round(tot_bwd / duration_s, 2),
            'Packet_Length_Variance': round(float(np.var(all_lens)), 2),
            'FIN_Flag_Count': f['fin'],
            'SYN_Flag_Count': f['syn'],
            'RST_Flag_Count': f['rst'],
            'PSH_Flag_Count': f['psh'],
            'ACK_Flag_Count': f['ack'],
            'URG_Flag_Count': f['urg'],
            'Down_Up_Ratio': round(tot_bwd / max(tot_fwd, 1), 2),
            'Average_Packet_Size': round(tot_bytes / max(tot_pkts, 1), 2)
        }
        records.append(row)
        
    df_result = pd.DataFrame(records)
    return df_result
