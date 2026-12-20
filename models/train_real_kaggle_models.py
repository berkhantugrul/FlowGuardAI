"""
Real-World Kaggle CIC-IDS2017 Production Model Training Pipeline
Trains all 6 FlowGuard production classifiers + Hybrid Unsupervised Zero-Day Detector
(PyTorch Deep Bottleneck Autoencoder + Isolation Forest) on a 60k stratified sample
of REAL Kaggle `data/cicids2017_cleaned.csv` (2.52M flows).

Outputs:
  - saved_models/deepflowguardnet_self_model.joblib
  - saved_models/random_forest.joblib
  - saved_models/xgboost.joblib
  - saved_models/lightgbm.joblib
  - saved_models/mlp_scikit_learn.joblib
  - saved_models/logistic_regression_baseline.joblib
  - saved_models/scaler.joblib
  - saved_models/label_encoder.joblib
  - saved_models/benchmark_metrics.json
  - saved_models/zero_day_detector.joblib
  - saved_models/anomaly_metrics.json
  - data/real_cicids2017_live_sample.csv (240 unseen held-out real flows)
"""

import argparse
import json
import os
import sys
import time
from collections import Counter

import joblib
import numpy as np
import pandas as pd
import torch
from lightgbm import LGBMClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_recall_fscore_support,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler
from xgboost import XGBClassifier

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, "models")
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
if MODELS_DIR not in sys.path:
    sys.path.insert(0, MODELS_DIR)

# Import using top-level module names so joblib pickle paths match backend/main.py
import flowguard_net
import anomaly_detector

sys.modules["flowguard_net"] = flowguard_net
sys.modules["anomaly_detector"] = anomaly_detector

from flowguard_net import FlowGuardNetClassifier
from anomaly_detector import HybridZeroDayDetector
from backend.universal_mapper import (
    CANONICAL_FEATURES,
    find_label_column,
    map_and_normalize_dataframe,
    normalize_ground_truth_label,
)

TARGET_QUOTAS = {
    "BENIGN": 20000,
    "DDoS-HTTP_Flood": 10000,
    "DDoS-SYN_Flood": 10000,
    "PortScan": 10000,
    "Web_Attack-BruteForce": 8000,
    "Web_Attack-SQLi": None,  # Include ALL Web_Attack-SQLi rows (2,143)
}

LIVE_SAMPLE_QUOTAS = {
    "BENIGN": 80,
    "DDoS-HTTP_Flood": 40,
    "DDoS-SYN_Flood": 40,
    "PortScan": 32,
    "Web_Attack-BruteForce": 28,
    "Web_Attack-SQLi": 20,
}

MODEL_FILENAMES = {
    "DeepFlowGuardNet (Self-Model)": "deepflowguardnet_self_model.joblib",
    "Random Forest": "random_forest.joblib",
    "XGBoost": "xgboost.joblib",
    "LightGBM": "lightgbm.joblib",
    "MLP (Scikit-Learn)": "mlp_scikit_learn.joblib",
    "Logistic Regression (Baseline)": "logistic_regression_baseline.joblib",
}


def load_stratified_real_cicids2017(csv_path, seed=42):
    """
    Memory-efficient 2-pass stratified sampler over the 2.52M-row Kaggle cicids2017_cleaned.csv.
    Pass 1 reads only the label column to select exact stratified row indices.
    Pass 2 streams chunks and extracts only selected indices.
    """
    print(f"[1/6] Scanning label column in {csv_path}...")
    t0 = time.perf_counter()
    header_df = pd.read_csv(csv_path, nrows=2)
    label_col = find_label_column(header_df.columns)
    if label_col is None:
        raise ValueError(f"Could not find label column in {csv_path}")

    labels_series = pd.read_csv(csv_path, usecols=[label_col])[label_col].astype(str)
    canonical_labels = labels_series.apply(normalize_ground_truth_label).values
    raw_labels = labels_series.str.strip().values
    total_rows = len(canonical_labels)
    print(f"      Scanned {total_rows:,} rows in {time.perf_counter() - t0:.2f}s (label col: '{label_col}')")

    rng = np.random.default_rng(seed)
    selected_indices = []

    for cls_name, quota in TARGET_QUOTAS.items():
        cls_idx = np.where(canonical_labels == cls_name)[0]
        if len(cls_idx) == 0:
            raise ValueError(f"Class '{cls_name}' not found in {csv_path}")

        if quota is None or len(cls_idx) <= quota:
            chosen = cls_idx
        elif cls_name == "Web_Attack-BruteForce":
            # Preserve all Bots + fill remainder with Brute Force so both sub-families are richly represented
            bots_idx = cls_idx[raw_labels[cls_idx] == "Bots"]
            bf_idx = cls_idx[raw_labels[cls_idx] != "Bots"]
            rem = max(quota - len(bots_idx), 0)
            chosen_bf = rng.choice(bf_idx, size=min(rem, len(bf_idx)), replace=False)
            chosen = np.concatenate([bots_idx, chosen_bf])
        else:
            chosen = rng.choice(cls_idx, size=quota, replace=False)

        selected_indices.append(chosen)
        print(f"      Selected {len(chosen):6,d} / {len(cls_idx):9,d} flows for {cls_name}")

    selected_set = set(np.concatenate(selected_indices).tolist())
    print(f"      Total selected: {len(selected_set):,} real flows. Streaming extraction...")

    t1 = time.perf_counter()
    chunks = []
    offset = 0
    for chunk in pd.read_csv(csv_path, chunksize=200_000, low_memory=False):
        n = len(chunk)
        local_idx = [i - offset for i in range(offset, offset + n) if i in selected_set]
        if local_idx:
            chunks.append(chunk.iloc[local_idx])
        offset += n

    df_sampled = pd.concat(chunks, ignore_index=True)
    df_sampled = df_sampled.sample(frac=1.0, random_state=seed).reset_index(drop=True)
    df_sampled["_canonical_label"] = df_sampled[label_col].astype(str).apply(normalize_ground_truth_label)
    print(f"      Extracted {len(df_sampled):,} flows in {time.perf_counter() - t1:.2f}s")
    return df_sampled, label_col


def evaluate_model(name, model, X_train, y_train, X_test, y_test):
    print(f"\n--- Training: {name} ---")
    t0 = time.perf_counter()
    model.fit(X_train, y_train)
    train_time = time.perf_counter() - t0

    # Measure inference latency on 1,000 test flows (warm up once for PyTorch/trees)
    test_subset = X_test[:1000]
    _ = model.predict(test_subset[:32])
    t_inf = time.perf_counter()
    _ = model.predict(test_subset)
    infer_latency_ms = ((time.perf_counter() - t_inf) / len(test_subset)) * 1000.0

    y_pred = model.predict(X_test)
    probs = None
    if hasattr(model, "predict_proba"):
        try:
            probs = model.predict_proba(X_test)
        except Exception:
            probs = None

    acc = accuracy_score(y_test, y_pred)
    prec_w, rec_w, f1_w, _ = precision_recall_fscore_support(y_test, y_pred, average="weighted", zero_division=0)
    prec_m, rec_m, f1_m, _ = precision_recall_fscore_support(y_test, y_pred, average="macro", zero_division=0)

    auc = 0.0
    if probs is not None:
        try:
            auc = float(roc_auc_score(y_test, probs, multi_class="ovr", average="macro"))
        except Exception as e:
            print(f"AUC calculation skipped for {name}: {e}")
            auc = 0.0

    cm = confusion_matrix(y_test, y_pred).tolist()
    print(
        f"[{name}] Acc: {acc*100:.2f}% | W-F1: {f1_w*100:.2f}% | M-F1: {f1_m*100:.2f}% | "
        f"AUC: {auc:.4f} | Train: {train_time:.2f}s | Latency: {infer_latency_ms:.4f} ms/flow"
    )

    return {
        "model_name": name,
        "accuracy": float(acc),
        "precision_weighted": float(prec_w),
        "recall_weighted": float(rec_w),
        "f1_weighted": float(f1_w),
        "precision_macro": float(prec_m),
        "recall_macro": float(rec_m),
        "f1_macro": float(f1_m),
        "roc_auc": float(auc),
        "train_time_sec": float(train_time),
        "inference_latency_ms": float(infer_latency_ms),
        "confusion_matrix": cm,
    }


def synthesize_novel_zero_day_flows(df_benign_norm, n_samples=500):
    """
    Create realistic unseen Zero-Day encrypted attack vectors never present in training:
    - Slowloris-over-TLS
    - Encrypted C2 Exfiltration Tunnel
    """
    rng = np.random.default_rng(123)
    base = (
        df_benign_norm.sample(n=n_samples, replace=True, random_state=123)
        .astype(np.float64)
        .copy()
        .reset_index(drop=True)
    )
    half = n_samples // 2

    # 1. Slowloris-over-TLS
    base.loc[: half - 1, "Flow_Duration"] = rng.uniform(6e7, 1.2e8, size=half)
    base.loc[: half - 1, "Flow_IAT_Mean"] = rng.uniform(5e6, 1.5e7, size=half)
    base.loc[: half - 1, "Flow_Packets_s"] = rng.uniform(0.05, 0.5, size=half)
    base.loc[: half - 1, "Fwd_Packet_Length_Mean"] = rng.uniform(12, 48, size=half)
    base.loc[: half - 1, "Total_Backward_Packets"] = rng.integers(0, 2, size=half)
    base.loc[: half - 1, "PSH_Flag_Count"] = rng.integers(20, 60, size=half)

    # 2. Encrypted C2 Exfiltration Tunnel
    base.loc[half:, "Destination_Port"] = rng.choice([8443, 4444, 53, 8888], size=n_samples - half)
    base.loc[half:, "Total_Fwd_Packets"] = rng.integers(500, 1500, size=n_samples - half)
    base.loc[half:, "Total_Backward_Packets"] = rng.integers(5, 25, size=n_samples - half)
    base.loc[half:, "Total_Length_of_Fwd_Packets"] = rng.uniform(5e5, 2e6, size=n_samples - half)
    base.loc[half:, "Fwd_Packet_Length_Mean"] = rng.uniform(1300, 1480, size=n_samples - half)
    base.loc[half:, "Packet_Length_Variance"] = rng.uniform(0.5, 20.0, size=n_samples - half)
    base.loc[half:, "Down_Up_Ratio"] = rng.uniform(0.01, 0.05, size=n_samples - half)
    base.loc[half:, "Flow_Bytes_s"] = rng.uniform(3e5, 1.5e6, size=n_samples - half)
    return base


def save_live_holdout_sample(df_raw_test, y_test_labels, label_col, out_csv_path, seed=42):
    """Save 240 unseen held-out real Kaggle flows with canonical 'Label' column."""
    df_tmp = df_raw_test.copy().reset_index(drop=True)
    # Remove raw 'Attack Type' and write clean canonical 'Label' column
    if label_col in df_tmp.columns and label_col != "Label":
        df_tmp = df_tmp.drop(columns=[label_col])
    if "_canonical_label" in df_tmp.columns:
        df_tmp = df_tmp.drop(columns=["_canonical_label"])
    df_tmp["Label"] = y_test_labels

    parts = []
    for cls_name, quota in LIVE_SAMPLE_QUOTAS.items():
        grp = df_tmp[df_tmp["Label"] == cls_name]
        take = min(len(grp), quota)
        parts.append(grp.sample(n=take, random_state=seed))

    df_live = pd.concat(parts, ignore_index=True).sample(frac=1.0, random_state=seed).reset_index(drop=True)
    df_live.to_csv(out_csv_path, index=False)
    print(f"[6/6] Saved {len(df_live)} unseen held-out real flows -> {out_csv_path}")
    print(f"      Live sample distribution: {dict(Counter(df_live['Label']))}")


def generate_real_generalization_report(saved_dir, base_dir):
    """
    Build saved_models/generalization_report.json from real-trained production models
    evaluated on unseen real CIC-IDS2017 holdout, real Kaggle cross-dataset benchmarks
    (Friday DDoS, UNSW-NB15, CSE-CIC-IDS2018), and real adversarial timing/padding drift.
    """
    scaler = joblib.load(os.path.join(saved_dir, "scaler.joblib"))
    le = joblib.load(os.path.join(saved_dir, "label_encoder.joblib"))

    short_to_full = {
        "DeepFlowGuardNet": "DeepFlowGuardNet (Self-Model)",
        "Random Forest": "Random Forest",
        "XGBoost": "XGBoost",
        "LightGBM": "LightGBM",
        "MLP": "MLP (Scikit-Learn)",
        "Logistic Regression": "Logistic Regression (Baseline)",
    }
    models = {
        short: joblib.load(os.path.join(saved_dir, MODEL_FILENAMES[full]))
        for short, full in short_to_full.items()
    }

    report = {}

    # 1. Real CIC-IDS2017 Holdout (240 unseen real Kaggle flows)
    live_csv = os.path.join(base_dir, "data", "real_cicids2017_live_sample.csv")
    df_holdout = pd.read_csv(live_csv)
    df_holdout_norm, _ = map_and_normalize_dataframe(df_holdout)
    X_holdout = df_holdout_norm[CANONICAL_FEATURES].copy()
    y_holdout = le.transform(df_holdout["Label"].astype(str).apply(normalize_ground_truth_label))
    X_holdout_scaled = scaler.transform(X_holdout)

    report["CIC-IDS2017 Baseline (Holdout)"] = {}
    for short, clf in models.items():
        t0 = time.perf_counter()
        yp = clf.predict(X_holdout_scaled)
        lat_ms = ((time.perf_counter() - t0) / max(len(X_holdout_scaled), 1)) * 1000.0
        report["CIC-IDS2017 Baseline (Holdout)"][short] = {
            "accuracy": round(float(accuracy_score(y_holdout, yp)), 4),
            "weighted_f1": round(float(f1_score(y_holdout, yp, average="weighted", zero_division=0)), 4),
            "macro_f1": round(float(f1_score(y_holdout, yp, average="macro", zero_division=0)), 4),
            "latency_ms": round(float(lat_ms), 4),
        }

    # 2-4. Cross-dataset real Kaggle zero-shot scores from results/paper_experiment_*.json
    results_dir = os.path.join(base_dir, "results")
    cross_sources = [
        ("CIC-IDS2017 Friday DDoS (Real Kaggle)", "paper_experiment_Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.json"),
        ("UNSW-NB15 Cross-Domain", "paper_experiment_UNSW_NB15_testing-set.json"),
        ("CSE-CIC-IDS2018 Cross-Year (Real Kaggle)", "paper_experiment_02-16-2018.json"),
    ]
    full_to_short = {v: k for k, v in short_to_full.items()}
    for scenario_name, fname in cross_sources:
        fpath = os.path.join(results_dir, fname)
        if not os.path.exists(fpath):
            continue
        with open(fpath, "r", encoding="utf-8") as fh:
            exp = json.load(fh)
        report[scenario_name] = {}
        for row in exp.get("zero_shot_models", []):
            short = full_to_short.get(row.get("model_name"))
            if not short:
                continue
            report[scenario_name][short] = {
                "accuracy": round(float(row.get("accuracy", 0.0)) / 100.0, 4),
                "weighted_f1": round(float(row.get("f1_weighted", 0.0)) / 100.0, 4),
                "macro_f1": round(float(row.get("f1_macro", 0.0)) / 100.0, 4),
                "latency_ms": round(float(row.get("latency_ms", 0.0)), 4),
            }

    # 5-7. Adversarial timing jitter & TLS padding stress tests on real CIC-IDS2017 holdout
    rng = np.random.default_rng(42)
    X_base = X_holdout.astype(np.float64).copy()

    X_j20 = X_base.copy()
    f20 = rng.uniform(0.80, 1.25, size=len(X_j20))
    X_j20["Flow_Duration"] *= f20
    X_j20["Flow_IAT_Mean"] *= f20
    X_j20["Flow_Packets_s"] /= f20
    X_j20_s = scaler.transform(X_j20)

    X_j40 = X_base.copy()
    f40 = rng.uniform(0.60, 1.60, size=len(X_j40))
    X_j40["Flow_Duration"] *= f40
    X_j40["Flow_IAT_Mean"] *= f40
    X_j40["Flow_Packets_s"] /= f40
    X_j40_s = scaler.transform(X_j40)

    X_pad = X_base.copy()
    fpad = rng.uniform(1.00, 1.30, size=len(X_pad))
    X_pad["Packet_Length_Variance"] *= fpad
    X_pad["Fwd_Packet_Length_Mean"] *= fpad
    X_pad_s = scaler.transform(X_pad)

    for scenario_name, X_pert in [
        ("Adversarial Jitter (20% Timing Drift)", X_j20_s),
        ("Adversarial Jitter (40% Heavy Drift)", X_j40_s),
        ("TLS Padding Perturbation (+20% Length Morphing)", X_pad_s),
    ]:
        report[scenario_name] = {}
        for short, clf in models.items():
            yp = clf.predict(X_pert)
            report[scenario_name][short] = {
                "accuracy": round(float(accuracy_score(y_holdout, yp)), 4),
                "weighted_f1": round(float(f1_score(y_holdout, yp, average="weighted", zero_division=0)), 4),
            }

    out_path = os.path.join(saved_dir, "generalization_report.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2)
    print(f"[OK] Saved real-trained generalization report ({len(report)} scenarios) -> {out_path}")
    return report


def main():
    parser = argparse.ArgumentParser(description="Train FlowGuard production models on real Kaggle CIC-IDS2017.")
    parser.add_argument("--report-only", action="store_true", help="Only regenerate saved_models/generalization_report.json")
    args = parser.parse_args()

    saved_dir = os.path.join(BASE_DIR, "saved_models")
    os.makedirs(saved_dir, exist_ok=True)
    if args.report_only:
        generate_real_generalization_report(saved_dir, BASE_DIR)
        return

    torch.manual_seed(42)
    np.random.seed(42)

    data_path = os.path.join(BASE_DIR, "data", "cicids2017_cleaned.csv")

    # 1. Stratified real sample (~60k flows)
    df_raw, label_col = load_stratified_real_cicids2017(data_path, seed=42)

    # 2. Universal mapper normalization
    print("\n[2/6] Normalizing 35 canonical features via universal_mapper...")
    df_norm, mapping_report = map_and_normalize_dataframe(df_raw)
    print(
        f"      Matched {mapping_report['matched_from_file']}/{mapping_report['total_features']} features "
        f"({mapping_report['imputed_defaults']} defaults imputed)"
    )

    # 3. Stratified 75% train / 25% test split
    le = LabelEncoder()
    y_all = le.fit_transform(df_raw["_canonical_label"].values)
    idx_all = np.arange(len(df_raw))
    idx_train, idx_test = train_test_split(
        idx_all, test_size=0.25, random_state=42, stratify=y_all
    )

    X_train_df = df_norm.iloc[idx_train][CANONICAL_FEATURES].reset_index(drop=True)
    X_test_df = df_norm.iloc[idx_test][CANONICAL_FEATURES].reset_index(drop=True)
    y_train = y_all[idx_train]
    y_test = y_all[idx_test]

    # Fit StandardScaler strictly on train split (preserving feature names)
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train_df)
    X_test_scaled = scaler.transform(X_test_df)

    joblib.dump(scaler, os.path.join(saved_dir, "scaler.joblib"))
    joblib.dump(le, os.path.join(saved_dir, "label_encoder.joblib"))
    print(f"[3/6] Split: {len(y_train):,} train / {len(y_test):,} test | Classes: {le.classes_.tolist()}")

    # 4. Train all 6 production models
    print("\n[4/6] Training all 6 production models on real Kaggle CIC-IDS2017...")
    models = {
        "DeepFlowGuardNet (Self-Model)": FlowGuardNetClassifier(
            input_dim=len(CANONICAL_FEATURES),
            num_classes=len(le.classes_),
            epochs=18,
            batch_size=128,
            lr=0.001,
        ),
        "Random Forest": RandomForestClassifier(
            n_estimators=150,
            max_depth=18,
            random_state=42,
            n_jobs=-1,
        ),
        "XGBoost": XGBClassifier(
            n_estimators=150,
            max_depth=6,
            learning_rate=0.1,
            eval_metric="mlogloss",
            random_state=42,
            n_jobs=-1,
        ),
        "LightGBM": LGBMClassifier(
            n_estimators=150,
            max_depth=8,
            learning_rate=0.1,
            random_state=42,
            n_jobs=-1,
            verbose=-1,
        ),
        "MLP (Scikit-Learn)": MLPClassifier(
            hidden_layer_sizes=(128, 64),
            max_iter=80,
            early_stopping=True,
            random_state=42,
        ),
        "Logistic Regression (Baseline)": LogisticRegression(
            max_iter=600,
            random_state=42,
        ),
    }

    benchmark_results = {}
    feature_importances = {}

    for name, clf in models.items():
        metrics = evaluate_model(name, clf, X_train_scaled, y_train, X_test_scaled, y_test)
        benchmark_results[name] = metrics

        save_path = os.path.join(saved_dir, MODEL_FILENAMES[name])
        joblib.dump(clf, save_path)
        print(f"      Saved -> {save_path}")

        if hasattr(clf, "feature_importances_"):
            feature_importances[name] = dict(
                zip(CANONICAL_FEATURES, [float(v) for v in clf.feature_importances_.tolist()])
            )

    benchmark_meta = {
        "dataset_source": "Kaggle CIC-IDS2017 (Real, 60k stratified)",
        "classes": le.classes_.tolist(),
        "feature_cols": CANONICAL_FEATURES,
        "results": benchmark_results,
        "feature_importances": feature_importances,
        "test_set_size": int(len(y_test)),
        "train_set_size": int(len(y_train)),
    }
    bm_path = os.path.join(saved_dir, "benchmark_metrics.json")
    with open(bm_path, "w", encoding="utf-8") as fh:
        json.dump(benchmark_meta, fh, indent=4)
    print(f"\n[OK] Saved benchmark metrics -> {bm_path}")

    # 5. Train Hybrid Zero-Day Detector strictly on real BENIGN training flows
    print("\n[5/6] Training HybridZeroDayDetector strictly on real BENIGN training flows...")
    benign_idx = int(np.where(le.classes_ == "BENIGN")[0][0])
    X_benign_tr_full = X_train_scaled[y_train == benign_idx]
    X_benign_tr, X_benign_val = train_test_split(X_benign_tr_full, test_size=0.15, random_state=42)

    t_zd = time.perf_counter()
    detector = HybridZeroDayDetector(
        input_dim=len(CANONICAL_FEATURES),
        latent_dim=6,
        epochs=20,
        batch_size=128,
        lr=0.002,
    )
    detector.fit(X_benign_tr, X_benign_val)
    zd_train_sec = time.perf_counter() - t_zd
    print(
        f"      Trained on {len(X_benign_tr):,} BENIGN flows in {zd_train_sec:.2f}s | "
        f"AE p50={detector.ae_p50:.5f}, p95={detector.ae_p95:.5f}, p99={detector.ae_p99:.5f}"
    )

    # Evaluate on held-out real BENIGN vs held-out real attacks
    X_benign_test = X_test_scaled[y_test == benign_idx]
    X_attack_test_all = X_test_scaled[y_test != benign_idx]
    rng = np.random.default_rng(42)
    atk_sample_idx = rng.choice(
        len(X_attack_test_all), size=min(len(X_benign_test), len(X_attack_test_all)), replace=False
    )
    X_attack_test = X_attack_test_all[atk_sample_idx]

    X_eval = np.vstack([X_benign_test, X_attack_test])
    y_eval = np.concatenate([np.zeros(len(X_benign_test)), np.ones(len(X_attack_test))])

    scores_known = detector.score_batch(X_eval)
    ae_auc_known = float(roc_auc_score(y_eval, scores_known["ae_score"]))
    if_auc_known = float(roc_auc_score(y_eval, scores_known["iforest_score"]))
    hyb_auc_known = float(roc_auc_score(y_eval, scores_known["hybrid_score"]))
    hyb_pred = scores_known["is_anomaly"].astype(int)
    hyb_f1 = float(f1_score(y_eval, hyb_pred, zero_division=0))
    hyb_prec = float(precision_score(y_eval, hyb_pred, zero_division=0))
    hyb_rec = float(recall_score(y_eval, hyb_pred, zero_division=0))
    print(
        f"      [Held-out Real Attacks] AE AUC={ae_auc_known:.4f} | IF AUC={if_auc_known:.4f} | "
        f"Hybrid AUC={hyb_auc_known:.4f} | F1={hyb_f1:.4f} | P={hyb_prec:.4f} | R={hyb_rec:.4f}"
    )

    # Evaluate on novel Slowloris-over-TLS + Encrypted C2 Exfiltration vectors
    df_benign_test_norm = X_test_df.loc[y_test == benign_idx].reset_index(drop=True)
    df_zeroday = synthesize_novel_zero_day_flows(df_benign_test_norm, n_samples=500)
    X_zeroday = scaler.transform(df_zeroday[CANONICAL_FEATURES])
    n_b_zd = min(500, len(X_benign_test))
    X_zd_eval = np.vstack([X_benign_test[:n_b_zd], X_zeroday])
    y_zd_eval = np.concatenate([np.zeros(n_b_zd), np.ones(len(X_zeroday))])

    scores_zd = detector.score_batch(X_zd_eval)
    zd_ae_auc = float(roc_auc_score(y_zd_eval, scores_zd["ae_score"]))
    zd_if_auc = float(roc_auc_score(y_zd_eval, scores_zd["iforest_score"]))
    zd_hyb_auc = float(roc_auc_score(y_zd_eval, scores_zd["hybrid_score"]))
    zd_recall = float(recall_score(y_zd_eval, scores_zd["is_anomaly"].astype(int), zero_division=0))
    print(
        f"      [Novel Zero-Day Vectors] AE AUC={zd_ae_auc:.4f} | IF AUC={zd_if_auc:.4f} | "
        f"Hybrid AUC={zd_hyb_auc:.4f} | Recall={zd_recall:.4f}"
    )

    # Sanity-check the 2 test-suite zero-day probes (Slowloris-TLS & C2 Exfil)
    probe_df = pd.DataFrame(
        [
            {
                "Destination_Port": 8443,
                "Flow_Duration": 95000000.0,
                "Flow_IAT_Mean": 9500000.0,
                "Flow_Packets_s": 0.15,
                "Fwd_Packet_Length_Mean": 24.0,
                "Total_Fwd_Packets": 40,
                "Total_Backward_Packets": 1,
                "PSH_Flag_Count": 38,
                "Down_Up_Ratio": 0.02,
            },
            {
                "Destination_Port": 4444,
                "Flow_Duration": 1200000.0,
                "Total_Fwd_Packets": 1200,
                "Total_Backward_Packets": 10,
                "Total_Length_of_Fwd_Packets": 1700000.0,
                "Fwd_Packet_Length_Mean": 1420.0,
                "Packet_Length_Variance": 5.0,
                "Flow_Bytes_s": 1400000.0,
                "Down_Up_Ratio": 0.01,
            },
        ]
    )
    probe_norm, _ = map_and_normalize_dataframe(probe_df)
    probe_scores = detector.score_batch(scaler.transform(probe_norm[CANONICAL_FEATURES]))
    print(
        f"      [Probe Check] Slowloris-TLS hybrid={probe_scores['hybrid_score'][0]:.2f} "
        f"(AE={probe_scores['ae_score'][0]:.2f}, IF={probe_scores['iforest_score'][0]:.2f}) | "
        f"C2-Exfil hybrid={probe_scores['hybrid_score'][1]:.2f} "
        f"(AE={probe_scores['ae_score'][1]:.2f}, IF={probe_scores['iforest_score'][1]:.2f})"
    )

    zd_model_path = os.path.join(saved_dir, "zero_day_detector.joblib")
    joblib.dump(detector, zd_model_path)

    anomaly_metrics = {
        "dataset_source": "Kaggle CIC-IDS2017 (Real, BENIGN-only)",
        "architecture": {
            "autoencoder": "PyTorch Deep Bottleneck Autoencoder (35 -> 24 -> 12 -> 6 -> 12 -> 24 -> 35)",
            "isolation_forest": "IsolationForest (n_estimators=200, max_samples=256, contamination=0.02)",
            "fusion_formula": "0.60 * Autoencoder_Score + 0.40 * IsolationForest_Score",
            "training_samples_benign_only": int(len(X_benign_tr)),
            "train_time_sec": round(float(zd_train_sec), 2),
        },
        "calibration": {
            "ae_mse_p50": round(float(detector.ae_p50), 5),
            "ae_mse_p95": round(float(detector.ae_p95), 5),
            "ae_mse_p99": round(float(detector.ae_p99), 5),
            "anomaly_threshold_score": 65.0,
        },
        "training_loss_curve": detector.training_loss_history,
        "unseen_attack_eval": {
            "autoencoder_roc_auc": round(ae_auc_known, 4),
            "iforest_roc_auc": round(if_auc_known, 4),
            "hybrid_roc_auc": round(hyb_auc_known, 4),
            "hybrid_f1": round(hyb_f1, 4),
            "hybrid_precision": round(hyb_prec, 4),
            "hybrid_recall": round(hyb_rec, 4),
        },
        "novel_zero_day_eval": {
            "vectors": ["Slowloris-over-TLS", "Encrypted C2 Exfiltration Tunnel"],
            "autoencoder_roc_auc": round(zd_ae_auc, 4),
            "iforest_roc_auc": round(zd_if_auc, 4),
            "hybrid_roc_auc": round(zd_hyb_auc, 4),
            "zero_day_recall": round(zd_recall, 4),
        },
    }
    am_path = os.path.join(saved_dir, "anomaly_metrics.json")
    with open(am_path, "w", encoding="utf-8") as fh:
        json.dump(anomaly_metrics, fh, indent=2)
    print(f"[OK] Saved zero-day detector -> {zd_model_path} and metrics -> {am_path}")

    # 6. Save 240-row unseen held-out live sample CSV
    live_csv_path = os.path.join(BASE_DIR, "data", "real_cicids2017_live_sample.csv")
    df_raw_test = df_raw.iloc[idx_test].reset_index(drop=True)
    y_test_str = le.inverse_transform(y_test)
    save_live_holdout_sample(df_raw_test, y_test_str, label_col, live_csv_path, seed=42)

    # 7. Refresh generalization_report.json on real holdout + Kaggle cross-domain + adversarial drift
    generate_real_generalization_report(saved_dir, BASE_DIR)

    print("\n[ALL DONE] Real Kaggle CIC-IDS2017 production training complete!")


if __name__ == "__main__":
    main()
