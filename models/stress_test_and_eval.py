"""
Cross-Dataset Generalization & Adversarial Robustness Testing Suite
Evaluates all 6 trained models against:
1. CIC-IDS2017 Baseline (Holdout Stream)
2. UNSW-NB15 Cross-Domain Telemetry
3. CIC-DDoS2019 Volumetric Shift
4. BoT-IoT Real-world IoT Threat Distribution
5. CTU-13 Encrypted Botnet C2 & Reconnaissance
6. Adversarial Timing Jitter (20% & 40% IAT perturbation)
7. TLS Record Size Padding Perturbation (+15% packet length variance)
"""

import os
import sys
import json
import time
import numpy as np
import pandas as pd
import joblib
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, 'models')
sys.path.append(BASE_DIR)
sys.path.append(MODELS_DIR)

import flowguard_net
sys.modules['flowguard_net'] = flowguard_net
from backend.universal_mapper import map_and_normalize_dataframe, CANONICAL_FEATURES

def run_stress_testing():
    saved_dir = os.path.join(BASE_DIR, 'saved_models')
    data_dir = os.path.join(BASE_DIR, 'data')
    
    scaler = joblib.load(os.path.join(saved_dir, 'scaler.joblib'))
    le = joblib.load(os.path.join(saved_dir, 'label_encoder.joblib'))
    
    models = {
        'DeepFlowGuardNet': joblib.load(os.path.join(saved_dir, 'deepflowguardnet_self_model.joblib')),
        'Random Forest': joblib.load(os.path.join(saved_dir, 'random_forest.joblib')),
        'XGBoost': joblib.load(os.path.join(saved_dir, 'xgboost.joblib')),
        'LightGBM': joblib.load(os.path.join(saved_dir, 'lightgbm.joblib')),
        'MLP': joblib.load(os.path.join(saved_dir, 'mlp_scikit_learn.joblib')),
        'Logistic Regression': joblib.load(os.path.join(saved_dir, 'logistic_regression_baseline.joblib'))
    }
    
    test_files = {
        'CIC-IDS2017 Baseline (Holdout)': os.path.join(data_dir, 'test_incoming_traffic.csv'),
        'UNSW-NB15 Cross-Domain': os.path.join(data_dir, 'unsw_nb15_sample.csv'),
        'CIC-DDoS2019 Volumetric Shift': os.path.join(data_dir, 'cic_ddos2019_sample.csv'),
        'BoT-IoT Smart Device Network': os.path.join(data_dir, 'botiot_sample.csv'),
        'CTU-13 Encrypted Botnet Stream': os.path.join(data_dir, 'ctu13_botnet_sample.csv')
    }
    
    results = {}
    
    for dataset_name, fpath in test_files.items():
        if not os.path.exists(fpath):
            continue
        print(f"\nEvaluating on {dataset_name}...")
        df_raw = pd.read_csv(fpath)
        df_norm, _ = map_and_normalize_dataframe(df_raw)
        X = df_norm[CANONICAL_FEATURES]
        y_true_labels = df_raw['Label']
        
        valid_mask = y_true_labels.isin(le.classes_)
        X_valid = X[valid_mask]
        y_valid = le.transform(y_true_labels[valid_mask])
        
        X_scaled = scaler.transform(X_valid)
        
        results[dataset_name] = {}
        
        for mname, model in models.items():
            start_t = time.time()
            y_pred = model.predict(X_scaled)
            infer_time_ms = ((time.time() - start_t) / len(X_scaled)) * 1000
            
            acc = accuracy_score(y_valid, y_pred)
            f1_w = f1_score(y_valid, y_pred, average='weighted', zero_division=0)
            f1_m = f1_score(y_valid, y_pred, average='macro', zero_division=0)
            
            results[dataset_name][mname] = {
                'accuracy': round(float(acc), 4),
                'weighted_f1': round(float(f1_w), 4),
                'macro_f1': round(float(f1_m), 4),
                'latency_ms': round(float(infer_time_ms), 4)
            }
            print(f"[{mname}] Acc: {acc:.4f} | F1: {f1_w:.4f} | Latency: {infer_time_ms:.4f} ms")

    # Adversarial Jitter Stress Test
    print("\nRunning Adversarial Jitter & Padding Stress Test on Holdout Traffic...")
    df_base = pd.read_csv(test_files['CIC-IDS2017 Baseline (Holdout)'])
    df_norm, _ = map_and_normalize_dataframe(df_base)
    X_base = df_norm[CANONICAL_FEATURES].copy()
    y_base = le.transform(df_base['Label'])
    
    # 1. 20% Timing Jitter
    X_jittered = X_base.copy()
    jitter_factor = np.random.uniform(0.8, 1.25, size=len(X_jittered))
    X_jittered['Flow_Duration'] = X_jittered['Flow_Duration'] * jitter_factor
    X_jittered['Flow_IAT_Mean'] = X_jittered['Flow_IAT_Mean'] * jitter_factor
    X_jittered['Flow_Packets_s'] = X_jittered['Flow_Packets_s'] / jitter_factor
    X_jittered_scaled = scaler.transform(X_jittered)
    
    # 2. 40% Heavy Timing Jitter
    X_heavy = X_base.copy()
    heavy_jitter = np.random.uniform(0.6, 1.6, size=len(X_heavy))
    X_heavy['Flow_Duration'] = X_heavy['Flow_Duration'] * heavy_jitter
    X_heavy['Flow_IAT_Mean'] = X_heavy['Flow_IAT_Mean'] * heavy_jitter
    X_heavy['Flow_Packets_s'] = X_heavy['Flow_Packets_s'] / heavy_jitter
    X_heavy_scaled = scaler.transform(X_heavy)

    # 3. TLS Length Padding Perturbation (+15%)
    X_padded = X_base.copy()
    pad_factor = np.random.uniform(1.0, 1.30, size=len(X_padded))
    X_padded['Packet_Length_Variance'] = X_padded['Packet_Length_Variance'] * pad_factor
    X_padded['Fwd_Packet_Length_Mean'] = X_padded['Fwd_Packet_Length_Mean'] * pad_factor
    X_padded_scaled = scaler.transform(X_padded)
    
    results['Adversarial Jitter (20% Timing Drift)'] = {}
    results['Adversarial Jitter (40% Heavy Drift)'] = {}
    results['TLS Padding Perturbation (+20% Length Morphing)'] = {}
    
    for mname, model in models.items():
        # Jitter 20%
        pred_j = model.predict(X_jittered_scaled)
        results['Adversarial Jitter (20% Timing Drift)'][mname] = {
            'accuracy': round(float(accuracy_score(y_base, pred_j)), 4),
            'weighted_f1': round(float(f1_score(y_base, pred_j, average='weighted', zero_division=0)), 4)
        }
        
        # Jitter 40%
        pred_h = model.predict(X_heavy_scaled)
        results['Adversarial Jitter (40% Heavy Drift)'][mname] = {
            'accuracy': round(float(accuracy_score(y_base, pred_h)), 4),
            'weighted_f1': round(float(f1_score(y_base, pred_h, average='weighted', zero_division=0)), 4)
        }

        # Padding
        pred_p = model.predict(X_padded_scaled)
        results['TLS Padding Perturbation (+20% Length Morphing)'][mname] = {
            'accuracy': round(float(accuracy_score(y_base, pred_p)), 4),
            'weighted_f1': round(float(f1_score(y_base, pred_p, average='weighted', zero_division=0)), 4)
        }
    
    out_file = os.path.join(saved_dir, 'generalization_report.json')
    with open(out_file, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\n[OK] Generalization and adversarial test matrix saved to {out_file}")

if __name__ == '__main__':
    run_stress_testing()
