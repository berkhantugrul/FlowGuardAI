"""
Hybrid Unsupervised Zero-Day Anomaly Detection Engine
Combines:
1. PyTorch Deep Bottleneck Autoencoder (trained exclusively on BENIGN encrypted flows)
2. Scikit-Learn Isolation Forest (unsupervised tree-isolation boundary on BENIGN manifold)

Detects unknown/zero-day network anomalies without requiring labeled attack signatures,
and exposes per-feature reconstruction residuals for explainability.
"""

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
from sklearn.ensemble import IsolationForest


class DeepFlowAutoencoder(nn.Module):
    """
    Symmetric bottleneck autoencoder for 35-dimensional standardized flow telemetry.
    Architecture: 35 -> 24 -> 12 -> 6 (latent) -> 12 -> 24 -> 35
    """
    def __init__(self, input_dim=35, latent_dim=6):
        super().__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 24),
            nn.LayerNorm(24),
            nn.LeakyReLU(0.1),
            nn.Dropout(0.1),
            nn.Linear(24, 12),
            nn.LayerNorm(12),
            nn.LeakyReLU(0.1),
            nn.Linear(12, latent_dim),
            nn.LeakyReLU(0.1),
        )
        self.decoder = nn.Sequential(
            nn.Linear(latent_dim, 12),
            nn.LayerNorm(12),
            nn.LeakyReLU(0.1),
            nn.Linear(12, 24),
            nn.LayerNorm(24),
            nn.LeakyReLU(0.1),
            nn.Linear(24, input_dim),
        )

    def forward(self, x):
        z = self.encoder(x)
        x_hat = self.decoder(z)
        return x_hat, z


class HybridZeroDayDetector:
    """
    Fuses Deep Autoencoder reconstruction error with Isolation Forest isolation depth.
    All parameters are trained strictly on BENIGN traffic so unseen attack families trigger
    high reconstruction error and short isolation paths.
    """
    def __init__(self, input_dim=35, latent_dim=6, epochs=20, batch_size=128, lr=0.002):
        self.input_dim = input_dim
        self.latent_dim = latent_dim
        self.epochs = epochs
        self.batch_size = batch_size
        self.lr = lr

        self.autoencoder = DeepFlowAutoencoder(input_dim=input_dim, latent_dim=latent_dim)
        self.iforest = IsolationForest(
            n_estimators=200,
            max_samples=256,
            contamination=0.02,
            random_state=42,
            n_jobs=-1,
        )

        # Calibrated on benign validation split
        self.ae_p50 = 0.05
        self.ae_p95 = 0.50
        self.ae_p99 = 1.20
        self.if_p05 = -0.05
        self.if_p50 = 0.12
        self.training_loss_history = []
        self.is_fitted = False

    def fit(self, X_benign_train, X_benign_val=None):
        """
        Train both DeepFlowAutoencoder and IsolationForest exclusively on BENIGN flows.
        """
        X_tr = np.asarray(X_benign_train, dtype=np.float32)
        X_va = np.asarray(X_benign_val, dtype=np.float32) if X_benign_val is not None else X_tr

        # 1. Train PyTorch Autoencoder
        torch.manual_seed(42)
        self.autoencoder.train()
        dataset = TensorDataset(torch.tensor(X_tr, dtype=torch.float32))
        loader = DataLoader(dataset, batch_size=self.batch_size, shuffle=True)

        optimizer = optim.AdamW(self.autoencoder.parameters(), lr=self.lr, weight_decay=1e-4)
        criterion = nn.MSELoss()

        self.training_loss_history = []
        for epoch in range(self.epochs):
            epoch_loss = 0.0
            count = 0
            for (batch_x,) in loader:
                optimizer.zero_grad()
                recon, _ = self.autoencoder(batch_x)
                loss = criterion(recon, batch_x)
                loss.backward()
                optimizer.step()
                epoch_loss += float(loss.item()) * len(batch_x)
                count += len(batch_x)
            self.training_loss_history.append(round(epoch_loss / max(count, 1), 6))

        # Calibrate AE MSE thresholds on benign validation data
        self.autoencoder.eval()
        with torch.no_grad():
            val_t = torch.tensor(X_va, dtype=torch.float32)
            val_recon, _ = self.autoencoder(val_t)
            val_mse = torch.mean((val_t - val_recon) ** 2, dim=1).numpy()

        self.ae_p50 = float(np.percentile(val_mse, 50))
        self.ae_p95 = float(np.percentile(val_mse, 95))
        self.ae_p99 = float(np.percentile(val_mse, 99))

        # 2. Train Isolation Forest on benign training data
        self.iforest.fit(X_tr)
        if_val_scores = self.iforest.decision_function(X_va)
        self.if_p05 = float(np.percentile(if_val_scores, 5))
        self.if_p50 = float(np.percentile(if_val_scores, 50))

        self.is_fitted = True
        return self

    def score_batch(self, X_scaled, feature_names=None):
        """
        Compute unsupervised anomaly scores for a batch of standardized flows.
        Returns dict with arrays:
          - ae_mse: raw reconstruction MSE per flow
          - ae_score: normalized 0..100 autoencoder anomaly score
          - iforest_score: normalized 0..100 Isolation Forest anomaly score
          - hybrid_score: fused 0..100 Zero-Day Anomaly Index
          - is_anomaly: boolean flag (hybrid_score >= 65)
          - per_feature_sq_err: (N, D) squared reconstruction residuals
          - top_anomaly_features: list of top-3 anomalous feature dicts per flow
        """
        X_np = np.asarray(X_scaled, dtype=np.float32)
        self.autoencoder.eval()
        with torch.no_grad():
            x_t = torch.tensor(X_np, dtype=torch.float32)
            recon, _ = self.autoencoder(x_t)
            sq_err = ((x_t - recon) ** 2).numpy()  # (N, D)
            ae_mse = np.mean(sq_err, axis=1)

        # Smooth log-calibrated scaling: p50 -> ~10, p95 -> ~60, p99 -> ~85, >>p99 -> ~99.5
        denom = max(self.ae_p99 - self.ae_p50, 1e-5)
        ae_ratio = np.maximum(ae_mse - self.ae_p50, 0.0) / denom
        ae_score = 100.0 * (1.0 - np.exp(-1.8 * ae_ratio))
        ae_score = np.clip(ae_score, 0.0, 100.0)

        # Isolation Forest decision_function: higher = more normal, negative = outlier
        if_raw = self.iforest.decision_function(X_np)
        if_span = max(self.if_p50 - self.if_p05, 1e-5)
        # Map: >= p50 -> ~0, p05 -> ~65, below p05 -> up to 100
        if_norm = (self.if_p50 - if_raw) / if_span
        iforest_score = np.clip(65.0 * np.maximum(if_norm, 0.0), 0.0, 100.0)
        # Smooth saturation above 65
        high_mask = if_norm > 1.0
        if np.any(high_mask):
            excess = if_norm[high_mask] - 1.0
            iforest_score[high_mask] = 65.0 + 35.0 * (1.0 - np.exp(-1.2 * excess))

        hybrid_score = np.clip(0.60 * ae_score + 0.40 * iforest_score, 0.0, 100.0)
        is_anomaly = hybrid_score >= 65.0

        top_features_list = []
        if feature_names is not None:
            for i in range(len(X_np)):
                row_err = sq_err[i]
                total_err = float(np.sum(row_err)) + 1e-8
                top_idx = np.argsort(row_err)[::-1][:4]
                top_features_list.append([
                    {
                        "feature": feature_names[j],
                        "reconstruction_error": round(float(row_err[j]), 4),
                        "error_share_pct": round(float(row_err[j] / total_err * 100.0), 1),
                    }
                    for j in top_idx
                ])

        return {
            "ae_mse": ae_mse,
            "ae_score": ae_score,
            "iforest_score": iforest_score,
            "hybrid_score": hybrid_score,
            "is_anomaly": is_anomaly,
            "per_feature_sq_err": sq_err,
            "top_anomaly_features": top_features_list,
        }
