"""
Train & Compare Two Custom Model Studio PyTorch Models on Real Kaggle CIC-IDS2017 (60,143 flows)
1) StudioFlowNet-Default (Custom): Default Model Studio weights (1.0x), architecture (128->64, ReLU), and hyperparams (10 ep).
2) StudioFlowNet-Tuned (Custom):   Domain-guided feature-group weights (1.2x-2.2x), minority-class loss weights,
                                   wider architecture (256->128, GELU, Kaiming, Dropout 0.12), and tuned hyperparams (20 ep).

Uses the exact same stratified 45,107 train / 15,036 held-out test split and StandardScaler as
models/train_real_kaggle_models.py for 100% apples-to-apples comparison across all 8 models.
Saves both models to saved_models/custom_models/ (live in Web UI + Model Selector + paper experiments)
and writes results/custom_studio_comparison.json.
"""

import glob
import json
import os
import sys
import time
from datetime import datetime, timezone

import joblib
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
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
from torch.utils.data import DataLoader, TensorDataset

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, "models")
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
if MODELS_DIR not in sys.path:
    sys.path.insert(0, MODELS_DIR)

import custom_model_builder
sys.modules["custom_model_builder"] = custom_model_builder

from custom_model_builder import (
    FEATURE_GROUPS,
    FEATURE_GROUP_META,
    CustomFlowNetClassifier,
    CustomWeightedFlowNet,
    _describe_architecture,
    normalize_training_config,
)
from backend.universal_mapper import CANONICAL_FEATURES, map_and_normalize_dataframe
from models.train_real_kaggle_models import load_stratified_real_cicids2017


def train_and_evaluate_studio_model(
    raw_cfg,
    model_id_fixed,
    X_train_full,
    y_train_full,
    X_test,
    y_test,
    class_names,
    feature_names,
    saved_dir,
):
    cfg = normalize_training_config(raw_cfg, class_names)
    num_classes = len(class_names)

    # Validation split from the 45,107 training partition (90/10 -> 40,596 train / 4,511 val), keeping 15,036 test untouched!
    X_tr, X_val, y_tr, y_val = train_test_split(
        X_train_full, y_train_full, test_size=0.10, stratify=y_train_full, random_state=42
    )

    feature_to_group = {f: gid for gid, feats in FEATURE_GROUPS.items() for f in feats}
    init_fw_vec = [float(cfg["feature_weights"].get(feature_to_group.get(f, ""), 1.0)) for f in feature_names]

    torch.manual_seed(42)
    np.random.seed(42)
    device = torch.device("cpu")

    net = CustomWeightedFlowNet(
        input_dim=len(feature_names),
        num_classes=num_classes,
        hidden_dim_1=cfg["hidden_dim_1"],
        hidden_dim_2=cfg["hidden_dim_2"],
        activation=cfg["activation"],
        dropout=cfg["dropout"],
        use_conv1d=cfg["use_conv1d"],
        use_attention=cfg["use_attention"],
        weight_init=cfg["weight_init"],
        init_feature_weights=init_fw_vec,
        lock_feature_weights=cfg["lock_feature_weights"],
    ).to(device)

    class_weight_vec = torch.tensor(
        [float(cfg["class_weights"].get(cls, 1.0)) for cls in class_names],
        dtype=torch.float32,
        device=device,
    )
    criterion = nn.CrossEntropyLoss(weight=class_weight_vec)

    if cfg["optimizer"] == "adam":
        optimizer = optim.Adam(net.parameters(), lr=cfg["lr"])
    elif cfg["optimizer"] == "sgd":
        optimizer = optim.SGD(net.parameters(), lr=cfg["lr"], momentum=0.9)
    else:
        optimizer = optim.AdamW(net.parameters(), lr=cfg["lr"], weight_decay=1e-4)

    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=max(cfg["epochs"], 1))

    train_loader = DataLoader(
        TensorDataset(torch.tensor(X_tr, dtype=torch.float32), torch.tensor(y_tr, dtype=torch.long)),
        batch_size=cfg["batch_size"],
        shuffle=True,
    )
    X_val_t = torch.tensor(X_val, dtype=torch.float32, device=device)
    y_val_t = torch.tensor(y_val, dtype=torch.long, device=device)

    t0 = time.perf_counter()
    training_history = []
    best_val_loss = float("inf")
    best_state = None

    for epoch in range(1, cfg["epochs"] + 1):
        net.train()
        running_loss, correct, total = 0.0, 0, 0
        for bx, by in train_loader:
            bx, by = bx.to(device), by.to(device)
            optimizer.zero_grad()
            logits = net(bx)
            loss = criterion(logits, by)
            loss.backward()
            optimizer.step()

            bs = by.size(0)
            running_loss += float(loss.item()) * bs
            correct += int((torch.argmax(logits, dim=1) == by).sum().item())
            total += bs

        scheduler.step()
        tr_loss = running_loss / max(total, 1)
        tr_acc = (correct / max(total, 1)) * 100.0

        net.eval()
        with torch.no_grad():
            val_logits = net(X_val_t)
            val_loss = float(criterion(val_logits, y_val_t).item())
            val_acc = float((torch.argmax(val_logits, dim=1) == y_val_t).float().mean().item()) * 100.0

        if val_loss < best_val_loss:
            best_val_loss = val_loss
            best_state = {k: v.detach().cpu().clone() for k, v in net.state_dict().items()}

        training_history.append(
            {
                "epoch": epoch,
                "train_loss": round(tr_loss, 4),
                "val_loss": round(val_loss, 4),
                "train_acc": round(tr_acc, 2),
                "val_acc": round(val_acc, 2),
            }
        )
        print(
            f"  [{cfg['model_name']}] Epoch {epoch:02d}/{cfg['epochs']:02d} | "
            f"tr_loss={tr_loss:.4f} tr_acc={tr_acc:.2f}% | val_loss={val_loss:.4f} val_acc={val_acc:.2f}%"
        )

    if best_state is not None:
        net.load_state_dict(best_state)
    net.eval()
    train_time_sec = round(float(time.perf_counter() - t0), 2)

    # Evaluate on the exact 15,036 held-out real Kaggle CIC-IDS2017 test set
    X_test_t = torch.tensor(X_test, dtype=torch.float32, device=device)
    t_inf0 = time.perf_counter()
    with torch.no_grad():
        test_logits = net(X_test_t)
        probs = torch.softmax(test_logits, dim=1).cpu().numpy()
        y_pred = np.argmax(probs, axis=1)
    dt_inf = time.perf_counter() - t_inf0
    latency_ms = round((dt_inf / max(len(X_test), 1)) * 1000.0, 4)

    acc = round(float(accuracy_score(y_test, y_pred) * 100.0), 2)
    f1_w = round(float(f1_score(y_test, y_pred, average="weighted", zero_division=0) * 100.0), 2)
    f1_m = round(float(f1_score(y_test, y_pred, average="macro", zero_division=0) * 100.0), 2)
    prec_w = round(float(precision_score(y_test, y_pred, average="weighted", zero_division=0) * 100.0), 2)
    rec_w = round(float(recall_score(y_test, y_pred, average="weighted", zero_division=0) * 100.0), 2)
    roc_auc = round(float(roc_auc_score(y_test, probs, multi_class="ovr", average="weighted")), 4)
    cm = confusion_matrix(y_test, y_pred, labels=list(range(num_classes))).tolist()

    p_cls, r_cls, f_cls, s_cls = precision_recall_fscore_support(
        y_test, y_pred, labels=list(range(num_classes)), zero_division=0
    )
    per_class = {
        class_names[i]: {
            "precision": round(float(p_cls[i] * 100.0), 2),
            "recall": round(float(r_cls[i] * 100.0), 2),
            "f1": round(float(f_cls[i] * 100.0), 2),
            "support": int(s_cls[i]),
        }
        for i in range(num_classes)
    }

    learned_vec = net.feature_weights.detach().cpu().numpy().tolist()
    feat_idx_map = {f: idx for idx, f in enumerate(feature_names)}
    weight_comparison = []
    for meta in FEATURE_GROUP_META:
        gid = meta["id"]
        idxs = [feat_idx_map[f] for f in meta["features"] if f in feat_idx_map]
        init_w = round(float(cfg["feature_weights"][gid]), 3)
        learned_w = round(float(np.mean([learned_vec[i] for i in idxs])), 3) if idxs else init_w
        weight_comparison.append(
            {
                "group_id": gid,
                "label_tr": meta["label_tr"],
                "label_en": meta["label_en"],
                "initial_weight": init_w,
                "learned_weight": learned_w,
                "delta": round(learned_w - init_w, 3),
            }
        )

    per_feature_weights = [
        {
            "feature": f,
            "group_id": feature_to_group.get(f, ""),
            "initial_weight": round(float(init_fw_vec[i]), 3),
            "learned_weight": round(float(learned_vec[i]), 3),
            "delta": round(float(learned_vec[i]) - float(init_fw_vec[i]), 3),
        }
        for i, f in enumerate(feature_names)
    ]

    total_params = int(sum(p.numel() for p in net.parameters()))
    trainable_params = int(sum(p.numel() for p in net.parameters() if p.requires_grad))
    display_name = f"{cfg['model_name']} (Custom)"

    classifier = CustomFlowNetClassifier(
        model=net.cpu(),
        num_classes=num_classes,
        config=cfg,
        model_id=model_id_fixed,
        display_name=display_name,
    )

    metadata = {
        "model_id": model_id_fixed,
        "model_name": cfg["model_name"],
        "display_name": display_name,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "dataset_id": "cic_real_60k",
        "dataset_name": "Kaggle CIC-IDS2017 (Real, 60k stratified)",
        "samples_used": int(len(X_train_full) + len(X_test)),
        "train_size": int(len(X_tr)),
        "val_size": int(len(X_val)),
        "test_size": int(len(X_test)),
        "train_time_sec": train_time_sec,
        "total_params": total_params,
        "trainable_params": trainable_params,
        "config": cfg,
        "metrics": {
            "accuracy": acc,
            "f1_weighted": f1_w,
            "f1_macro": f1_m,
            "precision_weighted": prec_w,
            "recall_weighted": rec_w,
            "roc_auc": roc_auc,
            "inference_latency_ms": latency_ms,
        },
        "per_class_metrics": per_class,
        "confusion_matrix": cm,
        "classes": class_names,
        "training_history": training_history,
        "weight_comparison": weight_comparison,
        "per_feature_weights": per_feature_weights,
        "architecture_layers": _describe_architecture(net),
    }

    custom_dir = os.path.join(saved_dir, "custom_models")
    os.makedirs(custom_dir, exist_ok=True)
    joblib.dump(classifier, os.path.join(custom_dir, f"{model_id_fixed}.joblib"))
    with open(os.path.join(custom_dir, f"{model_id_fixed}.json"), "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    print(
        f"==> Saved {display_name}: Acc={acc:.2f}% | W-F1={f1_w:.2f}% | M-F1={f1_m:.2f}% | "
        f"AUC={roc_auc:.4f} | Params={total_params:,} | Lat={latency_ms:.4f} ms | Time={train_time_sec}s"
    )
    return metadata


def main():
    saved_dir = os.path.join(BASE_DIR, "saved_models")
    data_csv = os.path.join(BASE_DIR, "data", "cicids2017_cleaned.csv")

    # Clean stale custom models so exactly our 2 canonical study models are active
    custom_dir = os.path.join(saved_dir, "custom_models")
    os.makedirs(custom_dir, exist_ok=True)
    for old_f in glob.glob(os.path.join(custom_dir, "*")):
        os.remove(old_f)

    scaler = joblib.load(os.path.join(saved_dir, "scaler.joblib"))
    le = joblib.load(os.path.join(saved_dir, "label_encoder.joblib"))
    class_names = le.classes_.tolist()

    df_selected, _label_col = load_stratified_real_cicids2017(data_csv, seed=42)
    df_norm, _ = map_and_normalize_dataframe(df_selected)
    X_all = scaler.transform(df_norm[CANONICAL_FEATURES]).astype(np.float32)
    y_all = le.transform(df_selected["_canonical_label"].values)

    # Exact same 75/25 split as train_real_kaggle_models.py (random_state=42)
    X_train_full, X_test, y_train_full, y_test = train_test_split(
        X_all, y_all, test_size=0.25, stratify=y_all, random_state=42
    )
    print(f"Loaded exact CIC-IDS2017 real split: {len(X_train_full):,} train / {len(X_test):,} test")

    # 1. Default Model Studio Configuration
    cfg_default = {
        "model_name": "StudioFlowNet-Default",
        "dataset_id": "cic_50k",
        "hidden_dim_1": 128,
        "hidden_dim_2": 64,
        "activation": "relu",
        "dropout": 0.20,
        "use_conv1d": True,
        "use_attention": True,
        "weight_init": "xavier",
        "epochs": 10,
        "lr": 0.001,
        "batch_size": 128,
        "optimizer": "adamw",
        "lock_feature_weights": False,
        "feature_weights": {
            "rate_throughput": 1.0,
            "tcp_flags": 1.0,
            "packet_sizes": 1.0,
            "timing_iat": 1.0,
            "port_structure": 1.0,
        },
        "class_weights": {c: 1.0 for c in class_names},
    }

    # 2. Tuned Model Studio Configuration (Modified Weights + Deeper Architecture + Hyperparameters)
    cfg_tuned = {
        "model_name": "StudioFlowNet-Tuned",
        "dataset_id": "cic_50k",
        "hidden_dim_1": 256,
        "hidden_dim_2": 128,
        "activation": "gelu",
        "dropout": 0.12,
        "use_conv1d": True,
        "use_attention": True,
        "weight_init": "kaiming",
        "epochs": 20,
        "lr": 0.0015,
        "batch_size": 256,
        "optimizer": "adamw",
        "lock_feature_weights": False,
        "feature_weights": {
            "packet_sizes": 2.2,
            "timing_iat": 1.8,
            "port_structure": 1.6,
            "tcp_flags": 1.4,
            "rate_throughput": 1.2,
        },
        "class_weights": {
            "BENIGN": 1.0,
            "DDoS-HTTP_Flood": 1.1,
            "DDoS-SYN_Flood": 1.0,
            "PortScan": 1.0,
            "Web_Attack-BruteForce": 1.5,
            "Web_Attack-SQLi": 2.2,
        },
    }

    print("\n--- Training Model Studio 1: StudioFlowNet-Default ---")
    meta_default = train_and_evaluate_studio_model(
        cfg_default,
        "studioflownet_default",
        X_train_full,
        y_train_full,
        X_test,
        y_test,
        class_names,
        CANONICAL_FEATURES,
        saved_dir,
    )

    print("\n--- Training Model Studio 2: StudioFlowNet-Tuned ---")
    meta_tuned = train_and_evaluate_studio_model(
        cfg_tuned,
        "studioflownet_tuned",
        X_train_full,
        y_train_full,
        X_test,
        y_test,
        class_names,
        CANONICAL_FEATURES,
        saved_dir,
    )

    # Save structured comparison report for figures, paper, and slides
    res_dir = os.path.join(BASE_DIR, "results")
    os.makedirs(res_dir, exist_ok=True)
    comp = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "dataset": "Kaggle CIC-IDS2017 (Real, 60,143 stratified; 45,107 train / 15,036 held-out test)",
        "default_model": meta_default,
        "tuned_model": meta_tuned,
        "deltas_tuned_minus_default": {
            "accuracy_pp": round(meta_tuned["metrics"]["accuracy"] - meta_default["metrics"]["accuracy"], 2),
            "f1_weighted_pp": round(meta_tuned["metrics"]["f1_weighted"] - meta_default["metrics"]["f1_weighted"], 2),
            "f1_macro_pp": round(meta_tuned["metrics"]["f1_macro"] - meta_default["metrics"]["f1_macro"], 2),
            "roc_auc": round(meta_tuned["metrics"]["roc_auc"] - meta_default["metrics"]["roc_auc"], 4),
            "sqli_f1_pp": round(
                meta_tuned["per_class_metrics"]["Web_Attack-SQLi"]["f1"]
                - meta_default["per_class_metrics"]["Web_Attack-SQLi"]["f1"],
                2,
            ),
            "bruteforce_f1_pp": round(
                meta_tuned["per_class_metrics"]["Web_Attack-BruteForce"]["f1"]
                - meta_default["per_class_metrics"]["Web_Attack-BruteForce"]["f1"],
                2,
            ),
        },
    }
    out_path = os.path.join(res_dir, "custom_studio_comparison.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(comp, f, indent=2, ensure_ascii=False)
    print(f"\nSaved Custom Model Studio comparison to: {out_path}")
    print("Deltas (Tuned - Default):", json.dumps(comp["deltas_tuned_minus_default"], indent=2))


if __name__ == "__main__":
    main()
