"""
Model Training and Benchmarking Pipeline
Trains 5 Baseline Models + 1 Self-Model (DeepFlowGuardNet)
Computes comprehensive metrics and serializes artifacts.
"""

import os
import time
import json
import numpy as np
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import (
    accuracy_score, precision_recall_fscore_support, 
    roc_auc_score, confusion_matrix
)
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.neural_network import MLPClassifier
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier

# Import our custom self-model
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from flowguard_net import FlowGuardNetClassifier

FEATURE_COLS = [
    'Destination_Port', 'Flow_Duration', 'Total_Fwd_Packets',
    'Total_Backward_Packets', 'Total_Length_of_Fwd_Packets',
    'Total_Length_of_Bwd_Packets', 'Fwd_Packet_Length_Max',
    'Fwd_Packet_Length_Min', 'Fwd_Packet_Length_Mean',
    'Fwd_Packet_Length_Std', 'Bwd_Packet_Length_Max',
    'Bwd_Packet_Length_Min', 'Bwd_Packet_Length_Mean',
    'Bwd_Packet_Length_Std', 'Flow_Bytes_s', 'Flow_Packets_s',
    'Flow_IAT_Mean', 'Flow_IAT_Std', 'Flow_IAT_Max', 'Flow_IAT_Min',
    'Fwd_IAT_Total', 'Bwd_IAT_Total', 'Fwd_Header_Length',
    'Bwd_Header_Length', 'Fwd_Packets_s', 'Bwd_Packets_s',
    'Packet_Length_Variance', 'FIN_Flag_Count', 'SYN_Flag_Count',
    'RST_Flag_Count', 'PSH_Flag_Count', 'ACK_Flag_Count',
    'URG_Flag_Count', 'Down_Up_Ratio', 'Average_Packet_Size'
]

def load_and_preprocess(csv_path):
    print(f"Loading data from: {csv_path}")
    df = pd.read_csv(csv_path)
    df = df.replace([np.inf, -np.inf], np.nan).fillna(0)
    
    X = df[FEATURE_COLS]
    y_raw = df['Label']
    
    le = LabelEncoder()
    y = le.fit_transform(y_raw)
    
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.25, random_state=42, stratify=y
    )
    
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    return X_train_scaled, X_test_scaled, y_train, y_test, scaler, le

def evaluate_model(name, model, X_train, y_train, X_test, y_test, num_classes):
    print(f"\n--- Training: {name} ---")
    start_train = time.time()
    model.fit(X_train, y_train)
    train_time = time.time() - start_train
    
    # Measure latency on 1000 samples
    test_subset = X_test[:1000]
    start_infer = time.time()
    _ = model.predict(test_subset)
    infer_latency_ms = ((time.time() - start_infer) / len(test_subset)) * 1000
    
    # Full test predictions
    y_pred = model.predict(X_test)
    probs = None
    if hasattr(model, 'predict_proba'):
        try:
            probs = model.predict_proba(X_test)
        except Exception:
            pass
            
    acc = accuracy_score(y_test, y_pred)
    prec_w, rec_w, f1_w, _ = precision_recall_fscore_support(y_test, y_pred, average='weighted', zero_division=0)
    prec_m, rec_m, f1_m, _ = precision_recall_fscore_support(y_test, y_pred, average='macro', zero_division=0)
    
    auc = None
    if probs is not None:
        try:
            auc = roc_auc_score(y_test, probs, multi_class='ovr', average='macro')
        except Exception as e:
            print(f"AUC calculation skipped for {name}: {e}")
            auc = 0.0
    else:
        auc = 0.0
        
    cm = confusion_matrix(y_test, y_pred).tolist()
    
    print(f"[{name}] Acc: {acc:.4f} | F1-Score: {f1_w:.4f} | Macro F1: {f1_m:.4f} | AUC: {auc if auc else 0:.4f} | Train Time: {train_time:.2f}s | Latency: {infer_latency_ms:.3f}ms")
    
    return {
        'model_name': name,
        'accuracy': float(acc),
        'precision_weighted': float(prec_w),
        'recall_weighted': float(rec_w),
        'f1_weighted': float(f1_w),
        'precision_macro': float(prec_m),
        'recall_macro': float(rec_m),
        'f1_macro': float(f1_m),
        'roc_auc': float(auc) if auc is not None else None,
        'train_time_sec': float(train_time),
        'inference_latency_ms': float(infer_latency_ms),
        'confusion_matrix': cm
    }

def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_path = os.path.join(base_dir, 'data', 'cic_flow_sample_50k.csv')
    saved_models_dir = os.path.join(base_dir, 'saved_models')
    os.makedirs(saved_models_dir, exist_ok=True)
    
    X_train, X_test, y_train, y_test, scaler, le = load_and_preprocess(data_path)
    num_classes = len(le.classes_)
    
    # Save scaler and label encoder
    joblib.dump(scaler, os.path.join(saved_models_dir, 'scaler.joblib'))
    joblib.dump(le, os.path.join(saved_models_dir, 'label_encoder.joblib'))
    
    models = {
        'Logistic Regression (Baseline)': LogisticRegression(max_iter=500, random_state=42),
        'Random Forest': RandomForestClassifier(n_estimators=100, max_depth=16, n_jobs=-1, random_state=42),
        'LightGBM': LGBMClassifier(n_estimators=100, learning_rate=0.08, num_leaves=31, random_state=42, verbose=-1),
        'XGBoost': XGBClassifier(n_estimators=100, learning_rate=0.08, max_depth=6, eval_metric='mlogloss', random_state=42),
        'MLP (Scikit-Learn)': MLPClassifier(hidden_layer_sizes=(128, 64), max_iter=40, random_state=42),
        'DeepFlowGuardNet (Self-Model)': FlowGuardNetClassifier(epochs=12, batch_size=128, lr=0.001)
    }
    
    benchmark_results = {}
    feature_importances = {}
    
    for name, model in models.items():
        metrics = evaluate_model(name, model, X_train, y_train, X_test, y_test, num_classes)
        benchmark_results[name] = metrics
        
        # Save model
        clean_name = name.lower().replace(' ', '_').replace('(', '').replace(')', '').replace('-', '_')
        model_save_path = os.path.join(saved_models_dir, f"{clean_name}.joblib")
        joblib.dump(model, model_save_path)
        print(f"Saved {name} to {model_save_path}")
        
        # Capture feature importances if present
        if hasattr(model, 'feature_importances_'):
            importances = model.feature_importances_.tolist()
            feature_importances[name] = dict(zip(FEATURE_COLS, importances))
            
    # Save benchmark metrics and feature importance
    meta = {
        'classes': le.classes_.tolist(),
        'feature_cols': FEATURE_COLS,
        'results': benchmark_results,
        'feature_importances': feature_importances,
        'test_set_size': len(y_test),
        'train_set_size': len(y_train)
    }
    
    metrics_json_path = os.path.join(saved_models_dir, 'benchmark_metrics.json')
    with open(metrics_json_path, 'w') as f:
        json.dump(meta, f, indent=4)
        
    print(f"\nAll benchmark results successfully saved to: {metrics_json_path}")

if __name__ == '__main__':
    main()
