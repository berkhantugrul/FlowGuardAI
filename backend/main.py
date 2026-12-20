"""
FastAPI Backend Server for FlowGuard AI
Provides REST endpoints for universal CSV / PCAP traffic analysis, model benchmarking,
LLM decision support, and report export.
"""

import os
import sys
import json
import io
import shutil
import tempfile
import time
from collections import Counter
import numpy as np
import pandas as pd
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
import joblib

# Add root and models dir
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(BASE_DIR, 'models')
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)
if MODELS_DIR not in sys.path:
    sys.path.append(MODELS_DIR)

import flowguard_net
from flowguard_net import FlowGuardNetClassifier
sys.modules['flowguard_net'] = flowguard_net

import anomaly_detector
from anomaly_detector import HybridZeroDayDetector, DeepFlowAutoencoder
sys.modules['anomaly_detector'] = anomaly_detector

import custom_model_builder
from custom_model_builder import (
    CustomWeightedFlowNet,
    CustomFlowNetClassifier,
    FEATURE_GROUPS,
    FEATURE_GROUP_META,
    TRAINING_DATASETS,
    train_custom_model,
)
sys.modules['custom_model_builder'] = custom_model_builder
sys.modules['models.custom_model_builder'] = custom_model_builder

from backend.universal_mapper import (
    map_and_normalize_dataframe,
    CANONICAL_FEATURES,
    find_label_column,
    normalize_ground_truth_label,
)
from backend.pcap_parser import parse_pcap_to_flows
from backend.report_generator import generate_incident_report_html
from models.xai_engine import explain_flow
from llm.engine import (
    DEFAULT_GEMINI_MODEL,
    analyze_traffic_flow,
    detect_llm_providers,
    synthesize_campaign_report,
    chat_soc_analyst,
    test_llm_connection,
)

app = FastAPI(title="FlowGuard AI API", version="3.0.0")

# Enable CORS for React frontend (default Vite port 5173 / localhost)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global model state
SAVED_MODELS_DIR = os.path.join(BASE_DIR, 'saved_models')
CUSTOM_MODELS_DIR = os.path.join(SAVED_MODELS_DIR, 'custom_models')
scaler = None
label_encoder = None
models_dict = {}
custom_models_meta = {}
benchmark_meta = {}
zero_day_detector = None
anomaly_metrics_meta = {}

def load_artifacts():
    global scaler, label_encoder, models_dict, custom_models_meta, benchmark_meta, zero_day_detector, anomaly_metrics_meta
    metrics_path = os.path.join(SAVED_MODELS_DIR, 'benchmark_metrics.json')
    scaler_path = os.path.join(SAVED_MODELS_DIR, 'scaler.joblib')
    le_path = os.path.join(SAVED_MODELS_DIR, 'label_encoder.joblib')
    
    with open(metrics_path, 'r') as f:
        benchmark_meta = json.load(f)
        
    scaler = joblib.load(scaler_path)
    label_encoder = joblib.load(le_path)
    
    model_mapping = {
        'DeepFlowGuardNet (Self-Model)': 'deepflowguardnet_self_model.joblib',
        'Random Forest': 'random_forest.joblib',
        'XGBoost': 'xgboost.joblib',
        'LightGBM': 'lightgbm.joblib',
        'MLP (Scikit-Learn)': 'mlp_scikit_learn.joblib',
        'Logistic Regression (Baseline)': 'logistic_regression_baseline.joblib'
    }
    
    for name, fname in model_mapping.items():
        fpath = os.path.join(SAVED_MODELS_DIR, fname)
        if os.path.exists(fpath):
            models_dict[name] = joblib.load(fpath)

    # Load persisted Custom Model Studio models
    if os.path.isdir(CUSTOM_MODELS_DIR):
        for fname in sorted(os.listdir(CUSTOM_MODELS_DIR)):
            if not fname.endswith('.json'):
                continue
            model_id = fname[:-5]
            meta_path = os.path.join(CUSTOM_MODELS_DIR, fname)
            model_path = os.path.join(CUSTOM_MODELS_DIR, f"{model_id}.joblib")
            if not os.path.exists(model_path):
                continue
            try:
                with open(meta_path, 'r', encoding='utf-8') as f:
                    meta = json.load(f)
                clf = joblib.load(model_path)
                display_name = meta.get('display_name') or f"{meta.get('model_name', model_id)} (Custom)"
                models_dict[display_name] = clf
                custom_models_meta[model_id] = meta
            except Exception as e:
                print(f"[CustomModels] Failed to load {model_id}: {e}")

    zd_path = os.path.join(SAVED_MODELS_DIR, 'zero_day_detector.joblib')
    if os.path.exists(zd_path):
        zero_day_detector = joblib.load(zd_path)

    am_path = os.path.join(SAVED_MODELS_DIR, 'anomaly_metrics.json')
    if os.path.exists(am_path):
        with open(am_path, 'r') as f:
            anomaly_metrics_meta = json.load(f)

load_artifacts()


def _get_baseline_benchmarks():
    """Return built-in 6-model benchmarks in percentage scale (0-100) for Studio comparison."""
    results = benchmark_meta.get("results", {})
    summary = {}
    for m_name, m_data in results.items():
        summary[m_name] = {
            "model_name": m_name,
            "accuracy": round(float(m_data.get("accuracy", 0.0)) * 100.0, 2),
            "f1_weighted": round(float(m_data.get("f1_weighted", 0.0)) * 100.0, 2),
            "f1_macro": round(float(m_data.get("f1_macro", 0.0)) * 100.0, 2),
            "precision_weighted": round(float(m_data.get("precision_weighted", 0.0)) * 100.0, 2),
            "recall_weighted": round(float(m_data.get("recall_weighted", 0.0)) * 100.0, 2),
            "inference_latency_ms": round(float(m_data.get("inference_latency_ms", 0.0)), 4),
            "is_self_model": "DeepFlowGuardNet" in m_name,
        }
    return summary

@app.get("/api/health")
def health():
    return {
        "status": "online",
        "models_loaded": list(models_dict.keys()),
        "classes": label_encoder.classes_.tolist(),
        "zero_day_detector_loaded": zero_day_detector is not None,
    }

@app.get("/api/ai-status")
def get_ai_status(ollama_url: str = "http://127.0.0.1:11434"):
    providers = detect_llm_providers(ollama_url=ollama_url)
    return {
        "providers": providers,
        "zero_day_metrics": anomaly_metrics_meta,
        "xai_capabilities": [
            "Integrated Gradients (PyTorch DeepFlowGuardNet Autograd, m=64)",
            "Exact TreeSHAP (XGBoost & LightGBM C++ pred_contribs)",
            "Live Squeeze-and-Excitation (SE) Flow-Attention Gates",
            "Gradient-Based Counterfactual Explanations (Wachter et al.)",
            "Unsupervised Autoencoder Per-Feature Reconstruction Attribution",
        ],
    }

@app.get("/api/benchmarks")
def get_benchmarks():
    return benchmark_meta

@app.get("/api/stress-test")
def get_stress_test_report():
    report_path = os.path.join(SAVED_MODELS_DIR, 'generalization_report.json')
    if os.path.exists(report_path):
        with open(report_path, 'r') as f:
            return json.load(f)
    return {"status": "not_generated"}

AVAILABLE_DATASETS = {
    'cic_baseline': {
        'id': 'cic_baseline',
        'name': 'CIC-IDS2017 Real Kaggle Stream (240 Flows)',
        'filename': 'real_cicids2017_live_sample.csv',
        'desc': 'Unseen held-out real Kaggle CIC-IDS2017 flows across all 6 attack classes'
    },
    'unsw_multi': {
        'id': 'unsw_multi',
        'name': 'UNSW-NB15 Multi-Attack (Sample Stream)',
        'filename': 'unsw_nb15_sample.csv',
        'desc': 'High-entropy web injections, authentication brute-force and port scans'
    },
    'ddos_volumetric': {
        'id': 'ddos_volumetric',
        'name': 'CIC-DDoS2019 Volumetric Floods (Sample Stream)',
        'filename': 'cic_ddos2019_sample.csv',
        'desc': 'High-cadence TCP SYN flood and application-layer HTTP worker floods'
    },
    'botiot_threats': {
        'id': 'botiot_threats',
        'name': 'BoT-IoT Smart Device Network (Sample Stream)',
        'filename': 'botiot_sample.csv',
        'desc': 'IoT botnet probes, credential scans and multi-protocol floods'
    },
    'ctu13_botnet': {
        'id': 'ctu13_botnet',
        'name': 'CTU-13 Encrypted Botnet Stream (Sample Stream)',
        'filename': 'ctu13_botnet_sample.csv',
        'desc': 'Encrypted command-and-control beaconing, fast-flux and volumetric attacks'
    },
    'wireshark_pcap': {
        'id': 'wireshark_pcap',
        'name': 'Wireshark Raw PCAP Capture (Sample)',
        'filename': 'sample_capture.pcap',
        'desc': 'Raw network packet capture parsed into bidirectional flows'
    }
}

@app.get("/api/datasets")
def get_datasets():
    return list(AVAILABLE_DATASETS.values())

@app.get("/api/load-dataset")
def load_dataset(dataset_id: str = "cic_baseline", model_name: str = "DeepFlowGuardNet (Self-Model)"):
    if dataset_id not in AVAILABLE_DATASETS:
        dataset_id = "cic_baseline"
    meta = AVAILABLE_DATASETS[dataset_id]
    fpath = os.path.join(BASE_DIR, 'data', meta['filename'])
    
    if meta['filename'].endswith('.pcap'):
        df_raw = parse_pcap_to_flows(fpath)
    else:
        df_raw = pd.read_csv(fpath)
        if len(df_raw) > 250:
            df_raw = df_raw.sample(n=250, random_state=42).reset_index(drop=True)
            
    return process_dataframe_inference(df_raw, model_name, meta['name'])

@app.get("/api/sample-data")
def get_sample_data(model_name: str = "DeepFlowGuardNet (Self-Model)"):
    """Returns predictions on pre-staged live traffic sample"""
    return load_dataset("cic_baseline", model_name)

def process_dataframe_inference(df_raw, model_name, filename):
    if len(df_raw) > 500:
        df_eval = df_raw.sample(n=500, random_state=42).reset_index(drop=True)
    else:
        df_eval = df_raw.copy().reset_index(drop=True)

    df_norm, mapping_report = map_and_normalize_dataframe(df_eval)
    X_scaled = scaler.transform(df_norm[CANONICAL_FEATURES])
    total_eval_flows = len(X_scaled)

    # Detect Ground Truth labels in uploaded data (handles Kaggle leading spaces, BOM, CIC/UNSW/BoT-IoT names)
    has_ground_truth = False
    ground_truth_col = find_label_column(df_eval.columns)
    y_true_indices = None

    if ground_truth_col:
        raw_labels = df_eval[ground_truth_col].astype(str).str.strip()
        mapped_labels = raw_labels.apply(normalize_ground_truth_label)
        valid_set = set(label_encoder.classes_)
        valid_mask = mapped_labels.isin(valid_set)
        if valid_mask.sum() >= 0.3 * len(df_eval):
            has_ground_truth = True
            y_true_indices = np.array([label_encoder.transform([v])[0] if v in valid_set else -1 for v in mapped_labels])

    # Run ALL models for comparative evaluation
    all_model_preds = {}
    all_model_confs = {}
    model_comparisons = []

    for m_name, clf in models_dict.items():
        t0 = time.perf_counter()
        p_idx = clf.predict(X_scaled)
        dt = time.perf_counter() - t0
        latency_ms = (dt / max(total_eval_flows, 1)) * 1000.0
        fps = total_eval_flows / max(dt, 1e-6)

        p_labels = label_encoder.inverse_transform(p_idx)
        all_model_preds[m_name] = p_labels

        if hasattr(clf, 'predict_proba'):
            try:
                probs = clf.predict_proba(X_scaled)
                confs = np.max(probs, axis=1)
            except Exception:
                confs = np.ones(total_eval_flows) * 0.98
        else:
            confs = np.ones(total_eval_flows) * 0.98
        all_model_confs[m_name] = confs

        threats_count = int(np.sum(p_labels != 'BENIGN'))
        threat_pct = round((threats_count / max(total_eval_flows, 1)) * 100.0, 1)

        counts = dict(Counter(p_labels))

        custom_display_names = {m.get('display_name') for m in custom_models_meta.values()}
        comp_item = {
            'model_name': m_name,
            'is_self_model': 'DeepFlowGuardNet' in m_name,
            'is_custom_model': m_name in custom_display_names,
            'latency_ms': round(float(latency_ms), 4),
            'throughput_fps': int(round(fps)),
            'threats_detected': threats_count,
            'threat_percentage': threat_pct,
            'class_breakdown': counts,
            'accuracy': None,
            'f1_weighted': None,
            'f1_macro': None,
            'precision': None,
            'recall': None
        }

        if has_ground_truth and y_true_indices is not None:
            eval_mask = y_true_indices >= 0
            if eval_mask.sum() > 0:
                y_eval_true = y_true_indices[eval_mask]
                y_eval_pred = p_idx[eval_mask]
                comp_item['accuracy'] = round(float(accuracy_score(y_eval_true, y_eval_pred) * 100.0), 2)
                comp_item['f1_weighted'] = round(float(f1_score(y_eval_true, y_eval_pred, average='weighted', zero_division=0) * 100.0), 2)
                comp_item['f1_macro'] = round(float(f1_score(y_eval_true, y_eval_pred, average='macro', zero_division=0) * 100.0), 2)
                comp_item['precision'] = round(float(precision_score(y_eval_true, y_eval_pred, average='weighted', zero_division=0) * 100.0), 2)
                comp_item['recall'] = round(float(recall_score(y_eval_true, y_eval_pred, average='weighted', zero_division=0) * 100.0), 2)

        model_comparisons.append(comp_item)

    # Compute Ensemble Consensus
    consensus_labels = []
    consensus_ratios = []
    unanimous_count = 0
    majority_count = 0
    disputed_count = 0

    model_names_list = list(models_dict.keys())
    total_models = len(model_names_list)

    for i in range(total_eval_flows):
        votes = [all_model_preds[m][i] for m in model_names_list]
        vote_counts = Counter(votes)
        top_label, top_count = vote_counts.most_common(1)[0]
        consensus_labels.append(top_label)
        consensus_ratios.append(f"{top_count}/{total_models}")

        if top_count == total_models:
            unanimous_count += 1
        elif top_count >= (total_models // 2 + 1):
            majority_count += 1
        else:
            disputed_count += 1

    # Agreement score per model against ensemble consensus
    for comp in model_comparisons:
        m = comp['model_name']
        m_preds = all_model_preds[m]
        agree = np.mean([1 if m_preds[i] == consensus_labels[i] else 0 for i in range(total_eval_flows)])
        comp['consensus_agreement'] = round(float(agree * 100.0), 1)

    # Sort model comparisons: if ground truth, sort by F1 desc; otherwise by agreement desc
    if has_ground_truth:
        model_comparisons.sort(key=lambda x: (x['f1_weighted'] or 0), reverse=True)
    else:
        model_comparisons.sort(key=lambda x: x['consensus_agreement'], reverse=True)

    # Flows generation using the active/selected model
    if model_name not in models_dict:
        model_name = 'DeepFlowGuardNet (Self-Model)'
    
    chosen_preds = all_model_preds[model_name]
    chosen_confs = all_model_confs[model_name]

    # Run Unsupervised Hybrid Zero-Day Anomaly Detector (PyTorch Deep Autoencoder + Isolation Forest)
    zd_batch = None
    if zero_day_detector is not None:
        zd_batch = zero_day_detector.score_batch(X_scaled, feature_names=CANONICAL_FEATURES)

    def calc_sev(cls, is_zd_suspect=False):
        if 'DDoS' in cls: return 'CRITICAL'
        if 'Web_Attack' in cls or is_zd_suspect: return 'HIGH'
        if 'PortScan' in cls: return 'MEDIUM'
        return 'SAFE'

    flows = []
    severities = {'CRITICAL': 0, 'HIGH': 0, 'MEDIUM': 0, 'SAFE': 0}
    zero_day_suspects_count = 0
    unsupervised_anomalies_count = 0
    class_dist_counter = Counter()
    port_counter = Counter()

    for idx in range(total_eval_flows):
        row_dict = df_norm.iloc[idx].to_dict()
        cls = chosen_preds[idx]
        conf = float(chosen_confs[idx])

        zd_score = round(float(zd_batch['hybrid_score'][idx]), 1) if zd_batch else 0.0
        ae_score = round(float(zd_batch['ae_score'][idx]), 1) if zd_batch else 0.0
        ae_mse = round(float(zd_batch['ae_mse'][idx]), 5) if zd_batch else 0.0
        if_score = round(float(zd_batch['iforest_score'][idx]), 1) if zd_batch else 0.0
        is_anom = bool(zd_batch['is_anomaly'][idx]) if zd_batch else False
        is_zd_suspect = bool(is_anom and (cls == 'BENIGN' or conf < 0.75))

        if is_anom:
            unsupervised_anomalies_count += 1
        if is_zd_suspect:
            zero_day_suspects_count += 1

        sev = calc_sev(cls, is_zd_suspect=is_zd_suspect)
        severities[sev] += 1
        class_dist_counter[cls] += 1
        dst_port = int(row_dict.get('Destination_Port', 80))
        if cls != 'BENIGN' or is_zd_suspect:
            port_counter[dst_port] += 1

        votes_dict = {
            m: all_model_preds[m][idx] for m in model_names_list
        }

        flows.append({
            'id': idx,
            'port': dst_port,
            'duration_ms': round(float(row_dict.get('Flow_Duration', 0)) / 1000.0, 2),
            'flow_pkts_s': round(float(row_dict.get('Flow_Packets_s', 0)), 1),
            'flow_bytes_s': round(float(row_dict.get('Flow_Bytes_s', 0)), 1),
            'syn_flags': int(row_dict.get('SYN_Flag_Count', 0)),
            'psh_flags': int(row_dict.get('PSH_Flag_Count', 0)),
            'pred_class': cls,
            'confidence': round(conf * 100, 1),
            'severity': sev,
            'consensus_ratio': consensus_ratios[idx],
            'consensus_class': consensus_labels[idx],
            'model_votes': votes_dict,
            'zero_day_score': zd_score,
            'autoencoder_score': ae_score,
            'autoencoder_mse': ae_mse,
            'iforest_score': if_score,
            'is_unsupervised_anomaly': is_anom,
            'is_zero_day_suspect': is_zd_suspect,
            'top_anomaly_features': zd_batch['top_anomaly_features'][idx] if zd_batch else [],
            'raw_features': row_dict
        })

    mean_zd = round(float(np.mean(zd_batch['hybrid_score'])), 1) if zd_batch else 0.0
    max_zd = round(float(np.max(zd_batch['hybrid_score'])), 1) if zd_batch else 0.0
    top_targeted_ports = [{'port': int(p), 'count': int(c)} for p, c in port_counter.most_common(6)]

    return {
        'filename': filename,
        'total_flows': len(flows),
        'model_used': model_name,
        'mapping_report': mapping_report,
        'severity_breakdown': severities,
        'class_distribution': dict(class_dist_counter),
        'top_targeted_ports': top_targeted_ports,
        'has_ground_truth': has_ground_truth,
        'ground_truth_label_col': ground_truth_col,
        'model_comparisons': model_comparisons,
        'consensus_summary': {
            'total_models': total_models,
            'unanimous_rate': round((unanimous_count / max(total_eval_flows, 1)) * 100.0, 1),
            'unanimous_count': unanimous_count,
            'majority_count': majority_count,
            'disputed_count': disputed_count,
            'total_threats': int(np.sum([1 for c in consensus_labels if c != 'BENIGN'])),
            'fastest_model': min(model_comparisons, key=lambda x: x['latency_ms'])['model_name'],
            'top_model': model_comparisons[0]['model_name']
        },
        'zero_day_summary': {
            'detector_active': zd_batch is not None,
            'anomalies_detected': unsupervised_anomalies_count,
            'zero_day_suspects': zero_day_suspects_count,
            'mean_anomaly_score': mean_zd,
            'max_anomaly_score': max_zd,
            'threshold': 65.0,
        },
        'flows': flows
    }

@app.post("/api/upload-traffic")
async def upload_traffic(
    file: UploadFile = File(...),
    model_name: str = Form("DeepFlowGuardNet (Self-Model)")
):
    """
    Accepts CSV, PCAP, or PCAPNG traffic files.
    """
    filename = file.filename.lower()
    
    if filename.endswith(".csv"):
        contents = await file.read()
        try:
            df_raw = pd.read_csv(io.BytesIO(contents), low_memory=False, encoding_errors='replace')
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Failed to parse CSV file: {str(e)}")
        return process_dataframe_inference(df_raw, model_name, file.filename)
        
    elif filename.endswith((".pcap", ".pcapng", ".cap")):
        # Save temp file for scapy reader
        with tempfile.NamedTemporaryFile(delete=False, suffix=f"_{file.filename}") as tmp:
            shutil.copyfileobj(file.file, tmp)
            tmp_path = tmp.name
            
        try:
            df_raw = parse_pcap_to_flows(tmp_path)
            if len(df_raw) == 0:
                raise HTTPException(status_code=400, detail="No valid IP/TCP/UDP packets found in PCAP.")
            return process_dataframe_inference(df_raw, model_name, file.filename)
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Failed to process PCAP file: {str(e)}")
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)
    else:
        raise HTTPException(status_code=400, detail="Unsupported file format. Please upload .csv, .pcap, or .pcapng")

def _scale_single_flow(flow_record):
    df_single = pd.DataFrame([flow_record])
    df_norm, _ = map_and_normalize_dataframe(df_single)
    x_scaled = scaler.transform(df_norm[CANONICAL_FEATURES])[0]
    return df_norm.iloc[0].to_dict(), x_scaled


@app.post("/api/explain-flow")
async def explain_flow_endpoint(payload: dict):
    """
    Computes Real Mathematical XAI on demand:
    - Integrated Gradients (PyTorch DeepFlowGuardNet)
    - Exact TreeSHAP (XGBoost / LightGBM)
    - Live SE-Attention Gate Weights
    - Gradient-Based Counterfactual Explanation
    - Unsupervised Autoencoder Reconstruction Residuals
    """
    flow_record = payload.get("flow_record", {})
    model_pred = payload.get("predicted_class", None)
    active_model = payload.get("model_name", "DeepFlowGuardNet (Self-Model)")

    norm_dict, x_scaled = _scale_single_flow(flow_record)
    xai_result = explain_flow(
        flow_raw_dict=norm_dict,
        x_scaled_1d=x_scaled,
        scaler=scaler,
        label_encoder=label_encoder,
        feature_names=CANONICAL_FEATURES,
        models_dict=models_dict,
        zero_day_detector=zero_day_detector,
        active_model_name=active_model,
        predicted_class=model_pred,
    )
    return xai_result


@app.post("/api/analyze-threat")
def analyze_threat(payload: dict):
    try:
        payload = payload or {}
        flow_record = payload.get("flow_record") or {}
        model_pred = payload.get("predicted_class", "BENIGN")
        conf = float(payload.get("confidence", 0.98))
        api_key = payload.get("api_key", None)
        active_model = payload.get("model_name", "DeepFlowGuardNet (Self-Model)")
        llm_provider = payload.get("llm_provider", "auto")
        ollama_model = payload.get("ollama_model", None)
        ollama_url = payload.get("ollama_url", "http://127.0.0.1:11434")
        gemini_model = (payload.get("gemini_model") or "").strip() or DEFAULT_GEMINI_MODEL
        lang = payload.get("lang", "en")

        # Compute real mathematical XAI + Zero-Day breakdown first
        norm_dict, x_scaled = _scale_single_flow(flow_record)
        xai_data = explain_flow(
            flow_raw_dict=norm_dict,
            x_scaled_1d=x_scaled,
            scaler=scaler,
            label_encoder=label_encoder,
            feature_names=CANONICAL_FEATURES,
            models_dict=models_dict,
            zero_day_detector=zero_day_detector,
            active_model_name=active_model,
            predicted_class=model_pred,
        )

        advisory = analyze_traffic_flow(
            flow_dict=norm_dict,
            model_prediction=model_pred,
            confidence=conf / 100.0 if conf > 1.0 else conf,
            api_key=api_key,
            xai_data=xai_data,
            llm_provider=llm_provider,
            ollama_model=ollama_model,
            ollama_url=ollama_url,
            lang=lang,
            gemini_model=gemini_model,
        )
        return advisory
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"detail": f"Threat analysis failed: {str(e)}"},
        )


@app.post("/api/campaign-synthesis")
def campaign_synthesis_endpoint(payload: dict):
    try:
        payload = payload or {}
        dataset_summary = payload.get("dataset_summary") or {}
        lang = payload.get("lang", "en")
        api_key = payload.get("api_key", None)
        llm_provider = payload.get("llm_provider", "auto")
        ollama_model = payload.get("ollama_model", None)
        ollama_url = payload.get("ollama_url", "http://127.0.0.1:11434")
        gemini_model = (payload.get("gemini_model") or "").strip() or DEFAULT_GEMINI_MODEL

        return synthesize_campaign_report(
            dataset_summary=dataset_summary,
            lang=lang,
            api_key=api_key,
            llm_provider=llm_provider,
            ollama_model=ollama_model,
            ollama_url=ollama_url,
            gemini_model=gemini_model,
        )
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"detail": f"Campaign synthesis failed: {str(e)}"},
        )


@app.post("/api/ai-chat")
def ai_chat_endpoint(payload: dict):
    try:
        payload = payload or {}
        question = str(payload.get("question") or "")
        if not question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty.")
        dataset_summary = payload.get("dataset_summary") or {}
        selected_flow_context = payload.get("selected_flow", None)
        history = payload.get("history") or []
        lang = payload.get("lang", "en")
        api_key = payload.get("api_key", None)
        llm_provider = payload.get("llm_provider", "auto")
        ollama_model = payload.get("ollama_model", None)
        ollama_url = payload.get("ollama_url", "http://127.0.0.1:11434")
        gemini_model = (payload.get("gemini_model") or "").strip() or DEFAULT_GEMINI_MODEL

        return chat_soc_analyst(
            question=question,
            dataset_summary=dataset_summary,
            selected_flow_context=selected_flow_context,
            history=history,
            lang=lang,
            api_key=api_key,
            llm_provider=llm_provider,
            ollama_model=ollama_model,
            ollama_url=ollama_url,
            gemini_model=gemini_model,
        )
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"detail": f"AI chat failed: {str(e)}"},
        )

@app.post("/api/test-llm")
def test_llm_endpoint(payload: dict):
    payload = payload or {}
    provider = payload.get("provider") or payload.get("llm_provider") or "local"
    try:
        api_key = payload.get("api_key", None)
        ollama_url = payload.get("ollama_url", "http://127.0.0.1:11434")
        ollama_model = payload.get("ollama_model", "qwen2.5:3b")
        gemini_model = (payload.get("gemini_model") or "").strip() or DEFAULT_GEMINI_MODEL
        lang = payload.get("lang", "tr")
        return test_llm_connection(
            provider=provider,
            api_key=api_key,
            ollama_url=ollama_url,
            ollama_model=ollama_model,
            lang=lang,
            gemini_model=gemini_model,
        )
    except HTTPException:
        raise
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={
                "ok": False,
                "provider": provider,
                "model": None,
                "latency_ms": 0,
                "message": f"LLM test failed: {str(e)}",
                "detail": f"LLM test failed: {str(e)}",
            },
        )


@app.get("/api/custom-models")
def list_custom_models():
    saved_sorted = sorted(
        custom_models_meta.values(),
        key=lambda m: m.get("created_at", ""),
        reverse=True,
    )
    return {
        "feature_groups": FEATURE_GROUP_META,
        "classes": label_encoder.classes_.tolist(),
        "training_datasets": list(TRAINING_DATASETS.values()),
        "saved_models": saved_sorted,
        "baseline_benchmarks": _get_baseline_benchmarks(),
    }


@app.post("/api/custom-models/train")
def train_custom_model_endpoint(payload: dict):
    try:
        clf, metadata = train_custom_model(
            config=payload or {},
            data_dir=os.path.join(BASE_DIR, "data"),
            saved_dir=SAVED_MODELS_DIR,
            scaler=scaler,
            label_encoder=label_encoder,
            feature_names=CANONICAL_FEATURES,
        )
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=404, detail=str(fnf))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Custom model training failed: {str(e)}")

    model_id = metadata["model_id"]
    display_name = metadata["display_name"]
    if display_name in models_dict:
        display_name = f"{metadata['model_name']} ({model_id[-4:]})"
        metadata["display_name"] = display_name
        clf.display_name = display_name
        meta_path = os.path.join(CUSTOM_MODELS_DIR, f"{model_id}.json")
        model_path = os.path.join(CUSTOM_MODELS_DIR, f"{model_id}.joblib")
        joblib.dump(clf, model_path)
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(metadata, f, indent=2, ensure_ascii=False)

    models_dict[display_name] = clf
    custom_models_meta[model_id] = metadata

    return {
        "status": "trained",
        "model": metadata,
        "baseline_benchmarks": _get_baseline_benchmarks(),
        "models_loaded": list(models_dict.keys()),
    }


@app.delete("/api/custom-models/{model_id}")
def delete_custom_model_endpoint(model_id: str):
    safe_id = os.path.basename(model_id)
    meta = custom_models_meta.pop(safe_id, None)
    meta_path = os.path.join(CUSTOM_MODELS_DIR, f"{safe_id}.json")
    model_path = os.path.join(CUSTOM_MODELS_DIR, f"{safe_id}.joblib")

    if meta is None and not os.path.exists(meta_path) and not os.path.exists(model_path):
        raise HTTPException(status_code=404, detail=f"Custom model '{safe_id}' not found.")

    display_name = meta.get("display_name") if meta else None
    if display_name and display_name in models_dict:
        del models_dict[display_name]

    for fpath in (meta_path, model_path):
        if os.path.exists(fpath):
            os.remove(fpath)

    return {
        "status": "deleted",
        "model_id": safe_id,
        "display_name": display_name,
        "models_loaded": list(models_dict.keys()),
    }


@app.post("/api/export-report")
async def export_report(payload: dict):
    flow_data = payload.get("flow_record", {})
    analysis_data = payload.get("analysis", {})
    model_name = payload.get("model_name", "DeepFlowGuardNet")
    
    html = generate_incident_report_html(flow_data, analysis_data, model_name)
    return HTMLResponse(content=html, headers={
        "Content-Disposition": f"attachment; filename=Incident_Report_{analysis_data.get('detected_threat', 'Threat')}.html"
    })

@app.get("/api/download/paper")
def download_paper():
    doc_path = os.path.join(BASE_DIR, 'docs', 'Encrypted_Traffic_DDoS_WebAttack_Detection_Paper.docx')
    if not os.path.exists(doc_path):
        raise HTTPException(status_code=404, detail="Paper not found")
    return FileResponse(
        doc_path,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename="IEEE_Encrypted_Traffic_FlowGuard_Paper.docx"
    )

@app.get("/api/download/presentation")
def download_presentation():
    pptx_path = os.path.join(BASE_DIR, 'docs', 'FlowGuard_AI_Academic_Presentation.pptx')
    if not os.path.exists(pptx_path):
        raise HTTPException(status_code=404, detail="Presentation not found")
    return FileResponse(
        pptx_path,
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        filename="FlowGuard_Academic_Presentation.pptx"
    )

# Mount React production build as fallback/root static files
from fastapi.staticfiles import StaticFiles
frontend_dist = os.path.join(BASE_DIR, 'frontend', 'dist')
if os.path.exists(frontend_dist):
    app.mount("/", StaticFiles(directory=frontend_dist, html=True), name="frontend")

if __name__ == '__main__':
    import uvicorn
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)
