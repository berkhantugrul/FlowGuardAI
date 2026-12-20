"""
Training & Evaluation Script for Hybrid Zero-Day Anomaly Detector
(PyTorch Deep Autoencoder + Isolation Forest)
Trains strictly on BENIGN traffic and evaluates detection performance on:
1. Known Attack Families (unseen by the anomaly detector during training)
2. Simulated Novel Zero-Day Vectors (Encrypted Slowloris & Encrypted C2 Exfiltration)
"""

import os
import sys
import json
import time
import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, f1_score, precision_score, recall_score

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, 'models')
sys.path.append(BASE_DIR)
sys.path.append(MODELS_DIR)

from backend.universal_mapper import CANONICAL_FEATURES
from anomaly_detector import HybridZeroDayDetector


def synthesize_novel_zero_day_flows(df_benign, n_samples=400):
    """
    Create realistic unseen Zero-Day encrypted attack vectors never present in training:
    - Slowloris-over-TLS: ultra-long duration, tiny forward packets, high IAT, low bandwidth
    - Encrypted C2 Exfiltration Tunnel: extreme asymmetric upload (low Down_Up_Ratio), high uniform packet size
    """
    rng = np.random.default_rng(123)
    base = df_benign.sample(n=n_samples, replace=True, random_state=123).copy().reset_index(drop=True)
    half = n_samples // 2

    # 1. Slowloris-over-TLS
    base.loc[:half - 1, 'Flow_Duration'] = rng.uniform(6e7, 1.2e8, size=half)
    base.loc[:half - 1, 'Flow_IAT_Mean'] = rng.uniform(5e6, 1.5e7, size=half)
    base.loc[:half - 1, 'Flow_Packets_s'] = rng.uniform(0.05, 0.5, size=half)
    base.loc[:half - 1, 'Fwd_Packet_Length_Mean'] = rng.uniform(12, 48, size=half)
    base.loc[:half - 1, 'Total_Backward_Packets'] = rng.integers(0, 2, size=half)
    base.loc[:half - 1, 'PSH_Flag_Count'] = rng.integers(20, 60, size=half)

    # 2. Encrypted C2 Exfiltration Tunnel
    base.loc[half:, 'Destination_Port'] = rng.choice([8443, 4444, 53, 8888], size=n_samples - half)
    base.loc[half:, 'Total_Fwd_Packets'] = rng.integers(500, 1500, size=n_samples - half)
    base.loc[half:, 'Total_Backward_Packets'] = rng.integers(5, 25, size=n_samples - half)
    base.loc[half:, 'Total_Length_of_Fwd_Packets'] = rng.uniform(5e5, 2e6, size=n_samples - half)
    base.loc[half:, 'Fwd_Packet_Length_Mean'] = rng.uniform(1300, 1480, size=n_samples - half)
    base.loc[half:, 'Packet_Length_Variance'] = rng.uniform(0.5, 20.0, size=n_samples - half)
    base.loc[half:, 'Down_Up_Ratio'] = rng.uniform(0.01, 0.05, size=n_samples - half)
    base.loc[half:, 'Flow_Bytes_s'] = rng.uniform(3e5, 1.5e6, size=n_samples - half)

    return base


def main():
    data_path = os.path.join(BASE_DIR, 'data', 'cic_flow_sample_50k.csv')
    saved_dir = os.path.join(BASE_DIR, 'saved_models')
    scaler = joblib.load(os.path.join(saved_dir, 'scaler.joblib'))

    print(f"Loading dataset from {data_path}...")
    df = pd.read_csv(data_path).replace([np.inf, -np.inf], np.nan).fillna(0)

    df_benign = df[df['Label'] == 'BENIGN'].copy()
    df_attack = df[df['Label'] != 'BENIGN'].copy()

    X_benign = scaler.transform(df_benign[CANONICAL_FEATURES])
    X_benign_train, X_benign_temp = train_test_split(X_benign, test_size=0.30, random_state=42)
    X_benign_val, X_benign_test = train_test_split(X_benign_temp, test_size=0.50, random_state=42)

    print(f"Training HybridZeroDayDetector exclusively on {len(X_benign_train)} BENIGN flows...")
    t0 = time.time()
    detector = HybridZeroDayDetector(input_dim=len(CANONICAL_FEATURES), latent_dim=6, epochs=20, batch_size=128, lr=0.002)
    detector.fit(X_benign_train, X_benign_val)
    train_sec = time.time() - t0
    print(f"Trained in {train_sec:.2f}s | AE p50={detector.ae_p50:.5f}, p95={detector.ae_p95:.5f}, p99={detector.ae_p99:.5f}")

    # Evaluate on held-out BENIGN vs known attacks (never seen by detector)
    attack_sample = df_attack.sample(n=min(len(X_benign_test), len(df_attack)), random_state=42)
    X_attack_test = scaler.transform(attack_sample[CANONICAL_FEATURES])

    X_eval = np.vstack([X_benign_test, X_attack_test])
    y_eval = np.concatenate([np.zeros(len(X_benign_test)), np.ones(len(X_attack_test))])

    scores_known = detector.score_batch(X_eval)
    ae_auc_known = roc_auc_score(y_eval, scores_known['ae_score'])
    if_auc_known = roc_auc_score(y_eval, scores_known['iforest_score'])
    hyb_auc_known = roc_auc_score(y_eval, scores_known['hybrid_score'])
    hyb_pred = scores_known['is_anomaly'].astype(int)
    hyb_f1 = f1_score(y_eval, hyb_pred)
    hyb_prec = precision_score(y_eval, hyb_pred)
    hyb_rec = recall_score(y_eval, hyb_pred)

    print(f"[Unseen Known Attacks] AE AUC={ae_auc_known:.4f} | IForest AUC={if_auc_known:.4f} | Hybrid AUC={hyb_auc_known:.4f} | F1={hyb_f1:.4f}")

    # Evaluate on Novel Synthesized Zero-Day Vectors
    df_zeroday = synthesize_novel_zero_day_flows(df_benign, n_samples=500)
    X_zeroday = scaler.transform(df_zeroday[CANONICAL_FEATURES])
    X_zd_eval = np.vstack([X_benign_test[:500], X_zeroday])
    y_zd_eval = np.concatenate([np.zeros(500), np.ones(len(X_zeroday))])

    scores_zd = detector.score_batch(X_zd_eval)
    zd_ae_auc = roc_auc_score(y_zd_eval, scores_zd['ae_score'])
    zd_if_auc = roc_auc_score(y_zd_eval, scores_zd['iforest_score'])
    zd_hyb_auc = roc_auc_score(y_zd_eval, scores_zd['hybrid_score'])
    zd_recall = recall_score(y_zd_eval, scores_zd['is_anomaly'].astype(int))

    print(f"[Novel Zero-Day Vectors] AE AUC={zd_ae_auc:.4f} | IForest AUC={zd_if_auc:.4f} | Hybrid AUC={zd_hyb_auc:.4f} | Recall={zd_recall:.4f}")

    # Save detector & metrics
    out_model = os.path.join(saved_dir, 'zero_day_detector.joblib')
    joblib.dump(detector, out_model)

    metrics = {
        "architecture": {
            "autoencoder": "PyTorch Deep Bottleneck Autoencoder (35 -> 24 -> 12 -> 6 -> 12 -> 24 -> 35)",
            "isolation_forest": "IsolationForest (n_estimators=200, max_samples=256, contamination=0.02)",
            "fusion_formula": "0.60 * Autoencoder_Score + 0.40 * IsolationForest_Score",
            "training_samples_benign_only": int(len(X_benign_train)),
            "train_time_sec": round(train_sec, 2),
        },
        "calibration": {
            "ae_mse_p50": round(detector.ae_p50, 5),
            "ae_mse_p95": round(detector.ae_p95, 5),
            "ae_mse_p99": round(detector.ae_p99, 5),
            "anomaly_threshold_score": 65.0,
        },
        "training_loss_curve": detector.training_loss_history,
        "unseen_attack_eval": {
            "autoencoder_roc_auc": round(float(ae_auc_known), 4),
            "iforest_roc_auc": round(float(if_auc_known), 4),
            "hybrid_roc_auc": round(float(hyb_auc_known), 4),
            "hybrid_f1": round(float(hyb_f1), 4),
            "hybrid_precision": round(float(hyb_prec), 4),
            "hybrid_recall": round(float(hyb_rec), 4),
        },
        "novel_zero_day_eval": {
            "vectors": ["Slowloris-over-TLS", "Encrypted C2 Exfiltration Tunnel"],
            "autoencoder_roc_auc": round(float(zd_ae_auc), 4),
            "iforest_roc_auc": round(float(zd_if_auc), 4),
            "hybrid_roc_auc": round(float(zd_hyb_auc), 4),
            "zero_day_recall": round(float(zd_recall), 4),
        },
    }

    out_metrics = os.path.join(saved_dir, 'anomaly_metrics.json')
    with open(out_metrics, 'w') as f:
        json.dump(metrics, f, indent=2)

    print(f"[OK] Saved {out_model} and {out_metrics}")


if __name__ == '__main__':
    main()
