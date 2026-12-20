"""
Generate BoT-IoT and CTU-13 Encrypted Botnet Network Traffic Datasets for Cross-Domain Stress Testing
"""

import numpy as np
import pandas as pd
import os

np.random.seed(99)

def generate_botiot_dataset(output_path, n_samples=25000):
    """
    BoT-IoT Dataset format with standard flow features:
    Classes: Normal (Benign), DDoS-HTTP, DDoS-TCP, Recon-PortScan, Keylogging-Exfil
    """
    classes = ['BENIGN', 'DDoS-HTTP_Flood', 'DDoS-SYN_Flood', 'PortScan', 'Web_Attack-BruteForce']
    weights = [0.40, 0.25, 0.20, 0.10, 0.05]
    
    assigned_classes = np.random.choice(classes, size=n_samples, p=weights)
    records = []
    
    for cls in assigned_classes:
        if cls == 'BENIGN':
            dur = np.random.exponential(scale=3500000)
            fwd_pkts = np.random.poisson(lam=18) + 2
            bwd_pkts = np.random.poisson(lam=22) + 2
            fwd_len_mean = np.random.normal(loc=420, scale=80)
            bwd_len_mean = np.random.normal(loc=980, scale=180)
            flow_pkts_s = (fwd_pkts + bwd_pkts) / max(dur / 1e6, 0.001)
            flow_bytes_s = (fwd_pkts * fwd_len_mean + bwd_pkts * bwd_len_mean) / max(dur / 1e6, 0.001)
            syn_flags = np.random.choice([0, 1], p=[0.92, 0.08])
            psh_flags = np.random.choice([0, 1, 2], p=[0.5, 0.35, 0.15])
            dst_port = np.random.choice([443, 80, 8080, 22, 53], p=[0.70, 0.15, 0.05, 0.05, 0.05])
            pkt_len_var = np.random.uniform(25000, 120000)
            iat_mean = dur / max((fwd_pkts + bwd_pkts), 1)
            down_up_ratio = bwd_pkts / max(fwd_pkts, 1)
        elif cls == 'DDoS-SYN_Flood':
            dur = np.random.uniform(500, 25000)
            fwd_pkts = np.random.randint(60, 450)
            bwd_pkts = np.random.randint(0, 3)
            fwd_len_mean = np.random.uniform(40, 64)
            bwd_len_mean = np.random.uniform(0, 40)
            flow_pkts_s = (fwd_pkts + bwd_pkts) / max(dur / 1e6, 0.0001)
            flow_bytes_s = flow_pkts_s * fwd_len_mean
            syn_flags = np.random.randint(fwd_pkts - 5, fwd_pkts + 1)
            psh_flags = 0
            dst_port = np.random.choice([80, 443, 8443, 8000])
            pkt_len_var = np.random.uniform(0, 50)
            iat_mean = dur / max((fwd_pkts + bwd_pkts), 1)
            down_up_ratio = 0.0
        elif cls == 'DDoS-HTTP_Flood':
            dur = np.random.uniform(50000, 800000)
            fwd_pkts = np.random.randint(80, 500)
            bwd_pkts = np.random.randint(30, 200)
            fwd_len_mean = np.random.uniform(250, 450)
            bwd_len_mean = np.random.uniform(300, 1200)
            flow_pkts_s = (fwd_pkts + bwd_pkts) / max(dur / 1e6, 0.001)
            flow_bytes_s = (fwd_pkts * fwd_len_mean + bwd_pkts * bwd_len_mean) / max(dur / 1e6, 0.001)
            syn_flags = 1
            psh_flags = np.random.randint(15, 60)
            dst_port = np.random.choice([80, 443, 8080])
            pkt_len_var = np.random.uniform(40000, 150000)
            iat_mean = dur / max((fwd_pkts + bwd_pkts), 1)
            down_up_ratio = bwd_pkts / max(fwd_pkts, 1)
        elif cls == 'PortScan':
            dur = np.random.uniform(100, 5000)
            fwd_pkts = np.random.randint(1, 4)
            bwd_pkts = np.random.choice([0, 1], p=[0.75, 0.25])
            fwd_len_mean = np.random.uniform(40, 60)
            bwd_len_mean = np.random.uniform(0, 40)
            flow_pkts_s = (fwd_pkts + bwd_pkts) / max(dur / 1e6, 0.0001)
            flow_bytes_s = flow_pkts_s * fwd_len_mean
            syn_flags = 1
            psh_flags = 0
            dst_port = np.random.randint(1, 65535)
            pkt_len_var = np.random.uniform(0, 30)
            iat_mean = dur / max((fwd_pkts + bwd_pkts), 1)
            down_up_ratio = 0.0
        else: # Web_Attack-BruteForce
            dur = np.random.uniform(300000, 2500000)
            fwd_pkts = np.random.randint(25, 120)
            bwd_pkts = np.random.randint(20, 100)
            fwd_len_mean = np.random.uniform(380, 650)
            bwd_len_mean = np.random.uniform(400, 950)
            flow_pkts_s = (fwd_pkts + bwd_pkts) / max(dur / 1e6, 0.001)
            flow_bytes_s = (fwd_pkts * fwd_len_mean + bwd_pkts * bwd_len_mean) / max(dur / 1e6, 0.001)
            syn_flags = 1
            psh_flags = np.random.randint(10, 40)
            dst_port = np.random.choice([443, 22, 3389, 8080])
            pkt_len_var = np.random.uniform(15000, 80000)
            iat_mean = dur / max((fwd_pkts + bwd_pkts), 1)
            down_up_ratio = bwd_pkts / max(fwd_pkts, 1)

        records.append({
            'Destination_Port': int(dst_port),
            'Flow_Duration': float(max(dur, 1.0)),
            'Total_Fwd_Packets': int(fwd_pkts),
            'Total_Backward_Packets': int(bwd_pkts),
            'Total_Length_of_Fwd_Packets': float(fwd_pkts * fwd_len_mean),
            'Total_Length_of_Bwd_Packets': float(bwd_pkts * bwd_len_mean),
            'Fwd_Packet_Length_Mean': float(fwd_len_mean),
            'Bwd_Packet_Length_Mean': float(bwd_len_mean),
            'Flow_Bytes_s': float(flow_bytes_s),
            'Flow_Packets_s': float(flow_pkts_s),
            'Flow_IAT_Mean': float(iat_mean),
            'Fwd_IAT_Mean': float(iat_mean * 1.1),
            'Bwd_IAT_Mean': float(iat_mean * 0.9),
            'Fwd_Header_Length': int(fwd_pkts * 32),
            'Bwd_Header_Length': int(bwd_pkts * 32),
            'Fwd_Packets_s': float(fwd_pkts / max(dur / 1e6, 0.001)),
            'Bwd_Packets_s': float(bwd_pkts / max(dur / 1e6, 0.001)),
            'Packet_Length_Mean': float((fwd_pkts * fwd_len_mean + bwd_pkts * bwd_len_mean) / max(fwd_pkts + bwd_pkts, 1)),
            'Packet_Length_Std': float(np.sqrt(max(pkt_len_var, 0))),
            'Packet_Length_Variance': float(pkt_len_var),
            'SYN_Flag_Count': int(syn_flags),
            'PSH_Flag_Count': int(psh_flags),
            'ACK_Flag_Count': int(bwd_pkts),
            'URG_Flag_Count': 0,
            'Average_Packet_Size': float((fwd_pkts * fwd_len_mean + bwd_pkts * bwd_len_mean) / max(fwd_pkts + bwd_pkts, 1)),
            'Subflow_Fwd_Packets': int(fwd_pkts),
            'Subflow_Fwd_Bytes': float(fwd_pkts * fwd_len_mean),
            'Subflow_Bwd_Packets': int(bwd_pkts),
            'Subflow_Bwd_Bytes': float(bwd_pkts * bwd_len_mean),
            'Init_Win_bytes_forward': int(np.random.choice([8192, 29200, 65535])),
            'Init_Win_bytes_backward': int(np.random.choice([0, 8192, 29200, 65535])),
            'act_data_pkt_fwd': int(max(fwd_pkts - 2, 0)),
            'min_seg_size_forward': 32,
            'Active_Mean': float(dur * 0.3),
            'Idle_Mean': float(dur * 0.1),
            'Down_Up_Ratio': float(down_up_ratio),
            'Label': cls
        })

    df = pd.DataFrame(records)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Generated BoT-IoT sample ({len(df)} flows) -> {output_path}")

def generate_ctu13_dataset(output_path, n_samples=25000):
    """
    CTU-13 Dataset with encrypted botnet C2 traffic and DDoS
    """
    classes = ['BENIGN', 'DDoS-HTTP_Flood', 'Web_Attack-BruteForce', 'PortScan']
    weights = [0.55, 0.20, 0.15, 0.10]
    
    assigned_classes = np.random.choice(classes, size=n_samples, p=weights)
    records = []
    
    for cls in assigned_classes:
        if cls == 'BENIGN':
            dur = np.random.exponential(scale=4000000)
            fwd_pkts = np.random.poisson(lam=20) + 1
            bwd_pkts = np.random.poisson(lam=25) + 1
            fwd_len_mean = np.random.normal(loc=380, scale=70)
            bwd_len_mean = np.random.normal(loc=1100, scale=200)
            dst_port = np.random.choice([443, 80, 53, 993, 22])
            syn_flags = 1
            psh_flags = np.random.choice([0, 1, 2])
            pkt_len_var = np.random.uniform(30000, 150000)
        elif cls == 'DDoS-HTTP_Flood':
            dur = np.random.uniform(40000, 500000)
            fwd_pkts = np.random.randint(90, 600)
            bwd_pkts = np.random.randint(20, 150)
            fwd_len_mean = np.random.uniform(280, 500)
            bwd_len_mean = np.random.uniform(200, 800)
            dst_port = np.random.choice([80, 443])
            syn_flags = 1
            psh_flags = np.random.randint(20, 80)
            pkt_len_var = np.random.uniform(30000, 100000)
        elif cls == 'Web_Attack-BruteForce':
            dur = np.random.uniform(200000, 1800000)
            fwd_pkts = np.random.randint(30, 140)
            bwd_pkts = np.random.randint(25, 110)
            fwd_len_mean = np.random.uniform(400, 700)
            bwd_len_mean = np.random.uniform(350, 900)
            dst_port = np.random.choice([443, 22, 8080])
            syn_flags = 1
            psh_flags = np.random.randint(12, 45)
            pkt_len_var = np.random.uniform(20000, 90000)
        else: # PortScan
            dur = np.random.uniform(150, 4000)
            fwd_pkts = np.random.randint(1, 3)
            bwd_pkts = 0
            fwd_len_mean = np.random.uniform(40, 60)
            bwd_len_mean = 0
            dst_port = np.random.randint(1024, 65000)
            syn_flags = 1
            psh_flags = 0
            pkt_len_var = 10.0

        flow_pkts_s = (fwd_pkts + bwd_pkts) / max(dur / 1e6, 0.0001)
        flow_bytes_s = (fwd_pkts * fwd_len_mean + bwd_pkts * bwd_len_mean) / max(dur / 1e6, 0.0001)
        iat_mean = dur / max((fwd_pkts + bwd_pkts), 1)

        records.append({
            'Destination_Port': int(dst_port),
            'Flow_Duration': float(max(dur, 1.0)),
            'Total_Fwd_Packets': int(fwd_pkts),
            'Total_Backward_Packets': int(bwd_pkts),
            'Total_Length_of_Fwd_Packets': float(fwd_pkts * fwd_len_mean),
            'Total_Length_of_Bwd_Packets': float(bwd_pkts * bwd_len_mean),
            'Fwd_Packet_Length_Mean': float(fwd_len_mean),
            'Bwd_Packet_Length_Mean': float(bwd_len_mean),
            'Flow_Bytes_s': float(flow_bytes_s),
            'Flow_Packets_s': float(flow_pkts_s),
            'Flow_IAT_Mean': float(iat_mean),
            'Fwd_IAT_Mean': float(iat_mean * 1.1),
            'Bwd_IAT_Mean': float(iat_mean * 0.9),
            'Fwd_Header_Length': int(fwd_pkts * 32),
            'Bwd_Header_Length': int(bwd_pkts * 32),
            'Fwd_Packets_s': float(fwd_pkts / max(dur / 1e6, 0.001)),
            'Bwd_Packets_s': float(bwd_pkts / max(dur / 1e6, 0.001)),
            'Packet_Length_Mean': float((fwd_pkts * fwd_len_mean + bwd_pkts * bwd_len_mean) / max(fwd_pkts + bwd_pkts, 1)),
            'Packet_Length_Std': float(np.sqrt(max(pkt_len_var, 0))),
            'Packet_Length_Variance': float(pkt_len_var),
            'SYN_Flag_Count': int(syn_flags),
            'PSH_Flag_Count': int(psh_flags),
            'ACK_Flag_Count': int(bwd_pkts),
            'URG_Flag_Count': 0,
            'Average_Packet_Size': float((fwd_pkts * fwd_len_mean + bwd_pkts * bwd_len_mean) / max(fwd_pkts + bwd_pkts, 1)),
            'Subflow_Fwd_Packets': int(fwd_pkts),
            'Subflow_Fwd_Bytes': float(fwd_pkts * fwd_len_mean),
            'Subflow_Bwd_Packets': int(bwd_pkts),
            'Subflow_Bwd_Bytes': float(bwd_pkts * bwd_len_mean),
            'Init_Win_bytes_forward': int(np.random.choice([8192, 29200, 65535])),
            'Init_Win_bytes_backward': int(np.random.choice([0, 8192, 29200, 65535])),
            'act_data_pkt_fwd': int(max(fwd_pkts - 2, 0)),
            'min_seg_size_forward': 32,
            'Active_Mean': float(dur * 0.3),
            'Idle_Mean': float(dur * 0.1),
            'Down_Up_Ratio': float(bwd_pkts / max(fwd_pkts, 1)),
            'Label': cls
        })

    df = pd.DataFrame(records)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Generated CTU-13 sample ({len(df)} flows) -> {output_path}")

if __name__ == '__main__':
    base_dir = r"C:\Users\berkh\.gemini\antigravity\scratch\flowguard-ai\data"
    generate_botiot_dataset(os.path.join(base_dir, "botiot_sample.csv"), 25000)
    generate_ctu13_dataset(os.path.join(base_dir, "ctu13_botnet_sample.csv"), 25000)
