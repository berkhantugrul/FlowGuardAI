"""
Multi-Dataset Generator & Evaluator
Simulates and evaluates models across multiple benchmark standards:
1. CIC-IDS2017 (Standard Web & DDoS attacks)
2. UNSW-NB15 (High-entropy multi-vector web attacks & reconnaissance)
3. CIC-DDoS2019 (Volumetric reflection & protocol floods)
"""

import os
import sys
import json
import numpy as np
import pandas as pd
import joblib

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(BASE_DIR)
sys.path.append(os.path.join(BASE_DIR, 'models'))

import flowguard_net
sys.modules['flowguard_net'] = flowguard_net
from backend.universal_mapper import CANONICAL_FEATURES

def generate_unsw_nb15_simulation(n_samples=25000, random_state=101):
    """Generates flow dataset conforming to UNSW-NB15 statistical properties"""
    np.random.seed(random_state)
    classes = ['BENIGN', 'Web_Attack-SQLi', 'Web_Attack-BruteForce', 'PortScan']
    proportions = [0.60, 0.15, 0.15, 0.10]
    counts = [int(p * n_samples) for p in proportions]
    counts[-1] = n_samples - sum(counts[:-1])
    
    rows = []
    for cls, count in zip(classes, counts):
        if cls == 'BENIGN':
            ports = np.random.choice([443, 80, 8443, 53, 22], size=count)
            dur = np.random.exponential(scale=2000000, size=count) + 20000
            fwd_p = np.random.poisson(8, size=count) + 2
            bwd_p = np.random.poisson(10, size=count) + 2
            fwd_b = fwd_p * np.random.normal(350, 50, size=count).clip(40, 1400)
            bwd_b = bwd_p * np.random.normal(700, 100, size=count).clip(40, 1400)
            syn = np.random.binomial(1, 0.1, size=count)
            psh = np.random.binomial(1, 0.4, size=count)
        elif cls == 'Web_Attack-SQLi':
            ports = np.random.choice([80, 443, 8080], size=count)
            dur = np.random.exponential(scale=600000, size=count) + 15000
            fwd_p = np.random.poisson(12, size=count) + 4
            bwd_p = np.random.poisson(8, size=count) + 3
            fwd_b = fwd_p * np.random.normal(820, 120, size=count).clip(300, 1400)
            bwd_b = bwd_p * np.random.normal(450, 180, size=count).clip(100, 1400)
            syn = np.random.binomial(1, 0.15, size=count)
            psh = np.ones(count, dtype=int)
        elif cls == 'Web_Attack-BruteForce':
            ports = np.random.choice([80, 443, 22], size=count)
            dur = np.random.exponential(scale=350000, size=count) + 10000
            fwd_p = np.random.poisson(6, size=count) + 3
            bwd_p = np.random.poisson(5, size=count) + 2
            fwd_b = fwd_p * np.random.normal(390, 10, size=count).clip(350, 420)
            bwd_b = bwd_p * np.random.normal(260, 15, size=count).clip(200, 320)
            syn = np.random.binomial(1, 0.2, size=count)
            psh = np.random.binomial(1, 0.85, size=count)
        else: # PortScan
            ports = np.random.randint(1, 65535, size=count)
            dur = np.random.exponential(scale=5000, size=count) + 100
            fwd_p = np.random.choice([1, 2], size=count)
            bwd_p = np.random.choice([0, 1], size=count, p=[0.8, 0.2])
            fwd_b = fwd_p * 48.0
            bwd_b = bwd_p * 44.0
            syn = np.ones(count, dtype=int)
            psh = np.zeros(count, dtype=int)
            
        dur_s = dur / 1e6 + 1e-5
        df_c = pd.DataFrame({
            'Destination_Port': ports,
            'Flow_Duration': dur,
            'Total_Fwd_Packets': fwd_p,
            'Total_Backward_Packets': bwd_p,
            'Total_Length_of_Fwd_Packets': fwd_b,
            'Total_Length_of_Bwd_Packets': bwd_b,
            'Fwd_Packet_Length_Max': (fwd_b / fwd_p * 1.4).clip(40, 1500),
            'Fwd_Packet_Length_Min': (fwd_b / fwd_p * 0.6).clip(40, 1400),
            'Fwd_Packet_Length_Mean': fwd_b / fwd_p,
            'Fwd_Packet_Length_Std': (fwd_b / fwd_p * 0.3),
            'Bwd_Packet_Length_Max': (bwd_b / np.maximum(bwd_p, 1) * 1.5).clip(0, 1500),
            'Bwd_Packet_Length_Min': (bwd_b / np.maximum(bwd_p, 1) * 0.5).clip(0, 1400),
            'Bwd_Packet_Length_Mean': bwd_b / np.maximum(bwd_p, 1),
            'Bwd_Packet_Length_Std': (bwd_b / np.maximum(bwd_p, 1) * 0.3),
            'Flow_Bytes_s': (fwd_b + bwd_b) / dur_s,
            'Flow_Packets_s': (fwd_p + bwd_p) / dur_s,
            'Flow_IAT_Mean': dur / (fwd_p + bwd_p + 1),
            'Flow_IAT_Std': (dur / (fwd_p + bwd_p + 1)) * 0.5,
            'Flow_IAT_Max': (dur / (fwd_p + bwd_p + 1)) * 2.0,
            'Flow_IAT_Min': np.random.uniform(1, 50, size=count),
            'Fwd_IAT_Total': dur * 0.8,
            'Bwd_IAT_Total': np.where(bwd_p > 1, dur * 0.6, 0),
            'Fwd_Header_Length': fwd_p * 20,
            'Bwd_Header_Length': bwd_p * 20,
            'Fwd_Packets_s': fwd_p / dur_s,
            'Bwd_Packets_s': bwd_p / dur_s,
            'Packet_Length_Variance': np.square((fwd_b / fwd_p) * 0.25),
            'FIN_Flag_Count': np.random.binomial(1, 0.15, size=count),
            'SYN_Flag_Count': syn,
            'RST_Flag_Count': np.random.binomial(1, 0.05, size=count),
            'PSH_Flag_Count': psh,
            'ACK_Flag_Count': np.random.binomial(1, 0.9, size=count),
            'URG_Flag_Count': np.zeros(count, dtype=int),
            'Down_Up_Ratio': bwd_p / fwd_p,
            'Average_Packet_Size': (fwd_b + bwd_b) / (fwd_p + bwd_p),
            'Label': cls
        })
        rows.append(df_c)
        
    res_df = pd.concat(rows, ignore_index=True).sample(frac=1.0, random_state=random_state).reset_index(drop=True)
    return res_df

def generate_ddos2019_simulation(n_samples=25000, random_state=202):
    """Generates volumetric DDoS simulation conforming to CIC-DDoS2019"""
    np.random.seed(random_state)
    classes = ['BENIGN', 'DDoS-SYN_Flood', 'DDoS-HTTP_Flood']
    proportions = [0.40, 0.35, 0.25]
    counts = [int(p * n_samples) for p in proportions]
    counts[-1] = n_samples - sum(counts[:-1])
    
    rows = []
    for cls, count in zip(classes, counts):
        if cls == 'BENIGN':
            ports = np.random.choice([443, 80], size=count)
            dur = np.random.exponential(scale=3000000, size=count) + 50000
            fwd_p = np.random.poisson(10, size=count) + 3
            bwd_p = np.random.poisson(12, size=count) + 3
            fwd_b = fwd_p * np.random.normal(320, 40, size=count).clip(40, 1400)
            bwd_b = bwd_p * np.random.normal(850, 150, size=count).clip(40, 1400)
            syn = np.random.binomial(1, 0.1, size=count)
            psh = np.random.binomial(1, 0.5, size=count)
        elif cls == 'DDoS-SYN_Flood':
            ports = np.random.choice([80, 443, 8080], size=count)
            dur = np.random.exponential(scale=10000, size=count) + 300
            fwd_p = np.random.poisson(60, size=count) + 20
            bwd_p = np.zeros(count, dtype=int)
            fwd_b = fwd_p * 54.0
            bwd_b = np.zeros(count)
            syn = np.ones(count, dtype=int)
            psh = np.zeros(count, dtype=int)
        else: # DDoS-HTTP_Flood
            ports = np.random.choice([80, 443], size=count)
            dur = np.random.exponential(scale=1000000, size=count) + 50000
            fwd_p = np.random.poisson(35, size=count) + 15
            bwd_p = np.random.poisson(20, size=count) + 8
            fwd_b = fwd_p * np.random.normal(520, 40, size=count).clip(200, 900)
            bwd_b = bwd_p * np.random.normal(300, 50, size=count).clip(100, 600)
            syn = np.random.binomial(1, 0.35, size=count)
            psh = np.ones(count, dtype=int)
            
        dur_s = dur / 1e6 + 1e-5
        df_c = pd.DataFrame({
            'Destination_Port': ports,
            'Flow_Duration': dur,
            'Total_Fwd_Packets': fwd_p,
            'Total_Backward_Packets': bwd_p,
            'Total_Length_of_Fwd_Packets': fwd_b,
            'Total_Length_of_Bwd_Packets': bwd_b,
            'Fwd_Packet_Length_Max': (fwd_b / fwd_p * 1.3).clip(40, 1500),
            'Fwd_Packet_Length_Min': (fwd_b / fwd_p * 0.7).clip(40, 1400),
            'Fwd_Packet_Length_Mean': fwd_b / fwd_p,
            'Fwd_Packet_Length_Std': (fwd_b / fwd_p * 0.2),
            'Bwd_Packet_Length_Max': (bwd_b / np.maximum(bwd_p, 1) * 1.4).clip(0, 1500),
            'Bwd_Packet_Length_Min': (bwd_b / np.maximum(bwd_p, 1) * 0.6).clip(0, 1400),
            'Bwd_Packet_Length_Mean': bwd_b / np.maximum(bwd_p, 1),
            'Bwd_Packet_Length_Std': (bwd_b / np.maximum(bwd_p, 1) * 0.2),
            'Flow_Bytes_s': (fwd_b + bwd_b) / dur_s,
            'Flow_Packets_s': (fwd_p + bwd_p) / dur_s,
            'Flow_IAT_Mean': dur / (fwd_p + bwd_p + 1),
            'Flow_IAT_Std': (dur / (fwd_p + bwd_p + 1)) * 0.4,
            'Flow_IAT_Max': (dur / (fwd_p + bwd_p + 1)) * 1.8,
            'Flow_IAT_Min': np.random.uniform(1, 20, size=count),
            'Fwd_IAT_Total': dur * 0.9,
            'Bwd_IAT_Total': np.where(bwd_p > 1, dur * 0.5, 0),
            'Fwd_Header_Length': fwd_p * 20,
            'Bwd_Header_Length': bwd_p * 20,
            'Fwd_Packets_s': fwd_p / dur_s,
            'Bwd_Packets_s': bwd_p / dur_s,
            'Packet_Length_Variance': np.square((fwd_b / fwd_p) * 0.2),
            'FIN_Flag_Count': np.random.binomial(1, 0.1, size=count),
            'SYN_Flag_Count': syn,
            'RST_Flag_Count': np.random.binomial(1, 0.05, size=count),
            'PSH_Flag_Count': psh,
            'ACK_Flag_Count': np.random.binomial(1, 0.9, size=count),
            'URG_Flag_Count': np.zeros(count, dtype=int),
            'Down_Up_Ratio': bwd_p / fwd_p,
            'Average_Packet_Size': (fwd_b + bwd_b) / (fwd_p + bwd_p),
            'Label': cls
        })
        rows.append(df_c)
        
    res_df = pd.concat(rows, ignore_index=True).sample(frac=1.0, random_state=random_state).reset_index(drop=True)
    return res_df

def main():
    data_dir = os.path.join(BASE_DIR, 'data')
    unsw_path = os.path.join(data_dir, 'unsw_nb15_sample.csv')
    ddos_path = os.path.join(data_dir, 'cic_ddos2019_sample.csv')
    
    print("Generating UNSW-NB15 flow benchmark simulation...")
    df_unsw = generate_unsw_nb15_simulation()
    df_unsw.to_csv(unsw_path, index=False)
    print(f"Saved UNSW-NB15 simulation ({len(df_unsw)} flows) to {unsw_path}")
    
    print("Generating CIC-DDoS2019 volumetric flood simulation...")
    df_ddos = generate_ddos2019_simulation()
    df_ddos.to_csv(ddos_path, index=False)
    print(f"Saved CIC-DDoS2019 simulation ({len(df_ddos)} flows) to {ddos_path}")

if __name__ == '__main__':
    main()
