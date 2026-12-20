"""
Universal Flow Schema Auto-Mapper & Normalizer
Automatically detects, fuzzy-matches, and imputes network flow columns from any CSV format.
"""

import re
import numpy as np
import pandas as pd

# Target canonical feature columns expected by models
CANONICAL_FEATURES = [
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

# Aliases and regex patterns for fuzzy matching (CIC-IDS2017/2018, CIC-DDoS2019, UNSW-NB15, BoT-IoT, NetFlow)
SYNONYM_PATTERNS = {
    'Destination_Port': [r'dst.*port', r'destination.*port', r'dport', r'dsport', r'dest.*port', r'^port$', r'l4_dst_port'],
    'Flow_Duration': [r'flow.*duration', r'duration', r'flow_time', r'^dur$', r'flow_duration_milliseconds'],
    'Total_Fwd_Packets': [r'tot.*fwd.*pkt', r'total.*forward.*packet', r'fwd.*packets', r'fwd.*pkts', r'^spkts$', r'in_pkts'],
    'Total_Backward_Packets': [r'tot.*bwd.*pkt', r'total.*backward.*packet', r'bwd.*packets', r'bwd.*pkts', r'^dpkts$', r'out_pkts'],
    'Total_Length_of_Fwd_Packets': [r'tot.*len.*fwd', r'total.*length.*forward', r'fwd.*bytes', r'fwd.*len.*tot', r'^sbytes$', r'in_bytes'],
    'Total_Length_of_Bwd_Packets': [r'tot.*len.*bwd', r'total.*length.*backward', r'bwd.*bytes', r'bwd.*len.*tot', r'^dbytes$', r'out_bytes'],
    'Fwd_Packet_Length_Max': [r'fwd.*pkt.*len.*max', r'fwd.*packet.*length.*max', r'max.*fwd.*pkt.*len'],
    'Fwd_Packet_Length_Min': [r'fwd.*pkt.*len.*min', r'fwd.*packet.*length.*min', r'min.*fwd.*pkt.*len'],
    'Fwd_Packet_Length_Mean': [r'fwd.*pkt.*len.*mean', r'fwd.*packet.*length.*mean', r'mean.*fwd.*pkt.*len', r'fwd.*len.*avg', r'^smean$'],
    'Fwd_Packet_Length_Std': [r'fwd.*pkt.*len.*std', r'fwd.*packet.*length.*std', r'std.*fwd.*pkt.*len'],
    'Bwd_Packet_Length_Max': [r'bwd.*pkt.*len.*max', r'bwd.*packet.*length.*max', r'max.*bwd.*pkt.*len'],
    'Bwd_Packet_Length_Min': [r'bwd.*pkt.*len.*min', r'bwd.*packet.*length.*min', r'min.*bwd.*pkt.*len'],
    'Bwd_Packet_Length_Mean': [r'bwd.*pkt.*len.*mean', r'bwd.*packet.*length.*mean', r'mean.*bwd.*pkt.*len', r'bwd.*len.*avg', r'^dmean$'],
    'Bwd_Packet_Length_Std': [r'bwd.*pkt.*len.*std', r'bwd.*packet.*length.*std', r'std.*bwd.*pkt.*len'],
    'Flow_Bytes_s': [r'flow.*bytes.*s', r'flow.*byts.*s', r'bytes.*per.*sec', r'bytes.*s', r'^sload$'],
    'Flow_Packets_s': [r'flow.*pkts.*s', r'flow.*packets.*s', r'packets.*per.*sec', r'pkts.*s', r'^rate$'],
    'Flow_IAT_Mean': [r'flow.*iat.*mean', r'mean.*iat', r'iat.*mean', r'flow.*inter.*arrival.*mean', r'^sinpkt$'],
    'Flow_IAT_Std': [r'flow.*iat.*std', r'std.*iat', r'iat.*std', r'^sjit$'],
    'Flow_IAT_Max': [r'flow.*iat.*max', r'max.*iat', r'iat.*max'],
    'Flow_IAT_Min': [r'flow.*iat.*min', r'min.*iat', r'iat.*min'],
    'Fwd_IAT_Total': [r'fwd.*iat.*tot', r'forward.*iat.*total', r'total.*fwd.*iat'],
    'Bwd_IAT_Total': [r'bwd.*iat.*tot', r'backward.*iat.*total', r'total.*bwd.*iat', r'^dinpkt$'],
    'Fwd_Header_Length': [r'fwd.*hdr.*len', r'fwd.*header.*length', r'forward.*header.*len'],
    'Bwd_Header_Length': [r'bwd.*hdr.*len', r'bwd.*header.*length', r'backward.*header.*len'],
    'Fwd_Packets_s': [r'fwd.*pkts.*s', r'fwd.*packets.*s', r'forward.*packets.*s'],
    'Bwd_Packets_s': [r'bwd.*pkts.*s', r'bwd.*packets.*s', r'backward.*packets.*s'],
    'Packet_Length_Variance': [r'pkt.*len.*var', r'packet.*length.*variance', r'len.*var'],
    'FIN_Flag_Count': [r'fin.*flag', r'flag.*fin', r'^fin$'],
    'SYN_Flag_Count': [r'syn.*flag', r'flag.*syn', r'^syn$'],
    'RST_Flag_Count': [r'rst.*flag', r'flag.*rst', r'^rst$'],
    'PSH_Flag_Count': [r'psh.*flag', r'flag.*psh', r'^psh$'],
    'ACK_Flag_Count': [r'ack.*flag', r'flag.*ack', r'^ack$'],
    'URG_Flag_Count': [r'urg.*flag', r'flag.*urg', r'^urg$'],
    'Down_Up_Ratio': [r'down.*up.*ratio', r'd.*u.*ratio', r'bwd.*fwd.*ratio'],
    'Average_Packet_Size': [r'avg.*pkt.*size', r'average.*packet.*size', r'mean.*packet.*size', r'pkt.*size.*avg', r'pkt.*size.*avg']
}

LABEL_COLUMN_CANDIDATES = (
    'label', 'attack_cat', 'attack type', 'attack_type', 'attack', 'class', 'category', 'subcategory', 'target', 'traffic_type', 'type'
)


def find_label_column(columns):
    """
    Find ground-truth label column robustly, stripping whitespace/BOM (e.g. Kaggle CIC-IDS2017 ' Label', 'Attack Type').
    Prefers multi-class attack_cat / attack type over binary 0/1 label when both exist (e.g. UNSW-NB15).
    """
    stripped_map = {}
    for col in columns:
        clean = str(col).replace('\ufeff', '').strip().lower()
        stripped_map[clean] = col

    # Prefer multi-class descriptors over generic binary label if both exist
    for pref in ('attack_cat', 'attack type', 'attack_type', 'subcategory'):
        if pref in stripped_map:
            return stripped_map[pref]
    for cand in LABEL_COLUMN_CANDIDATES:
        if cand in stripped_map:
            return stripped_map[cand]
    return None


def normalize_ground_truth_label(raw_value):
    """
    Map real-world Kaggle/public dataset attack labels (CIC-IDS2017/2018, CIC-DDoS2019,
    UNSW-NB15, BoT-IoT, CTU-13) into FlowGuard's 6 canonical classes.
    """
    s = str(raw_value or '').replace('\ufeff', '').strip()
    low = re.sub(r'\s+', ' ', s).lower()

    if not low or low in ('benign', 'normal', 'normal traffic', '0', '0.0', 'legitimate', 'background'):
        return 'BENIGN'
    if any(k in low for k in ('sql', 'sqli', 'xss', 'web attack', 'web_attack-sqli', 'exploit', 'infiltration', 'heartbleed', 'backdoor', 'shellcode', 'worm', 'injection')):
        if 'brute' in low:
            return 'Web_Attack-BruteForce'
        return 'Web_Attack-SQLi'
    if any(k in low for k in ('brute', 'patator', 'credential', 'password', 'login', 'bot', 'keylog', 'theft')):
        return 'Web_Attack-BruteForce'
    if any(k in low for k in ('portscan', 'port scan', 'port_scan', 'recon', 'scan', 'fuzzer', 'analysis', 'probe', 'discovery', 'fingerprint')):
        return 'PortScan'
    if low == 'dos' or any(k in low for k in ('http', 'hulk', 'goldeneye', 'slowloris', 'slowhttp', 'hoic', 'loic', 'l7')):
        return 'DDoS-HTTP_Flood'
    if any(k in low for k in ('ddos', 'dos', 'syn', 'udp', 'drdos', 'flood', 'ntp', 'dns', 'ldap', 'mssql', 'netbios', 'snmp', 'ssdp', 'tftp', 'portmap', 'generic')):
        return 'DDoS-SYN_Flood'
    return s

DEFAULT_IMPUTATIONS = {
    'Destination_Port': 443,
    'Flow_Duration': 150000.0,
    'Total_Fwd_Packets': 5.0,
    'Total_Backward_Packets': 4.0,
    'Total_Length_of_Fwd_Packets': 1500.0,
    'Total_Length_of_Bwd_Packets': 2500.0,
    'Fwd_Packet_Length_Max': 500.0,
    'Fwd_Packet_Length_Min': 40.0,
    'Fwd_Packet_Length_Mean': 300.0,
    'Fwd_Packet_Length_Std': 120.0,
    'Bwd_Packet_Length_Max': 800.0,
    'Bwd_Packet_Length_Min': 40.0,
    'Bwd_Packet_Length_Mean': 625.0,
    'Bwd_Packet_Length_Std': 200.0,
    'Flow_Bytes_s': 26000.0,
    'Flow_Packets_s': 60.0,
    'Flow_IAT_Mean': 16000.0,
    'Flow_IAT_Std': 12000.0,
    'Flow_IAT_Max': 50000.0,
    'Flow_IAT_Min': 50.0,
    'Fwd_IAT_Total': 140000.0,
    'Bwd_IAT_Total': 120000.0,
    'Fwd_Header_Length': 100.0,
    'Bwd_Header_Length': 80.0,
    'Fwd_Packets_s': 33.0,
    'Bwd_Packets_s': 27.0,
    'Packet_Length_Variance': 25000.0,
    'FIN_Flag_Count': 0,
    'SYN_Flag_Count': 0,
    'RST_Flag_Count': 0,
    'PSH_Flag_Count': 1,
    'ACK_Flag_Count': 1,
    'URG_Flag_Count': 0,
    'Down_Up_Ratio': 0.8,
    'Average_Packet_Size': 444.0
}

def clean_col_name(name):
    """Normalize string for robust regex matching: lowercase, strip, remove special chars"""
    return re.sub(r'[^a-zA-Z0-9]', '', str(name)).lower()

def map_and_normalize_dataframe(df_raw):
    """
    Takes arbitrary DataFrame, maps columns to canonical features, and imputes missing ones.
    Returns:
        df_normalized: DataFrame with exactly CANONICAL_FEATURES columns
        mapping_report: Dict showing which original columns mapped to which features
    """
    col_mapping = {}
    raw_columns = list(df_raw.columns)
    cleaned_raw_cols = {col: clean_col_name(col) for col in raw_columns}
    
    # 1. Direct or fuzzy pattern matching
    matched_canonical = set()
    for canonical, patterns in SYNONYM_PATTERNS.items():
        canonical_clean = clean_col_name(canonical)
        # Direct clean match
        found = False
        for raw_col, clean_raw in cleaned_raw_cols.items():
            if clean_raw == canonical_clean:
                col_mapping[canonical] = raw_col
                matched_canonical.add(canonical)
                found = True
                break
                
        if not found:
            # Pattern search
            for pattern in patterns:
                for raw_col in raw_columns:
                    if re.search(pattern, raw_col, re.IGNORECASE):
                        col_mapping[canonical] = raw_col
                        matched_canonical.add(canonical)
                        found = True
                        break
                if found:
                    break
                    
    # Build clean output dataframe
    df_out = pd.DataFrame(index=df_raw.index)
    imputed_count = 0
    
    for feature in CANONICAL_FEATURES:
        if feature in col_mapping:
            raw_series = df_raw[col_mapping[feature]]
            # Convert to numeric and scrub +/-inf BEFORE computing median (critical for Kaggle CIC-IDS2017)
            numeric_series = pd.to_numeric(raw_series, errors='coerce').replace([np.inf, -np.inf], np.nan)
            if numeric_series.isna().all():
                df_out[feature] = DEFAULT_IMPUTATIONS[feature]
                imputed_count += 1
            else:
                median_val = numeric_series.median()
                if pd.isna(median_val) or not np.isfinite(median_val):
                    median_val = DEFAULT_IMPUTATIONS[feature]
                df_out[feature] = numeric_series.fillna(median_val).clip(lower=-1e12, upper=1e12)
        else:
            # Impute standard baseline
            df_out[feature] = DEFAULT_IMPUTATIONS[feature]
            imputed_count += 1
            
    # Calculate derived attributes if they were missing but components exist
    if 'Down_Up_Ratio' not in col_mapping:
        fwd_p = df_out['Total_Fwd_Packets'].clip(lower=1)
        bwd_p = df_out['Total_Backward_Packets']
        df_out['Down_Up_Ratio'] = (bwd_p / fwd_p).round(2)
        
    if 'Average_Packet_Size' not in col_mapping:
        total_bytes = df_out['Total_Length_of_Fwd_Packets'] + df_out['Total_Length_of_Bwd_Packets']
        total_pkts = (df_out['Total_Fwd_Packets'] + df_out['Total_Backward_Packets']).clip(lower=1)
        df_out['Average_Packet_Size'] = (total_bytes / total_pkts).round(2)

    mapping_report = {
        'total_features': len(CANONICAL_FEATURES),
        'matched_from_file': len(col_mapping),
        'imputed_defaults': imputed_count,
        'matched_columns': col_mapping
    }
    
    return df_out, mapping_report
