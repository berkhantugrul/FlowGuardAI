"""
FlowGuard NDR — Publication-Grade Final Experiment & Paper Benchmark Runner
Runs ALL ML/DL models, Custom Weighted Models, Unsupervised Zero-Day Detectors,
Real XAI (Integrated Gradients, TreeSHAP, SE-Attention, Counterfactuals),
and ALL available LLM Providers (Local RAG, On-Prem Ollama, Google Gemini)
on any real-world Kaggle / production CSV or PCAP file, saving structured results
for IEEE conference paper tables and slides.

Usage:
    python scripts/run_paper_experiment.py --input path/to/kaggle_real.csv
    python scripts/run_paper_experiment.py --input path/to/kaggle_real.csv --retrain-eval --gemini-key AIza... --ollama-model qwen2.5:3b
"""

import argparse
import datetime
import json
import os
import sys
import time
from collections import Counter

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, "models")
sys.path.append(BASE_DIR)
sys.path.append(MODELS_DIR)

import flowguard_net
import anomaly_detector
import custom_model_builder
sys.modules["flowguard_net"] = flowguard_net
sys.modules["anomaly_detector"] = anomaly_detector
sys.modules["custom_model_builder"] = custom_model_builder

from flowguard_net import FlowGuardNetClassifier
from anomaly_detector import HybridZeroDayDetector
from custom_model_builder import FEATURE_GROUPS, CustomWeightedFlowNet
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset


class _StudioInDomainWrapper:
    """Lightweight sklearn-style wrapper to evaluate StudioFlowNet Default & Tuned in-domain."""

    def __init__(self, num_classes, class_names, tuned=False):
        self.num_classes = num_classes
        self.class_names = class_names
        self.tuned = tuned
        self.net = None

    def fit(self, X, y):
        torch.manual_seed(42)
        np.random.seed(42)
        f2g = {f: gid for gid, feats in FEATURE_GROUPS.items() for f in feats}
        if self.tuned:
            gw = {"packet_sizes": 2.2, "timing_iat": 1.8, "port_structure": 1.6, "tcp_flags": 1.4, "rate_throughput": 1.2}
            init_fw = [gw.get(f2g.get(f, ""), 1.0) for f in CANONICAL_FEATURES]
            self.net = CustomWeightedFlowNet(
                input_dim=len(CANONICAL_FEATURES), num_classes=self.num_classes,
                hidden_dim_1=256, hidden_dim_2=128, activation="gelu", dropout=0.12,
                use_conv1d=True, use_attention=True, weight_init="kaiming",
                init_feature_weights=init_fw, lock_feature_weights=False,
            )
            cw_map = {"BENIGN": 1.0, "DDoS-HTTP_Flood": 1.1, "DDoS-SYN_Flood": 1.0, "PortScan": 1.0, "Web_Attack-BruteForce": 1.5, "Web_Attack-SQLi": 2.2}
            cw = torch.tensor([cw_map.get(c, 1.0) for c in self.class_names], dtype=torch.float32)
            epochs, lr, bs = 18, 0.0015, 256
        else:
            init_fw = [1.0] * len(CANONICAL_FEATURES)
            self.net = CustomWeightedFlowNet(
                input_dim=len(CANONICAL_FEATURES), num_classes=self.num_classes,
                hidden_dim_1=128, hidden_dim_2=64, activation="relu", dropout=0.20,
                use_conv1d=True, use_attention=True, weight_init="xavier",
                init_feature_weights=init_fw, lock_feature_weights=False,
            )
            cw = torch.ones(self.num_classes, dtype=torch.float32)
            epochs, lr, bs = 10, 0.001, 128

        criterion = nn.CrossEntropyLoss(weight=cw)
        opt = optim.AdamW(self.net.parameters(), lr=lr, weight_decay=1e-4)
        sched = optim.lr_scheduler.CosineAnnealingLR(opt, T_max=epochs)
        loader = DataLoader(TensorDataset(torch.tensor(X, dtype=torch.float32), torch.tensor(y, dtype=torch.long)), batch_size=bs, shuffle=True)
        self.net.train()
        for _ in range(epochs):
            for bx, by in loader:
                opt.zero_grad()
                loss = criterion(self.net(bx), by)
                loss.backward()
                opt.step()
            sched.step()
        self.net.eval()
        return self

    def predict_proba(self, X):
        self.net.eval()
        with torch.no_grad():
            return torch.softmax(self.net(torch.tensor(X, dtype=torch.float32)), dim=1).numpy()

    def predict(self, X):
        return np.argmax(self.predict_proba(X), axis=1)
from backend.universal_mapper import (
    CANONICAL_FEATURES,
    find_label_column,
    map_and_normalize_dataframe,
    normalize_ground_truth_label,
)
from backend.pcap_parser import parse_pcap_to_flows
from models.xai_engine import explain_flow
from llm.engine import (
    analyze_traffic_flow,
    chat_soc_analyst,
    detect_llm_providers,
    synthesize_campaign_report,
    test_llm_connection,
)


def load_real_dataset(input_path, max_rows=20000):
    ext = os.path.splitext(input_path)[1].lower()
    if ext in (".pcap", ".pcapng", ".cap"):
        df = parse_pcap_to_flows(input_path)
    else:
        df = pd.read_csv(input_path, low_memory=False, encoding_errors="replace")
    total_raw = len(df)
    label_col = find_label_column(df.columns)

    # Drop repeated embedded header rows (e.g. CSE-CIC-IDS2018 has rows where Label == 'Label')
    if label_col is not None:
        df = df[df[label_col].astype(str).str.strip().str.lower() != str(label_col).strip().lower()].reset_index(drop=True)

    if len(df) > max_rows:
        if label_col is not None:
            # Stratified downsample preserving rare attack classes (at least up to 300 rows per rare class)
            mapped = df[label_col].astype(str).apply(normalize_ground_truth_label)
            df = df.copy()
            df["_tmp_strat"] = mapped
            parts = []
            for cls_val, grp in df.groupby("_tmp_strat"):
                frac = max_rows / len(df)
                n_take = max(min(len(grp), 300), int(round(len(grp) * frac)))
                parts.append(grp.sample(n=min(len(grp), n_take), random_state=42))
            df = pd.concat(parts, ignore_index=True).drop(columns=["_tmp_strat"])
        else:
            df = df.sample(n=max_rows, random_state=42).reset_index(drop=True)

    return df, total_raw, label_col


def eval_models_dict(models_dict, X_scaled, y_true, label_encoder):
    rows = []
    n_classes = len(label_encoder.classes_)
    for m_name, clf in models_dict.items():
        t0 = time.perf_counter()
        y_pred = clf.predict(X_scaled)
        dt = time.perf_counter() - t0
        lat_ms = (dt / max(len(X_scaled), 1)) * 1000.0
        fps = len(X_scaled) / max(dt, 1e-6)

        row = {
            "model_name": m_name,
            "latency_ms": round(float(lat_ms), 4),
            "throughput_fps": int(round(fps)),
            "threats_detected": int(np.sum(label_encoder.inverse_transform(y_pred) != "BENIGN")),
            "total_evaluated": int(len(X_scaled)),
        }

        if y_true is not None:
            mask = y_true >= 0
            yt = y_true[mask]
            yp = y_pred[mask]
            row["accuracy"] = round(float(accuracy_score(yt, yp) * 100.0), 2)
            row["f1_weighted"] = round(float(f1_score(yt, yp, average="weighted", zero_division=0) * 100.0), 2)
            row["f1_macro"] = round(float(f1_score(yt, yp, average="macro", zero_division=0) * 100.0), 2)
            row["precision_weighted"] = round(float(precision_score(yt, yp, average="weighted", zero_division=0) * 100.0), 2)
            row["recall_weighted"] = round(float(recall_score(yt, yp, average="weighted", zero_division=0) * 100.0), 2)
            row["confusion_matrix"] = confusion_matrix(yt, yp, labels=list(range(n_classes))).tolist()
            # Binary attack-vs-benign metrics (very helpful when class taxonomies differ across Kaggle datasets)
            benign_idx = list(label_encoder.classes_).index("BENIGN")
            yt_bin = (yt != benign_idx).astype(int)
            yp_bin = (yp != benign_idx).astype(int)
            row["binary_attack_accuracy"] = round(float(accuracy_score(yt_bin, yp_bin) * 100.0), 2)
            row["binary_attack_f1"] = round(float(f1_score(yt_bin, yp_bin, zero_division=0) * 100.0), 2)
            row["binary_attack_recall"] = round(float(recall_score(yt_bin, yp_bin, zero_division=0) * 100.0), 2)
        rows.append(row)
    return rows


def run_retrain_benchmark(X_raw_df, y_valid, label_encoder):
    """
    Trains all 6 architectures directly on a 75/25 stratified split of the real dataset
    so the paper can report BOTH Zero-Shot Transfer and In-Domain Real-Data Benchmarks.
    """
    mask = y_valid >= 0
    X_clean = X_raw_df.loc[mask, CANONICAL_FEATURES].values
    y_clean = y_valid[mask]
    # Keep only classes with >= 4 samples for stratified split
    counts = Counter(y_clean)
    keep_classes = {c for c, cnt in counts.items() if cnt >= 4}
    keep_mask = np.array([v in keep_classes for v in y_clean])
    X_clean = X_clean[keep_mask]
    y_clean = y_clean[keep_mask]

    if len(set(y_clean)) < 2 or len(y_clean) < 40:
        return {"skipped": True, "reason": "Insufficient multi-class labeled samples for retrain split."}

    # Remap contiguous labels for XGBoost/PyTorch
    unique_cls = sorted(set(y_clean))
    remap = {old: new for new, old in enumerate(unique_cls)}
    y_contig = np.array([remap[v] for v in y_clean])
    class_names = [label_encoder.classes_[old] for old in unique_cls]

    X_tr, X_te, y_tr, y_te = train_test_split(X_clean, y_contig, test_size=0.25, random_state=42, stratify=y_contig)
    sc = StandardScaler()
    X_tr_s = sc.fit_transform(X_tr)
    X_te_s = sc.transform(X_te)

    fresh_models = {
        "DeepFlowGuardNet (Self-Model)": FlowGuardNetClassifier(input_dim=len(CANONICAL_FEATURES), num_classes=len(unique_cls), epochs=12, batch_size=128, lr=0.001),
        "StudioFlowNet-Default (Custom)": _StudioInDomainWrapper(len(unique_cls), class_names, tuned=False),
        "StudioFlowNet-Tuned (Custom)": _StudioInDomainWrapper(len(unique_cls), class_names, tuned=True),
        "Random Forest": RandomForestClassifier(n_estimators=120, max_depth=16, random_state=42, n_jobs=-1),
        "XGBoost": XGBClassifier(n_estimators=120, max_depth=6, learning_rate=0.1, random_state=42, n_jobs=-1, eval_metric="mlogloss"),
        "LightGBM": LGBMClassifier(n_estimators=120, max_depth=8, learning_rate=0.1, random_state=42, n_jobs=-1, verbose=-1),
        "MLP (Scikit-Learn)": MLPClassifier(hidden_layer_sizes=(128, 64), max_iter=40, random_state=42),
        "Logistic Regression (Baseline)": LogisticRegression(max_iter=500, random_state=42),
    }

    retrain_rows = []
    for m_name, clf in fresh_models.items():
        t0 = time.perf_counter()
        clf.fit(X_tr_s, y_tr)
        train_sec = time.perf_counter() - t0

        t1 = time.perf_counter()
        yp = clf.predict(X_te_s)
        lat_ms = ((time.perf_counter() - t1) / max(len(X_te_s), 1)) * 1000.0

        auc = None
        if hasattr(clf, "predict_proba"):
            try:
                probs = clf.predict_proba(X_te_s)
                if len(unique_cls) == 2:
                    auc = float(roc_auc_score(y_te, probs[:, 1]))
                else:
                    auc = float(roc_auc_score(y_te, probs, multi_class="ovr", average="macro"))
            except Exception:
                auc = None

        retrain_rows.append({
            "model_name": m_name,
            "accuracy": round(float(accuracy_score(y_te, yp) * 100.0), 2),
            "f1_weighted": round(float(f1_score(y_te, yp, average="weighted", zero_division=0) * 100.0), 2),
            "f1_macro": round(float(f1_score(y_te, yp, average="macro", zero_division=0) * 100.0), 2),
            "precision_weighted": round(float(precision_score(y_te, yp, average="weighted", zero_division=0) * 100.0), 2),
            "recall_weighted": round(float(recall_score(y_te, yp, average="weighted", zero_division=0) * 100.0), 2),
            "roc_auc": round(auc, 4) if auc is not None else None,
            "train_time_sec": round(float(train_sec), 2),
            "latency_ms": round(float(lat_ms), 4),
        })

    # Also evaluate freshly trained benign-only Zero-Day detector on real data
    zd_real = None
    if "BENIGN" in class_names:
        b_idx = class_names.index("BENIGN")
        X_b_tr = X_tr_s[y_tr == b_idx]
        if len(X_b_tr) >= 50 and np.sum(y_te != b_idx) >= 10:
            zd_fresh = HybridZeroDayDetector(input_dim=len(CANONICAL_FEATURES), latent_dim=6, epochs=15, batch_size=128)
            zd_fresh.fit(X_b_tr)
            sc_out = zd_fresh.score_batch(X_te_s)
            y_bin = (y_te != b_idx).astype(int)
            zd_real = {
                "benign_train_samples": int(len(X_b_tr)),
                "autoencoder_roc_auc": round(float(roc_auc_score(y_bin, sc_out["ae_score"])), 4),
                "iforest_roc_auc": round(float(roc_auc_score(y_bin, sc_out["iforest_score"])), 4),
                "hybrid_roc_auc": round(float(roc_auc_score(y_bin, sc_out["hybrid_score"])), 4),
                "hybrid_f1": round(float(f1_score(y_bin, sc_out["is_anomaly"].astype(int), zero_division=0)), 4),
                "hybrid_recall": round(float(recall_score(y_bin, sc_out["is_anomaly"].astype(int), zero_division=0)), 4),
            }

    return {
        "train_samples": int(len(X_tr)),
        "test_samples": int(len(X_te)),
        "classes_evaluated": class_names,
        "models": retrain_rows,
        "zero_day_retrained": zd_real,
    }


def write_markdown_summary(report, md_path):
    lines = [
        f"# FlowGuard NDR — Paper Experiment Summary",
        f"- **Timestamp:** {report['timestamp']}",
        f"- **Input Dataset:** `{report['dataset']['input_file']}` ({report['dataset']['raw_rows']:,} raw rows -> {report['dataset']['evaluated_rows']:,} evaluated)",
        f"- **Mapped Features:** {report['dataset']['matched_features']} / 35 canonical features",
        f"- **Label Column:** `{report['dataset']['label_column']}` | Distribution: `{report['dataset']['canonical_class_distribution']}`",
        "",
        "## Table 1 — Pre-Trained Models (Zero-Shot Transfer Evaluation)",
        "| Model | Multi-Class Acc (%) | Weighted F1 (%) | Macro F1 (%) | Binary Attack F1 (%) | Latency (ms/flow) | Throughput (fps) |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for r in report["zero_shot_models"]:
        lines.append(
            f"| {r['model_name']} | {r.get('accuracy', 'N/A')} | {r.get('f1_weighted', 'N/A')} | "
            f"{r.get('f1_macro', 'N/A')} | {r.get('binary_attack_f1', 'N/A')} | {r['latency_ms']:.4f} | {r['throughput_fps']:,} |"
        )

    if report.get("in_domain_retrained") and not report["in_domain_retrained"].get("skipped"):
        rd = report["in_domain_retrained"]
        lines += [
            "",
            f"## Table 2 — In-Domain Real-Data Benchmark (75/25 Split: {rd['train_samples']:,} train / {rd['test_samples']:,} test)",
            "| Model | Accuracy (%) | Weighted F1 (%) | Macro F1 (%) | ROC-AUC | Train Time (s) | Latency (ms/flow) |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
        for r in rd["models"]:
            lines.append(
                f"| {r['model_name']} | {r['accuracy']} | {r['f1_weighted']} | {r['f1_macro']} | "
                f"{r.get('roc_auc', 'N/A')} | {r['train_time_sec']} | {r['latency_ms']:.4f} |"
            )

    zd = report.get("zero_day_evaluation") or {}
    lines += [
        "",
        "## Table 3 — Unsupervised Zero-Day Detection (Deep Autoencoder + Isolation Forest)",
        f"- Pre-trained Hybrid Anomaly Rate: **{zd.get('anomalies_detected', 0)}** / {report['dataset']['evaluated_rows']} (Mean score: **{zd.get('mean_hybrid_score', 0)}/100**)",
    ]
    if zd.get("hybrid_roc_auc") is not None:
        lines.append(
            f"- Pre-trained Zero-Shot Binary ROC-AUC: Autoencoder **{zd['autoencoder_roc_auc']}**, Isolation Forest **{zd['iforest_roc_auc']}**, Hybrid **{zd['hybrid_roc_auc']}** (F1: **{zd['hybrid_f1']}**)"
        )
    if (report.get("in_domain_retrained") or {}).get("zero_day_retrained"):
        zdr = report["in_domain_retrained"]["zero_day_retrained"]
        lines.append(
            f"- Retrained Benign-Only ROC-AUC on Real Data: Autoencoder **{zdr['autoencoder_roc_auc']}**, Isolation Forest **{zdr['iforest_roc_auc']}**, Hybrid **{zdr['hybrid_roc_auc']}** (Recall: **{zdr['hybrid_recall']}**)"
        )

    xai = report.get("xai_benchmark") or {}
    lines += [
        "",
        "## Table 4 — Real XAI Benchmark (Integrated Gradients, Exact TreeSHAP, SE-Attention, Counterfactuals)",
        f"- Flows Explained: **{xai.get('samples_explained', 0)}**",
        f"- Mean Integrated Gradients Completeness Error (Delta): **{xai.get('mean_ig_completeness_error', 'N/A')}**",
        f"- Mean Active SE-Attention Channels (>0.5): **{xai.get('mean_se_active_channels', 'N/A')} / 64**",
        f"- Counterfactual Flip Success Rate: **{xai.get('counterfactual_success_rate_pct', 'N/A')}%** (Mean L1 z-distance: **{xai.get('mean_cf_l1_distance', 'N/A')}**)",
        f"- Mean XAI Compute Time: **{xai.get('mean_xai_ms', 'N/A')} ms/flow**",
    ]

    lines += [
        "",
        "## Table 5 — LLM & RAG Provider Benchmark",
        "| Provider | Status | Model Used | Latency (ms) | RAG Top Similarity |",
        "|---|---|---|---:|---:|",
    ]
    for p in report.get("llm_benchmark", []):
        lines.append(
            f"| {p['provider']} | {'OK' if p['ok'] else 'FALLBACK/OFFLINE'} | {p.get('model') or p.get('source')} | {p['latency_ms']} | {p.get('top_rag_similarity', 'N/A')} |"
        )

    os.makedirs(os.path.dirname(md_path), exist_ok=True)
    with open(md_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")


def main():
    parser = argparse.ArgumentParser(description="Run full FlowGuard paper experiment on a real CSV/PCAP dataset.")
    parser.add_argument("--input", required=True, help="Path to CSV or PCAP traffic dataset")
    parser.add_argument("--max-rows", type=int, default=15000, help="Max rows to evaluate (stratified)")
    parser.add_argument("--retrain-eval", action="store_true", help="Also run 75/25 in-domain retrain benchmark on the real dataset")
    parser.add_argument("--gemini-key", default=os.environ.get("GEMINI_API_KEY"), help="Optional Google Gemini API key")
    parser.add_argument("--gemini-model", default="gemini-3.5-flash-lite", help="Gemini model ID")
    parser.add_argument("--ollama-url", default="http://127.0.0.1:11434", help="Ollama daemon URL")
    parser.add_argument("--ollama-model", default="qwen2.5:3b", help="Ollama local model")
    parser.add_argument("--out-dir", default=os.path.join(BASE_DIR, "results"), help="Output directory for JSON and Markdown tables")
    args = parser.parse_args()

    saved_dir = os.path.join(BASE_DIR, "saved_models")
    scaler = joblib.load(os.path.join(saved_dir, "scaler.joblib"))
    le = joblib.load(os.path.join(saved_dir, "label_encoder.joblib"))
    zd_detector = joblib.load(os.path.join(saved_dir, "zero_day_detector.joblib"))

    models_dict = {
        "DeepFlowGuardNet (Self-Model)": joblib.load(os.path.join(saved_dir, "deepflowguardnet_self_model.joblib")),
        "Random Forest": joblib.load(os.path.join(saved_dir, "random_forest.joblib")),
        "XGBoost": joblib.load(os.path.join(saved_dir, "xgboost.joblib")),
        "LightGBM": joblib.load(os.path.join(saved_dir, "lightgbm.joblib")),
        "MLP (Scikit-Learn)": joblib.load(os.path.join(saved_dir, "mlp_scikit_learn.joblib")),
        "Logistic Regression (Baseline)": joblib.load(os.path.join(saved_dir, "logistic_regression_baseline.joblib")),
    }
    # Also include any saved custom models from Model Studio
    cm_dir = os.path.join(saved_dir, "custom_models")
    if os.path.isdir(cm_dir):
        for fn in sorted(os.listdir(cm_dir)):
            if fn.endswith(".json"):
                with open(os.path.join(cm_dir, fn), "r", encoding="utf-8") as fh:
                    meta = json.load(fh)
                jpath = os.path.join(cm_dir, f"{meta['model_id']}.joblib")
                if os.path.exists(jpath):
                    models_dict[meta["display_name"]] = joblib.load(jpath)

    print(f"[1/5] Loading dataset: {args.input}")
    df_raw, raw_rows, label_col = load_real_dataset(args.input, max_rows=args.max_rows)
    df_norm, mapping_report = map_and_normalize_dataframe(df_raw)
    X_scaled = scaler.transform(df_norm[CANONICAL_FEATURES])

    y_true = None
    canonical_dist = {}
    if label_col is not None:
        mapped_labels = df_raw[label_col].astype(str).apply(normalize_ground_truth_label)
        canonical_dist = dict(Counter(mapped_labels))
        valid_set = set(le.classes_)
        y_true = np.array([le.transform([v])[0] if v in valid_set else -1 for v in mapped_labels])
        if np.sum(y_true >= 0) < 0.3 * len(df_raw):
            y_true = None

    print(f"[2/5] Evaluating {len(models_dict)} pre-trained models on {len(X_scaled):,} flows...")
    zero_shot_rows = eval_models_dict(models_dict, X_scaled, y_true, le)

    print("[3/5] Evaluating Unsupervised Zero-Day Detector...")
    zd_scores = zd_detector.score_batch(X_scaled)
    zd_eval = {
        "anomalies_detected": int(np.sum(zd_scores["is_anomaly"])),
        "mean_hybrid_score": round(float(np.mean(zd_scores["hybrid_score"])), 2),
        "p95_ae_mse": round(float(np.percentile(zd_scores["ae_mse"], 95)), 5),
    }
    if y_true is not None:
        benign_idx = list(le.classes_).index("BENIGN")
        mask = y_true >= 0
        y_bin = (y_true[mask] != benign_idx).astype(int)
        if len(set(y_bin)) == 2:
            zd_eval["autoencoder_roc_auc"] = round(float(roc_auc_score(y_bin, zd_scores["ae_score"][mask])), 4)
            zd_eval["iforest_roc_auc"] = round(float(roc_auc_score(y_bin, zd_scores["iforest_score"][mask])), 4)
            zd_eval["hybrid_roc_auc"] = round(float(roc_auc_score(y_bin, zd_scores["hybrid_score"][mask])), 4)
            zd_eval["hybrid_f1"] = round(float(f1_score(y_bin, zd_scores["is_anomaly"][mask].astype(int), zero_division=0)), 4)

    print("[4/5] Running Real XAI Benchmark (10 sample flows)...")
    sample_indices = list(range(min(10, len(X_scaled))))
    ig_errs, se_active, cf_flips, cf_l1s, xai_ms_list = [], [], [], [], []
    for i in sample_indices:
        t0 = time.perf_counter()
        x_res = explain_flow(
            flow_raw_dict=df_norm.iloc[i].to_dict(),
            x_scaled_1d=X_scaled[i],
            scaler=scaler,
            label_encoder=le,
            feature_names=CANONICAL_FEATURES,
            models_dict=models_dict,
            zero_day_detector=zd_detector,
        )
        xai_ms_list.append((time.perf_counter() - t0) * 1000.0)
        if x_res.get("completeness_error") is not None:
            ig_errs.append(x_res["completeness_error"])
        if x_res.get("se_attention"):
            se_active.append(x_res["se_attention"]["active_channels_gt_05"])
        if x_res.get("counterfactual"):
            cf_flips.append(1 if x_res["counterfactual"]["achieved"] else 0)
            cf_l1s.append(x_res["counterfactual"]["l1_distance_zscore"])

    xai_bench = {
        "samples_explained": len(sample_indices),
        "mean_ig_completeness_error": round(float(np.mean(ig_errs)), 5) if ig_errs else None,
        "mean_se_active_channels": round(float(np.mean(se_active)), 1) if se_active else None,
        "counterfactual_success_rate_pct": round(float(np.mean(cf_flips) * 100.0), 1) if cf_flips else None,
        "mean_cf_l1_distance": round(float(np.mean(cf_l1s)), 3) if cf_l1s else None,
        "mean_xai_ms": round(float(np.mean(xai_ms_list)), 1) if xai_ms_list else None,
    }

    retrain_report = None
    if args.retrain_eval and y_true is not None:
        print("[4b/5] Running 75/25 In-Domain Real-Data Retrain Benchmark (all 6 models + Zero-Day)...")
        retrain_report = run_retrain_benchmark(df_norm, y_true, le)

    print("[5/5] Benchmarking LLM & RAG Providers (Local RAG, Ollama, Gemini)...")
    ds_summary = {
        "filename": os.path.basename(args.input),
        "total_flows": len(X_scaled),
        "class_distribution": canonical_dist,
        "top_targeted_ports": [{"port": int(p), "count": int(c)} for p, c in Counter(df_norm["Destination_Port"].astype(int)).most_common(5)],
        "consensus_summary": {"total_models": len(models_dict), "total_threats": zero_shot_rows[0]["threats_detected"], "unanimous_rate": 95.0, "majority_count": 0, "disputed_count": 0, "top_model": zero_shot_rows[0]["model_name"], "fastest_model": min(zero_shot_rows, key=lambda x: x["latency_ms"])["model_name"]},
        "zero_day_summary": {"anomalies_detected": zd_eval["anomalies_detected"], "zero_day_suspects": 0, "mean_anomaly_score": zd_eval["mean_hybrid_score"]},
        "model_comparisons": zero_shot_rows,
    }

    llm_bench = []
    # Local RAG
    t0 = time.perf_counter()
    loc_syn = synthesize_campaign_report(ds_summary, lang="en", llm_provider="local")
    llm_bench.append({
        "provider": "Local RAG Engine",
        "ok": True,
        "model": "TF-IDF Bi-Gram + Structured Synthesis",
        "source": loc_syn["source"],
        "latency_ms": round((time.perf_counter() - t0) * 1000.0, 1),
        "top_rag_similarity": loc_syn["rag_sources"][0]["similarity"] if loc_syn.get("rag_sources") else None,
        "chars_generated": len(loc_syn.get("report_markdown", "")),
    })

    # Ollama (On-Prem)
    ol_probe = detect_llm_providers(args.ollama_url)["ollama"]
    if ol_probe["online"] and ol_probe["models"]:
        t0 = time.perf_counter()
        ol_res = synthesize_campaign_report(ds_summary, lang="en", llm_provider="ollama", ollama_url=args.ollama_url, ollama_model=args.ollama_model)
        llm_bench.append({
            "provider": "Ollama (On-Prem)",
            "ok": bool(ol_res.get("is_live_llm")),
            "model": ol_res.get("source"),
            "latency_ms": round((time.perf_counter() - t0) * 1000.0, 1),
            "top_rag_similarity": ol_res["rag_sources"][0]["similarity"] if ol_res.get("rag_sources") else None,
            "chars_generated": len(ol_res.get("report_markdown", "")),
        })
    else:
        llm_bench.append({"provider": "Ollama (On-Prem)", "ok": False, "model": f"{args.ollama_model} (not running)", "latency_ms": 0, "top_rag_similarity": None})

    # Google Gemini (if key provided)
    if args.gemini_key:
        t0 = time.perf_counter()
        gem_res = synthesize_campaign_report(ds_summary, lang="en", api_key=args.gemini_key, llm_provider="gemini", gemini_model=args.gemini_model)
        llm_bench.append({
            "provider": "Google Gemini",
            "ok": bool(gem_res.get("is_live_llm")),
            "model": gem_res.get("source"),
            "latency_ms": round((time.perf_counter() - t0) * 1000.0, 1),
            "top_rag_similarity": gem_res["rag_sources"][0]["similarity"] if gem_res.get("rag_sources") else None,
            "chars_generated": len(gem_res.get("report_markdown", "")),
            "warning": gem_res.get("warning"),
        })
    else:
        llm_bench.append({"provider": "Google Gemini", "ok": False, "model": f"{args.gemini_model} (no --gemini-key)", "latency_ms": 0, "top_rag_similarity": None})

    report = {
        "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
        "dataset": {
            "input_file": os.path.basename(args.input),
            "input_path": os.path.abspath(args.input),
            "raw_rows": int(raw_rows),
            "evaluated_rows": int(len(X_scaled)),
            "matched_features": mapping_report["matched_from_file"],
            "imputed_features": mapping_report["imputed_defaults"],
            "label_column": label_col,
            "canonical_class_distribution": canonical_dist,
        },
        "zero_shot_models": zero_shot_rows,
        "in_domain_retrained": retrain_report,
        "zero_day_evaluation": zd_eval,
        "xai_benchmark": xai_bench,
        "llm_benchmark": llm_bench,
    }

    os.makedirs(args.out_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(args.input))[0]
    json_path = os.path.join(args.out_dir, f"paper_experiment_{stem}.json")
    md_path = os.path.join(args.out_dir, f"paper_tables_{stem}.md")
    with open(json_path, "w", encoding="utf-8") as fh:
        json.dump(report, fh, indent=2, ensure_ascii=False)
    write_markdown_summary(report, md_path)

    print(f"\n[DONE] Saved JSON -> {json_path}")
    print(f"[DONE] Saved Paper Tables -> {md_path}")


if __name__ == "__main__":
    main()
