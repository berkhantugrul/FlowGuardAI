"""
Custom Model Studio Builder for FlowGuard AI
Allows users to configure feature-group weights (learnable or locked), per-class
loss weights, neural architecture layers, and hyperparameters, then train and
evaluate a PyTorch classifier live on network traffic data.
"""

import json
import os
import re
import time
import uuid
from datetime import datetime, timezone

import joblib
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.optim as optim
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.model_selection import train_test_split
from torch.utils.data import DataLoader, TensorDataset

from backend.universal_mapper import CANONICAL_FEATURES, map_and_normalize_dataframe


# 5 plain-CS feature groups partitioning all 35 CANONICAL_FEATURES
FEATURE_GROUPS = {
    "rate_throughput": [
        "Flow_Packets_s",
        "Fwd_Packets_s",
        "Bwd_Packets_s",
        "Flow_Bytes_s",
    ],
    "tcp_flags": [
        "FIN_Flag_Count",
        "SYN_Flag_Count",
        "RST_Flag_Count",
        "PSH_Flag_Count",
        "ACK_Flag_Count",
        "URG_Flag_Count",
    ],
    "packet_sizes": [
        "Total_Length_of_Fwd_Packets",
        "Total_Length_of_Bwd_Packets",
        "Fwd_Packet_Length_Max",
        "Fwd_Packet_Length_Min",
        "Fwd_Packet_Length_Mean",
        "Fwd_Packet_Length_Std",
        "Bwd_Packet_Length_Max",
        "Bwd_Packet_Length_Min",
        "Bwd_Packet_Length_Mean",
        "Bwd_Packet_Length_Std",
        "Packet_Length_Variance",
        "Average_Packet_Size",
    ],
    "timing_iat": [
        "Flow_Duration",
        "Flow_IAT_Mean",
        "Flow_IAT_Std",
        "Flow_IAT_Max",
        "Flow_IAT_Min",
        "Fwd_IAT_Total",
        "Bwd_IAT_Total",
    ],
    "port_structure": [
        "Destination_Port",
        "Total_Fwd_Packets",
        "Total_Backward_Packets",
        "Fwd_Header_Length",
        "Bwd_Header_Length",
        "Down_Up_Ratio",
    ],
}

FEATURE_GROUP_META = [
    {
        "id": "rate_throughput",
        "label_tr": "Paket hızı ve bant genişliği",
        "label_en": "Packet rate & bandwidth",
        "description_tr": "Saniyedeki paket ve bayt hızları (DDoS taşkınlarında belirginleşir)",
        "description_en": "Packets and bytes per second (key signal for flood attacks)",
        "features": FEATURE_GROUPS["rate_throughput"],
        "feature_count": len(FEATURE_GROUPS["rate_throughput"]),
        "default_weight": 1.0,
    },
    {
        "id": "tcp_flags",
        "label_tr": "TCP bayrakları",
        "label_en": "TCP flags",
        "description_tr": "SYN, ACK, PSH, RST, FIN ve URG sayıları (el sıkışma ve tarama deseni)",
        "description_en": "SYN, ACK, PSH, RST, FIN, and URG counts (handshake and scan patterns)",
        "features": FEATURE_GROUPS["tcp_flags"],
        "feature_count": len(FEATURE_GROUPS["tcp_flags"]),
        "default_weight": 1.0,
    },
    {
        "id": "packet_sizes",
        "label_tr": "Paket boyutları ve yayılım",
        "label_en": "Packet sizes & spread",
        "description_tr": "Giden/gelen paket uzunluk istatistikleri ve varyans (SQLi ve şifreli yükler)",
        "description_en": "Forward/backward length stats and variance (SQLi and encrypted payloads)",
        "features": FEATURE_GROUPS["packet_sizes"],
        "feature_count": len(FEATURE_GROUPS["packet_sizes"]),
        "default_weight": 1.0,
    },
    {
        "id": "timing_iat",
        "label_tr": "Zamanlama ve aralıklar",
        "label_en": "Timing & inter-arrival gaps",
        "description_tr": "Akış süresi ve paketler arası zaman farkları (bot ve kaba kuvvet ritmi)",
        "description_en": "Flow duration and inter-arrival times (automated script cadence)",
        "features": FEATURE_GROUPS["timing_iat"],
        "feature_count": len(FEATURE_GROUPS["timing_iat"]),
        "default_weight": 1.0,
    },
    {
        "id": "port_structure",
        "label_tr": "Port ve trafik dengesi",
        "label_en": "Port & traffic balance",
        "description_tr": "Hedef port, paket sayıları, başlık uzunlukları ve indirme/yükleme oranı",
        "description_en": "Destination port, packet counts, header lengths, and down/up ratio",
        "features": FEATURE_GROUPS["port_structure"],
        "feature_count": len(FEATURE_GROUPS["port_structure"]),
        "default_weight": 1.0,
    },
]

# Verify at import time that FEATURE_GROUPS is an exact disjoint partition of CANONICAL_FEATURES
_all_grouped_features = [f for feats in FEATURE_GROUPS.values() for f in feats]
if len(_all_grouped_features) != len(CANONICAL_FEATURES) or set(_all_grouped_features) != set(CANONICAL_FEATURES):
    raise ValueError("FEATURE_GROUPS must partition all 35 CANONICAL_FEATURES exactly.")


TRAINING_DATASETS = {
    "cic_50k": {
        "id": "cic_50k",
        "name": "CIC-IDS2017 (50k)",
        "filename": "cic_flow_sample_50k.csv",
        "classes_count": 6,
        "desc_tr": "Tüm 6 trafik sınıfını içeren dengeli ana veri seti",
        "desc_en": "Balanced main dataset containing all 6 traffic classes",
    },
    "unsw_nb15": {
        "id": "unsw_nb15",
        "name": "UNSW-NB15",
        "filename": "unsw_nb15_sample.csv",
        "classes_count": 4,
        "desc_tr": "Web enjeksiyonu, kaba kuvvet ve port taraması ağırlıklı veri seti",
        "desc_en": "Dataset focused on web injections, brute-force, and port scans",
    },
    "cic_ddos2019": {
        "id": "cic_ddos2019",
        "name": "CIC-DDoS2019",
        "filename": "cic_ddos2019_sample.csv",
        "classes_count": 3,
        "desc_tr": "Yüksek hacimli TCP SYN ve HTTP taşkın saldırıları",
        "desc_en": "High-volume TCP SYN and HTTP flood attacks",
    },
    "botiot": {
        "id": "botiot",
        "name": "BoT-IoT",
        "filename": "botiot_sample.csv",
        "classes_count": 5,
        "desc_tr": "IoT cihaz taramaları, parola denemeleri ve çoklu taşkınlar",
        "desc_en": "IoT device scans, credential attempts, and multi-vector floods",
    },
}


LABEL_SYNONYMS = {
    "benign": "BENIGN",
    "normal": "BENIGN",
    "0": "BENIGN",
    "ddos": "DDoS-SYN_Flood",
    "ddos-syn_flood": "DDoS-SYN_Flood",
    "syn": "DDoS-SYN_Flood",
    "syn_flood": "DDoS-SYN_Flood",
    "dos-syn": "DDoS-SYN_Flood",
    "ddos-http_flood": "DDoS-HTTP_Flood",
    "http_flood": "DDoS-HTTP_Flood",
    "dos-http": "DDoS-HTTP_Flood",
    "web_attack-sqli": "Web_Attack-SQLi",
    "sqli": "Web_Attack-SQLi",
    "sql_injection": "Web_Attack-SQLi",
    "web attack – sql injection": "Web_Attack-SQLi",
    "web_attack-bruteforce": "Web_Attack-BruteForce",
    "bruteforce": "Web_Attack-BruteForce",
    "brute_force": "Web_Attack-BruteForce",
    "web attack – brute force": "Web_Attack-BruteForce",
    "portscan": "PortScan",
    "port_scan": "PortScan",
    "scan": "PortScan",
    "reconnaissance": "PortScan",
}


def _make_activation(name: str) -> nn.Module:
    act = (name or "relu").strip().lower()
    if act == "leaky_relu":
        return nn.LeakyReLU(0.1)
    if act == "gelu":
        return nn.GELU()
    if act == "silu":
        return nn.SiLU()
    return nn.ReLU()


class CustomSEAttention(nn.Module):
    """Squeeze-and-Excitation feature/channel attention gate."""

    def __init__(self, channels: int, reduction: int = 4):
        super().__init__()
        mid = max(channels // reduction, 8)
        self.fc1 = nn.Linear(channels, mid)
        self.relu = nn.ReLU()
        self.fc2 = nn.Linear(mid, channels)
        self.sigmoid = nn.Sigmoid()

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        gate = self.sigmoid(self.fc2(self.relu(self.fc1(x))))
        return x * gate


class CustomDenseResBlock(nn.Module):
    """Configurable residual dense block with LayerNorm, activation, and Dropout."""

    def __init__(self, in_features: int, out_features: int, activation: str = "relu", dropout: float = 0.2):
        super().__init__()
        self.linear1 = nn.Linear(in_features, out_features)
        self.ln1 = nn.LayerNorm(out_features)
        self.act1 = _make_activation(activation)
        self.dropout = nn.Dropout(dropout)
        self.linear2 = nn.Linear(out_features, out_features)
        self.ln2 = nn.LayerNorm(out_features)
        self.act2 = _make_activation(activation)
        self.shortcut = nn.Identity() if in_features == out_features else nn.Linear(in_features, out_features)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        residual = self.shortcut(x)
        out = self.linear1(x)
        out = self.ln1(out)
        out = self.act1(out)
        out = self.dropout(out)
        out = self.linear2(out)
        out = self.ln2(out)
        return self.act2(out + residual)


class CustomWeightedFlowNet(nn.Module):
    """
    User-configurable PyTorch neural network for encrypted network flow classification.

    Applies explicit elementwise feature weights (`self.feature_weights`) initialized
    from the user's 5 feature-group sliders (0.0x to 3.0x), either frozen or trainable.
    """

    def __init__(
        self,
        input_dim: int = 35,
        num_classes: int = 6,
        hidden_dim_1: int = 128,
        hidden_dim_2: int = 64,
        activation: str = "relu",
        dropout: float = 0.2,
        use_conv1d: bool = True,
        use_attention: bool = True,
        weight_init: str = "xavier",
        init_feature_weights=None,
        lock_feature_weights: bool = False,
    ):
        super().__init__()
        self.input_dim = int(input_dim)
        self.num_classes = int(num_classes)
        self.hidden_dim_1 = int(hidden_dim_1)
        self.hidden_dim_2 = int(hidden_dim_2)
        self.activation_name = activation
        self.dropout_rate = float(dropout)
        self.use_conv1d = bool(use_conv1d)
        self.use_attention = bool(use_attention)
        self.weight_init = weight_init
        self.lock_feature_weights = bool(lock_feature_weights)

        if init_feature_weights is None:
            init_vec = torch.ones(self.input_dim, dtype=torch.float32)
        else:
            arr = np.asarray(init_feature_weights, dtype=np.float32).reshape(-1)
            if len(arr) != self.input_dim:
                raise ValueError(f"Expected {self.input_dim} feature weights, got {len(arr)}")
            init_vec = torch.tensor(arr, dtype=torch.float32)

        # Explicit user-initialized feature weight gates (learnable or locked)
        self.feature_weights = nn.Parameter(init_vec, requires_grad=not self.lock_feature_weights)

        if self.use_conv1d:
            self.conv_branch = nn.Sequential(
                nn.Conv1d(1, 16, kernel_size=3, padding=1),
                nn.BatchNorm1d(16),
                _make_activation(activation),
                nn.Conv1d(16, 32, kernel_size=3, padding=1),
                nn.BatchNorm1d(32),
                _make_activation(activation),
                nn.AdaptiveAvgPool1d(1),
            )
            branch_dim = self.input_dim + 32
        else:
            self.conv_branch = None
            branch_dim = self.input_dim

        self.branch_dim = branch_dim
        self.attention = CustomSEAttention(branch_dim) if self.use_attention else None

        self.res_block1 = CustomDenseResBlock(branch_dim, self.hidden_dim_1, activation=activation, dropout=self.dropout_rate)
        self.res_block2 = CustomDenseResBlock(
            self.hidden_dim_1,
            self.hidden_dim_2,
            activation=activation,
            dropout=max(self.dropout_rate * 0.75, 0.0),
        )
        self.head = nn.Linear(self.hidden_dim_2, self.num_classes)

        self._apply_weight_init(self.weight_init)

    def _apply_weight_init(self, mode: str):
        mode = (mode or "xavier").strip().lower()
        for m in self.modules():
            if isinstance(m, (nn.Linear, nn.Conv1d)):
                if mode == "kaiming":
                    nn.init.kaiming_normal_(m.weight, nonlinearity="leaky_relu")
                elif mode == "normal":
                    nn.init.normal_(m.weight, mean=0.0, std=0.05)
                else:
                    nn.init.xavier_uniform_(m.weight)
                if m.bias is not None:
                    nn.init.zeros_(m.bias)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # Elementwise user/learned feature-weight gating
        x_w = x * self.feature_weights
        if self.conv_branch is not None:
            c = self.conv_branch(x_w.unsqueeze(1)).squeeze(-1)
            h = torch.cat([x_w, c], dim=1)
        else:
            h = x_w

        if self.attention is not None:
            h = self.attention(h)

        h = self.res_block1(h)
        h = self.res_block2(h)
        return self.head(h)


class CustomFlowNetClassifier(BaseEstimator, ClassifierMixin):
    """
    Scikit-Learn compatible wrapper for CustomWeightedFlowNet so trained custom
    models plug directly into models_dict and comparative traffic evaluation.
    """

    def __init__(self, model=None, num_classes: int = 6, config: dict = None, model_id: str = "", display_name: str = ""):
        self.model = model
        self.num_classes = int(num_classes)
        self.config = config or {}
        self.model_id = model_id
        self.display_name = display_name
        self.classes_ = np.arange(self.num_classes)

    def fit(self, X, y):
        # Required by sklearn BaseEstimator interface; actual training is performed by train_custom_model.
        self.classes_ = np.arange(self.num_classes)
        return self

    def predict_proba(self, X):
        if self.model is None:
            raise RuntimeError("CustomFlowNetClassifier has no trained PyTorch model.")
        self.model.eval()
        device = next(self.model.parameters()).device
        x_tensor = torch.tensor(np.asarray(X, dtype=np.float32), device=device)
        with torch.no_grad():
            logits = self.model(x_tensor)
            probs = torch.softmax(logits, dim=1).cpu().numpy()
        return probs

    def predict(self, X):
        probs = self.predict_proba(X)
        return np.argmax(probs, axis=1)


def _clamp_int(val, lo: int, hi: int, default: int) -> int:
    try:
        return max(lo, min(hi, int(val)))
    except (TypeError, ValueError):
        return default


def _clamp_float(val, lo: float, hi: float, default: float) -> float:
    try:
        v = float(val)
        if np.isnan(v) or np.isinf(v):
            return default
        return max(lo, min(hi, v))
    except (TypeError, ValueError):
        return default


def _slugify(name: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9]+", "_", (name or "custom_model").strip().lower()).strip("_")
    return (clean or "custom_model")[:32]


def normalize_training_config(raw_config: dict, class_names: list) -> dict:
    """Validate and clamp all user-supplied Custom Model Studio configuration fields."""
    cfg = raw_config or {}
    raw_name = str(cfg.get("model_name") or "MyFlowNet-1").strip()
    model_name = re.sub(r"\s+", " ", raw_name)[:40] or "MyFlowNet-1"

    dataset_id = str(cfg.get("dataset_id") or "cic_50k").strip()
    if dataset_id not in TRAINING_DATASETS:
        dataset_id = "cic_50k"

    activation = str(cfg.get("activation") or "relu").strip().lower()
    if activation not in ("relu", "leaky_relu", "gelu", "silu"):
        activation = "relu"

    weight_init = str(cfg.get("weight_init") or "xavier").strip().lower()
    if weight_init not in ("xavier", "kaiming", "normal"):
        weight_init = "xavier"

    optimizer_name = str(cfg.get("optimizer") or "adamw").strip().lower()
    if optimizer_name not in ("adam", "adamw", "sgd"):
        optimizer_name = "adamw"

    raw_fw = cfg.get("feature_weights") or {}
    feature_weights = {
        gid: round(_clamp_float(raw_fw.get(gid, 1.0), 0.0, 3.0, 1.0), 3)
        for gid in FEATURE_GROUPS.keys()
    }

    raw_cw = cfg.get("class_weights") or {}
    class_weights = {
        cls: round(_clamp_float(raw_cw.get(cls, 1.0), 0.5, 3.0, 1.0), 3)
        for cls in class_names
    }

    return {
        "model_name": model_name,
        "dataset_id": dataset_id,
        "hidden_dim_1": _clamp_int(cfg.get("hidden_dim_1", 128), 32, 256, 128),
        "hidden_dim_2": _clamp_int(cfg.get("hidden_dim_2", 64), 16, 128, 64),
        "activation": activation,
        "dropout": round(_clamp_float(cfg.get("dropout", 0.2), 0.0, 0.5, 0.2), 3),
        "use_conv1d": bool(cfg.get("use_conv1d", True)),
        "use_attention": bool(cfg.get("use_attention", True)),
        "weight_init": weight_init,
        "epochs": _clamp_int(cfg.get("epochs", 10), 3, 30, 10),
        "lr": round(_clamp_float(cfg.get("lr", 0.001), 0.0001, 0.02, 0.001), 6),
        "batch_size": _clamp_int(cfg.get("batch_size", 128), 32, 512, 128),
        "optimizer": optimizer_name,
        "feature_weights": feature_weights,
        "lock_feature_weights": bool(cfg.get("lock_feature_weights", False)),
        "class_weights": class_weights,
    }


def _describe_architecture(net: CustomWeightedFlowNet) -> list:
    """Return structured layer summary for live architecture display."""
    layers = [
        {
            "name": "Input Flow Features",
            "type": "Input",
            "output_shape": f"({net.input_dim},)",
            "params": 0,
            "active": True,
        },
        {
            "name": "Feature Weight Gate (Locked)" if net.lock_feature_weights else "Feature Weight Gate (Learnable)",
            "type": "ElementwiseScale",
            "output_shape": f"({net.input_dim},)",
            "params": int(net.feature_weights.numel()),
            "active": True,
        },
    ]

    conv_params = sum(p.numel() for p in net.conv_branch.parameters()) if net.conv_branch is not None else 0
    layers.append(
        {
            "name": "1D-CNN Local Pattern Branch",
            "type": "Conv1d(1→16→32) + Concat",
            "output_shape": f"({net.branch_dim},)",
            "params": int(conv_params),
            "active": bool(net.use_conv1d),
        }
    )

    att_params = sum(p.numel() for p in net.attention.parameters()) if net.attention is not None else 0
    layers.append(
        {
            "name": "SE-Attention Feature Gate",
            "type": "SqueezeExcitation",
            "output_shape": f"({net.branch_dim},)",
            "params": int(att_params),
            "active": bool(net.use_attention),
        }
    )

    b1_params = sum(p.numel() for p in net.res_block1.parameters())
    layers.append(
        {
            "name": f"Hidden Residual Block 1 ({net.activation_name.upper()})",
            "type": "ResidualDense + LayerNorm + Dropout",
            "output_shape": f"({net.hidden_dim_1},)",
            "params": int(b1_params),
            "active": True,
        }
    )

    b2_params = sum(p.numel() for p in net.res_block2.parameters())
    layers.append(
        {
            "name": f"Hidden Residual Block 2 ({net.activation_name.upper()})",
            "type": "ResidualDense + LayerNorm + Dropout",
            "output_shape": f"({net.hidden_dim_2},)",
            "params": int(b2_params),
            "active": True,
        }
    )

    head_params = sum(p.numel() for p in net.head.parameters())
    layers.append(
        {
            "name": "Traffic Class Output Head",
            "type": "Linear + Softmax",
            "output_shape": f"({net.num_classes},)",
            "params": int(head_params),
            "active": True,
        }
    )
    return layers


def _extract_label_series(df_raw: pd.DataFrame, valid_classes: set) -> pd.Series:
    label_candidates = [
        "Label",
        "label",
        "Class",
        "class",
        "Attack",
        "attack",
        "attack_cat",
        "Category",
        "category",
        "target",
        "Target",
    ]
    label_col = None
    for cand in label_candidates:
        if cand in df_raw.columns:
            label_col = cand
            break
    if label_col is None:
        raise ValueError("Selected dataset does not contain a recognized label column.")

    raw_labels = df_raw[label_col].astype(str).str.strip()
    mapped = raw_labels.apply(lambda s: LABEL_SYNONYMS.get(s.lower(), s))
    return mapped


def _stratified_subsample(df: pd.DataFrame, y: np.ndarray, max_rows: int = 6000, seed: int = 42):
    if len(df) <= max_rows:
        return df.reset_index(drop=True), y
    try:
        idx_all = np.arange(len(df))
        idx_sub, _ = train_test_split(
            idx_all,
            train_size=max_rows,
            stratify=y,
            random_state=seed,
        )
        idx_sub = np.sort(idx_sub)
        return df.iloc[idx_sub].reset_index(drop=True), y[idx_sub]
    except ValueError:
        rng = np.random.RandomState(seed)
        idx_sub = np.sort(rng.choice(len(df), size=max_rows, replace=False))
        return df.iloc[idx_sub].reset_index(drop=True), y[idx_sub]


def train_custom_model(
    config: dict,
    data_dir: str,
    saved_dir: str,
    scaler,
    label_encoder,
    feature_names: list,
    max_samples: int = 6000,
):
    """
    Train a user-designed CustomWeightedFlowNet live on network traffic data,
    evaluate on a held-out 15% test split, persist model + metadata to disk,
    and return (classifier, metadata_dict).
    """
    class_names = label_encoder.classes_.tolist()
    num_classes = len(class_names)
    cfg = normalize_training_config(config, class_names)

    ds_meta = TRAINING_DATASETS[cfg["dataset_id"]]
    csv_path = os.path.join(data_dir, ds_meta["filename"])
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Training dataset not found: {csv_path}")

    t_start = time.perf_counter()

    # Deterministic seed for reproducible, stable studio runs
    torch.manual_seed(42)
    np.random.seed(42)

    df_raw = pd.read_csv(csv_path)
    mapped_labels = _extract_label_series(df_raw, set(class_names))
    valid_mask = mapped_labels.isin(set(class_names))
    df_valid = df_raw.loc[valid_mask].reset_index(drop=True)
    y_all = label_encoder.transform(mapped_labels.loc[valid_mask].values)

    if len(df_valid) < 60:
        raise ValueError("Dataset has too few valid labeled flows to train a model.")

    df_sampled, y_sampled = _stratified_subsample(df_valid, y_all, max_rows=max_samples, seed=42)
    df_norm, _ = map_and_normalize_dataframe(df_sampled)
    X_all = scaler.transform(df_norm[feature_names]).astype(np.float32)

    # 70% train / 15% val / 15% test split
    stratify_y = y_sampled if np.min(np.bincount(y_sampled)[np.bincount(y_sampled) > 0]) >= 4 else None
    X_train, X_temp, y_train, y_temp = train_test_split(
        X_all,
        y_sampled,
        test_size=0.30,
        stratify=stratify_y,
        random_state=42,
    )
    stratify_temp = y_temp if np.min(np.bincount(y_temp)[np.bincount(y_temp) > 0]) >= 2 else None
    X_val, X_test, y_val, y_test = train_test_split(
        X_temp,
        y_temp,
        test_size=0.50,
        stratify=stratify_temp,
        random_state=42,
    )

    # Map 5 feature-group weights onto the 35 canonical features in exact feature_names order
    feature_to_group = {}
    for gid, feats in FEATURE_GROUPS.items():
        for f in feats:
            feature_to_group[f] = gid

    init_fw_vec = [float(cfg["feature_weights"].get(feature_to_group.get(f, ""), 1.0)) for f in feature_names]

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

    train_ds = TensorDataset(
        torch.tensor(X_train, dtype=torch.float32),
        torch.tensor(y_train, dtype=torch.long),
    )
    train_loader = DataLoader(train_ds, batch_size=cfg["batch_size"], shuffle=True)

    X_val_t = torch.tensor(X_val, dtype=torch.float32, device=device)
    y_val_t = torch.tensor(y_val, dtype=torch.long, device=device)

    training_history = []
    best_val_loss = float("inf")
    best_state = None

    for epoch in range(1, cfg["epochs"] + 1):
        net.train()
        running_loss = 0.0
        correct = 0
        total = 0

        for bx, by in train_loader:
            bx = bx.to(device)
            by = by.to(device)
            optimizer.zero_grad()
            logits = net(bx)
            loss = criterion(logits, by)
            loss.backward()
            optimizer.step()

            bs = by.size(0)
            running_loss += float(loss.item()) * bs
            preds = torch.argmax(logits, dim=1)
            correct += int((preds == by).sum().item())
            total += bs

        scheduler.step()
        train_loss = running_loss / max(total, 1)
        train_acc = (correct / max(total, 1)) * 100.0

        net.eval()
        with torch.no_grad():
            val_logits = net(X_val_t)
            val_loss = float(criterion(val_logits, y_val_t).item())
            val_preds = torch.argmax(val_logits, dim=1)
            val_acc = float((val_preds == y_val_t).float().mean().item()) * 100.0

        if val_loss < best_val_loss:
            best_val_loss = val_loss
            best_state = {k: v.detach().cpu().clone() for k, v in net.state_dict().items()}

        training_history.append(
            {
                "epoch": epoch,
                "train_loss": round(train_loss, 4),
                "val_loss": round(val_loss, 4),
                "train_acc": round(train_acc, 2),
                "val_acc": round(val_acc, 2),
            }
        )

    if best_state is not None:
        net.load_state_dict(best_state)
    net.eval()

    train_time_sec = round(float(time.perf_counter() - t_start), 2)

    # Evaluate on held-out 15% test split
    X_test_t = torch.tensor(X_test, dtype=torch.float32, device=device)
    t_inf0 = time.perf_counter()
    with torch.no_grad():
        test_logits = net(X_test_t)
        y_pred = torch.argmax(test_logits, dim=1).cpu().numpy()
    dt_inf = time.perf_counter() - t_inf0
    inference_latency_ms = round((dt_inf / max(len(X_test), 1)) * 1000.0, 4)

    acc = round(float(accuracy_score(y_test, y_pred) * 100.0), 2)
    f1_w = round(float(f1_score(y_test, y_pred, average="weighted", zero_division=0) * 100.0), 2)
    f1_m = round(float(f1_score(y_test, y_pred, average="macro", zero_division=0) * 100.0), 2)
    prec_w = round(float(precision_score(y_test, y_pred, average="weighted", zero_division=0) * 100.0), 2)
    rec_w = round(float(recall_score(y_test, y_pred, average="weighted", zero_division=0) * 100.0), 2)
    cm = confusion_matrix(y_test, y_pred, labels=list(range(num_classes))).tolist()

    # Extract initial vs learned feature weights per group and per feature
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
    architecture_layers = _describe_architecture(net)

    short_uid = uuid.uuid4().hex[:6]
    model_id = f"{_slugify(cfg['model_name'])}_{short_uid}"
    display_name = f"{cfg['model_name']} (Custom)"

    classifier = CustomFlowNetClassifier(
        model=net.cpu(),
        num_classes=num_classes,
        config=cfg,
        model_id=model_id,
        display_name=display_name,
    )

    metadata = {
        "model_id": model_id,
        "model_name": cfg["model_name"],
        "display_name": display_name,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "dataset_id": cfg["dataset_id"],
        "dataset_name": ds_meta["name"],
        "samples_used": int(len(X_all)),
        "train_size": int(len(X_train)),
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
            "inference_latency_ms": inference_latency_ms,
        },
        "confusion_matrix": cm,
        "classes": class_names,
        "training_history": training_history,
        "weight_comparison": weight_comparison,
        "per_feature_weights": per_feature_weights,
        "architecture_layers": architecture_layers,
    }

    custom_dir = os.path.join(saved_dir, "custom_models")
    os.makedirs(custom_dir, exist_ok=True)
    joblib.dump(classifier, os.path.join(custom_dir, f"{model_id}.joblib"))
    with open(os.path.join(custom_dir, f"{model_id}.json"), "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)

    return classifier, metadata
