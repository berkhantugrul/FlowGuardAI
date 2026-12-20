"""
Self-Model Implementation: DeepFlowGuardNet
An Attention-Enhanced Residual 1D-Convolutional Neural Network tailored for
Encrypted Network Traffic Flow-Behavior Classification.
"""

import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
from sklearn.base import BaseEstimator, ClassifierMixin

class FlowAttentionBlock(nn.Module):
    """
    Squeeze-and-Excitation channel/feature attention mechanism.
    Dynamically weighs statistical flow attributes (e.g. packet size bursts vs timing IATs).
    """
    def __init__(self, channels, reduction=4):
        super(FlowAttentionBlock, self).__init__()
        self.fc1 = nn.Linear(channels, max(channels // reduction, 8))
        self.relu = nn.ReLU(inplace=True)
        self.fc2 = nn.Linear(max(channels // reduction, 8), channels)
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        # x shape: (batch_size, channels)
        w = self.fc1(x)
        w = self.relu(w)
        w = self.fc2(w)
        w = self.sigmoid(w)
        return x * w

class ResidualDenseBlock(nn.Module):
    """
    Residual connection block with LayerNorm, LeakyReLU, and Dropout
    to prevent gradient degradation and preserve subtle flow variance patterns.
    """
    def __init__(self, in_features, out_features, dropout_rate=0.2):
        super(ResidualDenseBlock, self).__init__()
        self.linear1 = nn.Linear(in_features, out_features)
        self.ln1 = nn.LayerNorm(out_features)
        self.act1 = nn.LeakyReLU(0.1)
        self.dropout = nn.Dropout(dropout_rate)
        self.linear2 = nn.Linear(out_features, out_features)
        self.ln2 = nn.LayerNorm(out_features)
        self.act2 = nn.LeakyReLU(0.1)
        
        self.shortcut = nn.Identity() if in_features == out_features else nn.Linear(in_features, out_features)

    def forward(self, x):
        residual = self.shortcut(x)
        out = self.linear1(x)
        out = self.ln1(out)
        out = self.act1(out)
        out = self.dropout(out)
        out = self.linear2(out)
        out = self.ln2(out)
        out = self.act2(out + residual)
        return out

class DeepFlowGuardNetCore(nn.Module):
    """
    Core PyTorch Neural Network for Encrypted Flow Inspection.
    Combines 1D-CNN temporal feature aggregation + Flow-Attention + Residual Dense representation.
    """
    def __init__(self, input_dim=35, num_classes=6):
        super(DeepFlowGuardNetCore, self).__init__()
        
        # 1D Conv layer treats ordered flow features as continuous behavioral signal
        self.conv1 = nn.Conv1d(in_channels=1, out_channels=32, kernel_size=3, padding=1)
        self.bn1 = nn.BatchNorm1d(32)
        self.conv2 = nn.Conv1d(in_channels=32, out_channels=64, kernel_size=3, padding=1)
        self.bn2 = nn.BatchNorm1d(64)
        self.pool = nn.AdaptiveAvgPool1d(1) # outputs (batch, 64, 1)
        
        # Flow Attention
        self.attention = FlowAttentionBlock(64)
        
        # Dense residual processing
        self.res_block1 = ResidualDenseBlock(64, 128, dropout_rate=0.25)
        self.res_block2 = ResidualDenseBlock(128, 64, dropout_rate=0.20)
        
        # Classification Head
        self.classifier = nn.Sequential(
            nn.Linear(64, 32),
            nn.LeakyReLU(0.1),
            nn.Dropout(0.15),
            nn.Linear(32, num_classes)
        )

    def forward(self, x):
        # x shape: (batch_size, input_dim)
        batch_size = x.size(0)
        x_conv = x.unsqueeze(1) # (batch, 1, input_dim)
        
        h = torch.relu(self.bn1(self.conv1(x_conv)))
        h = torch.relu(self.bn2(self.conv2(h)))
        h = self.pool(h).squeeze(-1) # (batch, 64)
        
        # Channel-wise flow attention
        h_att = self.attention(h)
        
        # Residual projection
        h_res = self.res_block1(h_att)
        h_res = self.res_block2(h_res)
        
        logits = self.classifier(h_res)
        return logits

class FlowGuardNetClassifier(BaseEstimator, ClassifierMixin):
    """
    Scikit-Learn compatible wrapper for DeepFlowGuardNet.
    Seamlessly fits into cross-validation, model comparison tables, and inference pipelines.
    """
    def __init__(self, input_dim=35, num_classes=6, epochs=15, batch_size=128, lr=0.001, device=None):
        self.input_dim = input_dim
        self.num_classes = num_classes
        self.epochs = epochs
        self.batch_size = batch_size
        self.lr = lr
        self.device = device or ('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = None
        self.classes_ = None

    def fit(self, X, y):
        self.classes_ = np.unique(y)
        self.num_classes = len(self.classes_)
        self.input_dim = X.shape[1]
        
        self.model = DeepFlowGuardNetCore(input_dim=self.input_dim, num_classes=self.num_classes).to(self.device)
        criterion = nn.CrossEntropyLoss()
        optimizer = optim.AdamW(self.model.parameters(), lr=self.lr, weight_decay=1e-4)
        scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=self.epochs)
        
        X_tensor = torch.tensor(np.array(X, dtype=np.float32))
        y_tensor = torch.tensor(np.array(y, dtype=np.int64))
        
        dataset = TensorDataset(X_tensor, y_tensor)
        loader = DataLoader(dataset, batch_size=self.batch_size, shuffle=True)
        
        self.model.train()
        for epoch in range(self.epochs):
            for batch_x, batch_y in loader:
                batch_x, batch_y = batch_x.to(self.device), batch_y.to(self.device)
                optimizer.zero_grad()
                outputs = self.model(batch_x)
                loss = criterion(outputs, batch_y)
                loss.backward()
                optimizer.step()
            scheduler.step()
            
        return self

    def predict_proba(self, X):
        self.model.eval()
        X_tensor = torch.tensor(np.array(X, dtype=np.float32)).to(self.device)
        with torch.no_grad():
            logits = self.model(X_tensor)
            probs = torch.softmax(logits, dim=1).cpu().numpy()
        return probs

    def predict(self, X):
        probs = self.predict_proba(X)
        return np.argmax(probs, axis=1)
