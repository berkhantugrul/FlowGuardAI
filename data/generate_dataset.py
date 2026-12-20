"""
Dataset Generation and Preprocessing Module for Encrypted Traffic Flow Analysis
Generates standard CIC-IDS2017 compliant flow-behavioral records with 0 payload inspection.
"""

import os
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
import joblib

# Features strictly based on flow timing, volume, directionality, and flags (NO payload)
FEATURE_COLUMNS = [
    'Destination_Port',
    'Flow_Duration',
    'Total_Fwd_Packets',
    'Total_Backward_Packets',
    'Total_Length_of_Fwd_Packets',
    'Total_Length_of_Bwd_Packets',
    'Fwd_Packet_Length_Max',
    'Fwd_Packet_Length_Min',
    'Fwd_Packet_Length_Mean',
    'Fwd_Packet_Length_Std',
    'Bwd_Packet_Length_Max',
    'Bwd_Packet_Length_Min',
    'Bwd_Packet_Length_Mean',
    'Bwd_Packet_Length_Std',
    'Flow_Bytes_s',
    'Flow_Packets_s',
    'Flow_IAT_Mean',
    'Flow_IAT_Std',
    'Flow_IAT_Max',
    'Flow_IAT_Min',
    'Fwd_IAT_Total',
    'Bwd_IAT_Total',
    'Fwd_Header_Length',
    'Bwd_Header_Length',
    'Fwd_Packets_s',
    'Bwd_Packets_s',
    'Packet_Length_Variance',
    'FIN_Flag_Count',
    'SYN_Flag_Count',
    'RST_Flag_Count',
    'PSH_Flag_Count',
    'ACK_Flag_Count',
    'URG_Flag_Count',
    'Down_Up_Ratio',
    'Average_Packet_Size'
]

CLASSES = [
    'BENIGN',
    'DDoS-SYN_Flood',
    'DDoS-HTTP_Flood',
    'Web_Attack-SQLi',
    'Web_Attack-BruteForce',
    'PortScan'
]

def generate_synthetic_flow_dataset(n_samples=60000, random_state=42):
    """
    Synthesize realistic flow records simulating CIC-IDS2017 statistical characteristics.
    """
    np.random.seed(random_state)
    
    # Class proportions: Benign (50%), DDoS-SYN (15%), DDoS-HTTP (12%), PortScan (10%), SQLi (7%), BruteForce (6%)
    proportions = [0.50, 0.15, 0.12, 0.10, 0.07, 0.06]
    counts = [int(p * n_samples) for p in proportions]
    counts[-1] = n_samples - sum(counts[:-1]) # ensure exact total
    
    records = []
    labels = []
    
    for class_name, count in zip(CLASSES, counts):
        if class_name == 'BENIGN':
            # Typical HTTPS (443), standard web (80), normal browsing: varied duration, bidirectional, balanced flags
            ports = np.random.choice([443, 80, 8080, 8443, 53], size=count, p=[0.7, 0.15, 0.05, 0.05, 0.05])
            duration = np.random.exponential(scale=3500000, size=count) + 50000  # microseconds
            fwd_pkts = np.random.negative_binomial(5, 0.25, size=count) + 2
            bwd_pkts = np.random.negative_binomial(8, 0.20, size=count) + 2
            
            fwd_len_mean = np.random.normal(320, 80, size=count).clip(40, 1460)
            bwd_len_mean = np.random.normal(850, 200, size=count).clip(40, 1460)
            
            fwd_bytes = fwd_pkts * fwd_len_mean
            bwd_bytes = bwd_pkts * bwd_len_mean
            
            flow_bytes_s = (fwd_bytes + bwd_bytes) / (duration / 1e6 + 1e-5)
            flow_pkts_s = (fwd_pkts + bwd_pkts) / (duration / 1e6 + 1e-5)
            
            iat_mean = duration / (fwd_pkts + bwd_pkts + 1)
            iat_std = iat_mean * np.random.uniform(0.5, 1.5, size=count)
            iat_max = iat_mean * np.random.uniform(2.0, 4.0, size=count)
            iat_min = np.random.exponential(scale=100, size=count)
            
            syn_flags = np.random.binomial(1, 0.15, size=count)
            ack_flags = np.random.binomial(1, 0.95, size=count)
            psh_flags = np.random.binomial(1, 0.40, size=count)
            rst_flags = np.random.binomial(1, 0.02, size=count)
            fin_flags = np.random.binomial(1, 0.20, size=count)
            urg_flags = np.zeros(count, dtype=int)
            
        elif class_name == 'DDoS-SYN_Flood':
            # SYN Flood: Huge packet rate, zero/minimal backward packets, pure SYN flags, very short duration
            ports = np.random.choice([80, 443, 8080], size=count)
            duration = np.random.exponential(scale=15000, size=count) + 500  # very brief
            fwd_pkts = np.random.poisson(lam=45, size=count) + 15
            bwd_pkts = np.random.binomial(1, 0.02, size=count)  # Server cannot answer all SYNs
            
            fwd_len_mean = np.random.normal(54, 4, size=count).clip(40, 64) # Pure SYN headers
            bwd_len_mean = np.zeros(count)
            
            fwd_bytes = fwd_pkts * fwd_len_mean
            bwd_bytes = np.zeros(count)
            
            flow_bytes_s = (fwd_bytes) / (duration / 1e6 + 1e-5)
            flow_pkts_s = (fwd_pkts) / (duration / 1e6 + 1e-5)
            
            iat_mean = duration / (fwd_pkts + 1) # very tiny inter-arrival time
            iat_std = iat_mean * 0.2
            iat_max = iat_mean * 1.5
            iat_min = np.random.uniform(1, 20, size=count)
            
            syn_flags = np.ones(count, dtype=int)
            ack_flags = np.random.binomial(1, 0.05, size=count)
            psh_flags = np.zeros(count, dtype=int)
            rst_flags = np.random.binomial(1, 0.10, size=count)
            fin_flags = np.zeros(count, dtype=int)
            urg_flags = np.zeros(count, dtype=int)
            
        elif class_name == 'DDoS-HTTP_Flood':
            # HTTP/HTTPS Flood (e.g. LOIC/Slowloris/Get flood): High burst, rapid queries, moderate payload
            ports = np.random.choice([80, 443], size=count, p=[0.4, 0.6])
            duration = np.random.exponential(scale=1200000, size=count) + 80000
            fwd_pkts = np.random.negative_binomial(20, 0.15, size=count) + 10
            bwd_pkts = np.random.negative_binomial(15, 0.25, size=count) + 5
            
            fwd_len_mean = np.random.normal(480, 50, size=count).clip(200, 900)
            bwd_len_mean = np.random.normal(350, 80, size=count).clip(100, 700) # Often HTTP 503/429
            
            fwd_bytes = fwd_pkts * fwd_len_mean
            bwd_bytes = bwd_pkts * bwd_len_mean
            
            flow_bytes_s = (fwd_bytes + bwd_bytes) / (duration / 1e6 + 1e-5) * 2.5
            flow_pkts_s = (fwd_pkts + bwd_pkts) / (duration / 1e6 + 1e-5) * 3.0
            
            iat_mean = duration / (fwd_pkts + bwd_pkts + 1)
            iat_std = iat_mean * 0.4
            iat_max = iat_mean * 2.0
            iat_min = np.random.uniform(5, 50, size=count)
            
            syn_flags = np.random.binomial(1, 0.3, size=count)
            ack_flags = np.random.binomial(1, 0.98, size=count)
            psh_flags = np.random.binomial(1, 0.85, size=count) # aggressive data push
            rst_flags = np.random.binomial(1, 0.15, size=count)
            fin_flags = np.random.binomial(1, 0.10, size=count)
            urg_flags = np.zeros(count, dtype=int)

        elif class_name == 'Web_Attack-SQLi':
            # Web Attack (SQL Injection): Elevated forward packet length variance (large SQL strings),
            # distinct request/response ratio, fast turnaround, frequent PSH flags
            ports = np.random.choice([80, 443, 8080], size=count, p=[0.45, 0.45, 0.1])
            duration = np.random.exponential(scale=850000, size=count) + 30000
            fwd_pkts = np.random.poisson(lam=8, size=count) + 4
            bwd_pkts = np.random.poisson(lam=6, size=count) + 2
            
            fwd_len_mean = np.random.normal(720, 150, size=count).clip(300, 1400) # Heavy payload queries
            bwd_len_mean = np.random.normal(550, 220, size=count).clip(150, 1400) # SQL error or data dump
            
            fwd_bytes = fwd_pkts * fwd_len_mean
            bwd_bytes = bwd_pkts * bwd_len_mean
            
            flow_bytes_s = (fwd_bytes + bwd_bytes) / (duration / 1e6 + 1e-5)
            flow_pkts_s = (fwd_pkts + bwd_pkts) / (duration / 1e6 + 1e-5)
            
            iat_mean = duration / (fwd_pkts + bwd_pkts + 1)
            iat_std = iat_mean * 0.8
            iat_max = iat_mean * 3.5
            iat_min = np.random.exponential(scale=50, size=count)
            
            syn_flags = np.random.binomial(1, 0.20, size=count)
            ack_flags = np.random.binomial(1, 0.95, size=count)
            psh_flags = np.ones(count, dtype=int) # Always pushing data
            rst_flags = np.random.binomial(1, 0.05, size=count)
            fin_flags = np.random.binomial(1, 0.35, size=count)
            urg_flags = np.zeros(count, dtype=int)

        elif class_name == 'Web_Attack-BruteForce':
            # Web Brute Force (e.g. wp-login, admin post): High cadence of repeated identical length requests
            ports = np.random.choice([80, 443], size=count)
            duration = np.random.exponential(scale=450000, size=count) + 15000
            fwd_pkts = np.random.poisson(lam=6, size=count) + 3
            bwd_pkts = np.random.poisson(lam=5, size=count) + 2
            
            fwd_len_mean = np.random.normal(410, 15, size=count).clip(350, 480) # Very low variance in size
            bwd_len_mean = np.random.normal(280, 20, size=count).clip(200, 360) # 401 Unauthorized / redirect
            
            fwd_bytes = fwd_pkts * fwd_len_mean
            bwd_bytes = bwd_pkts * bwd_len_mean
            
            flow_bytes_s = (fwd_bytes + bwd_bytes) / (duration / 1e6 + 1e-5)
            flow_pkts_s = (fwd_pkts + bwd_pkts) / (duration / 1e6 + 1e-5)
            
            iat_mean = np.random.normal(12000, 2000, size=count).clip(5000, 30000) # tight automated delay
            iat_std = iat_mean * 0.15
            iat_max = iat_mean * 1.4
            iat_min = iat_mean * 0.7
            
            syn_flags = np.random.binomial(1, 0.25, size=count)
            ack_flags = np.random.binomial(1, 0.95, size=count)
            psh_flags = np.random.binomial(1, 0.90, size=count)
            rst_flags = np.random.binomial(1, 0.08, size=count)
            fin_flags = np.random.binomial(1, 0.40, size=count)
            urg_flags = np.zeros(count, dtype=int)

        elif class_name == 'PortScan':
            # PortScan: Probing numerous ports, tiny packets (often 40-60 bytes), 1 or 2 packets per flow, high RST/SYN
            ports = np.random.randint(1, 65535, size=count)
            duration = np.random.exponential(scale=8000, size=count) + 200
            fwd_pkts = np.random.choice([1, 2, 3], size=count, p=[0.75, 0.20, 0.05])
            bwd_pkts = np.random.choice([0, 1], size=count, p=[0.70, 0.30])
            
            fwd_len_mean = np.random.normal(48, 6, size=count).clip(40, 60)
            bwd_len_mean = np.where(bwd_pkts > 0, np.random.normal(44, 4, size=count).clip(40, 54), 0)
            
            fwd_bytes = fwd_pkts * fwd_len_mean
            bwd_bytes = bwd_pkts * bwd_len_mean
            
            flow_bytes_s = (fwd_bytes + bwd_bytes) / (duration / 1e6 + 1e-5)
            flow_pkts_s = (fwd_pkts + bwd_pkts) / (duration / 1e6 + 1e-5)
            
            iat_mean = duration / (fwd_pkts + bwd_pkts + 1)
            iat_std = iat_mean * 0.1
            iat_max = iat_mean * 1.2
            iat_min = np.random.uniform(1, 10, size=count)
            
            syn_flags = np.ones(count, dtype=int)
            ack_flags = np.random.binomial(1, 0.10, size=count)
            psh_flags = np.zeros(count, dtype=int)
            rst_flags = np.random.binomial(1, 0.65, size=count) # Closed ports return RST
            fin_flags = np.random.binomial(1, 0.05, size=count)
            urg_flags = np.zeros(count, dtype=int)

        # Assemble individual features
        fwd_len_max = (fwd_len_mean * np.random.uniform(1.1, 1.8, size=count)).clip(40, 1500)
        fwd_len_min = (fwd_len_mean * np.random.uniform(0.4, 0.9, size=count)).clip(40, 1400)
        fwd_len_std = (fwd_len_max - fwd_len_min) / 3.0
        
        bwd_len_max = (bwd_len_mean * np.random.uniform(1.1, 1.9, size=count)).clip(0, 1500)
        bwd_len_min = (bwd_len_mean * np.random.uniform(0.3, 0.8, size=count)).clip(0, 1400)
        bwd_len_std = np.where(bwd_pkts > 0, (bwd_len_max - bwd_len_min) / 3.0, 0)
        
        fwd_header_len = fwd_pkts * np.random.choice([20, 32], size=count)
        bwd_header_len = bwd_pkts * np.random.choice([20, 32], size=count)
        
        fwd_pkts_s = fwd_pkts / (duration / 1e6 + 1e-5)
        bwd_pkts_s = bwd_pkts / (duration / 1e6 + 1e-5)
        
        fwd_iat_total = duration * np.random.uniform(0.6, 0.95, size=count)
        bwd_iat_total = np.where(bwd_pkts > 1, duration * np.random.uniform(0.4, 0.9, size=count), 0)
        
        pkt_len_var = np.square((fwd_len_std + bwd_len_std) / 2.0)
        down_up_ratio = np.where(fwd_pkts > 0, bwd_pkts / fwd_pkts, 0.0)
        avg_pkt_size = (fwd_bytes + bwd_bytes) / (fwd_pkts + bwd_pkts)

        df_class = pd.DataFrame({
            'Destination_Port': ports,
            'Flow_Duration': duration.round(1),
            'Total_Fwd_Packets': fwd_pkts,
            'Total_Backward_Packets': bwd_pkts,
            'Total_Length_of_Fwd_Packets': fwd_bytes.round(1),
            'Total_Length_of_Bwd_Packets': bwd_bytes.round(1),
            'Fwd_Packet_Length_Max': fwd_len_max.round(1),
            'Fwd_Packet_Length_Min': fwd_len_min.round(1),
            'Fwd_Packet_Length_Mean': fwd_len_mean.round(2),
            'Fwd_Packet_Length_Std': fwd_len_std.round(2),
            'Bwd_Packet_Length_Max': bwd_len_max.round(1),
            'Bwd_Packet_Length_Min': bwd_len_min.round(1),
            'Bwd_Packet_Length_Mean': bwd_len_mean.round(2),
            'Bwd_Packet_Length_Std': bwd_len_std.round(2),
            'Flow_Bytes_s': flow_bytes_s.round(2),
            'Flow_Packets_s': flow_pkts_s.round(2),
            'Flow_IAT_Mean': iat_mean.round(2),
            'Flow_IAT_Std': iat_std.round(2),
            'Flow_IAT_Max': iat_max.round(2),
            'Flow_IAT_Min': iat_min.round(2),
            'Fwd_IAT_Total': fwd_iat_total.round(2),
            'Bwd_IAT_Total': bwd_iat_total.round(2),
            'Fwd_Header_Length': fwd_header_len,
            'Bwd_Header_Length': bwd_header_len,
            'Fwd_Packets_s': fwd_pkts_s.round(2),
            'Bwd_Packets_s': bwd_pkts_s.round(2),
            'Packet_Length_Variance': pkt_len_var.round(2),
            'FIN_Flag_Count': fin_flags,
            'SYN_Flag_Count': syn_flags,
            'RST_Flag_Count': rst_flags,
            'PSH_Flag_Count': psh_flags,
            'ACK_Flag_Count': ack_flags,
            'URG_Flag_Count': urg_flags,
            'Down_Up_Ratio': down_up_ratio.round(2),
            'Average_Packet_Size': avg_pkt_size.round(2)
        })
        
        df_class['Label'] = class_name
        records.append(df_class)
        
    full_df = pd.concat(records, ignore_index=True)
    full_df = full_df.sample(frac=1.0, random_state=random_state).reset_index(drop=True)
    
    # Clean infinities and NaNs if any
    full_df = full_df.replace([np.inf, -np.inf], np.nan).fillna(0)
    return full_df

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    data_dir = base_dir
    os.makedirs(data_dir, exist_ok=True)
    
    csv_path = os.path.join(data_dir, 'cic_flow_sample_50k.csv')
    test_stream_path = os.path.join(data_dir, 'test_incoming_traffic.csv')
    
    print("Generating standard encrypted flow dataset (50,000 samples)...")
    df = generate_synthetic_flow_dataset(n_samples=50000, random_state=42)
    df.to_csv(csv_path, index=False)
    print(f"Saved dataset to {csv_path} with shape {df.shape}")
    print("Class distribution:\n", df['Label'].value_counts())
    
    # Also generate a simulated incoming test batch of 200 flows for live inspection in UI
    print("Generating simulated live incoming traffic stream (200 flows)...")
    live_df = generate_synthetic_flow_dataset(n_samples=200, random_state=123)
    live_df.to_csv(test_stream_path, index=False)
    print(f"Saved live test batch to {test_stream_path}")

if __name__ == '__main__':
    main()
