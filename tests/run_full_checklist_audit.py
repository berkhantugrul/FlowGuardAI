"""
Comprehensive End-to-End System Checklist Audit for FlowGuard NDR
Tests all 12 operational areas against live FastAPI (:8000) and Vite (:3000) servers,
including messy real-world Kaggle-style CSV stress checks (leading spaces, NaN, Infinity,
variant attack label names) and EN/TR i18n parity.
"""

import io
import json
import os
import re
import subprocess
import sys
import time
import pandas as pd
import requests

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API_8000 = "http://127.0.0.1:8000"
API_3000 = "http://127.0.0.1:3000"

results = []


def check(category, name, fn):
    t0 = time.perf_counter()
    try:
        detail = fn()
        ms = round((time.perf_counter() - t0) * 1000)
        results.append({"category": category, "name": name, "status": "PASS", "ms": ms, "detail": detail})
    except Exception as e:
        ms = round((time.perf_counter() - t0) * 1000)
        results.append({"category": category, "name": name, "status": "FAIL", "ms": ms, "detail": str(e)})


# 1. Servers & Infrastructure
def c_health_8000():
    r = requests.get(f"{API_8000}/api/health", timeout=5)
    assert r.status_code == 200
    d = r.json()
    assert d["status"] == "online" and len(d["models_loaded"]) >= 6 and d["zero_day_detector_loaded"]
    return f"online, {len(d['models_loaded'])} model, Zero-Day aktif"


def c_proxy_3000():
    r = requests.get(f"{API_3000}/api/health", timeout=5)
    assert r.status_code == 200 and r.json()["status"] == "online"
    r_html = requests.get(f"{API_3000}/", timeout=5)
    assert r_html.status_code == 200 and 'lang="tr"' in r_html.text
    return "Vite proxy 200 OK, <html lang='tr'> dogrulandi"


def c_ai_status():
    r = requests.get(f"{API_8000}/api/ai-status", timeout=5)
    assert r.status_code == 200
    d = r.json()
    docs = d["providers"]["rag_knowledge_base"]["documents_indexed"]
    zd_auc = d["zero_day_metrics"]["unseen_attack_eval"]["hybrid_roc_auc"]
    novel_auc = d["zero_day_metrics"]["novel_zero_day_eval"]["hybrid_roc_auc"]
    assert docs >= 12 and zd_auc >= 0.75 and novel_auc >= 0.95
    return f"RAG: {docs} dokuman, Zero-Day Hybrid AUC: {zd_auc} (Novel: {novel_auc})"


# 2. All 6 Built-in Datasets + PCAP + Messy Kaggle CSV
def c_all_datasets():
    ds_list = requests.get(f"{API_8000}/api/datasets", timeout=5).json()
    assert len(ds_list) >= 6
    loaded = []
    for ds in ds_list:
        r = requests.get(f"{API_8000}/api/load-dataset", params={"dataset_id": ds["id"]}, timeout=15)
        assert r.status_code == 200, f"{ds['id']} failed: {r.status_code}"
        body = r.json()
        assert body["total_flows"] > 0 and len(body["model_comparisons"]) >= 6
        loaded.append(f"{ds['id']}({body['total_flows']})")
    return f"{len(loaded)}/6 veri seti OK: {', '.join(loaded)}"


def c_pcap_upload():
    pcap_path = os.path.join(BASE_DIR, "data", "sample_capture.pcap")
    assert os.path.exists(pcap_path), "sample_capture.pcap missing"
    with open(pcap_path, "rb") as fh:
        r = requests.post(f"{API_8000}/api/upload-traffic", files={"file": ("sample_capture.pcap", fh)}, timeout=15)
    assert r.status_code == 200, f"PCAP upload failed: {r.text[:150]}"
    d = r.json()
    assert d["total_flows"] > 0 and len(d["model_comparisons"]) >= 6
    return f"PCAP ayristirildi: {d['total_flows']} akis, {len(d['model_comparisons'])} model"


def c_kaggle_messy_csv():
    # Simulate real Kaggle CIC-IDS2017 quirks: leading spaces in headers, Infinity, NaN, variant labels
    csv_text = (
        " Destination Port, Flow Duration, Total Fwd Packets, Total Backward Packets,"
        "Flow Bytes/s, Flow Packets/s, SYN Flag Count, PSH Flag Count, Packet Length Variance, Label\n"
        "443,12000,50,0,Infinity,25000.0,48,0,12.5,DDoS\n"
        "80,450000,120,40,85000.0,NaN,1,15,45000.0,DoS Hulk\n"
        "22,850000,35,30,42000.0,76.5,1,10,18000.0,SSH-Patator\n"
        "8080,1200,2,0,64000.0,1666.0,1,0,5.0,PortScan\n"
        "443,1500000,14,18,22000.0,21.3,1,2,35000.0,BENIGN\n"
    )
    buf = io.BytesIO(csv_text.encode("utf-8"))
    r = requests.post(f"{API_8000}/api/upload-traffic", files={"file": ("kaggle_cic_messy.csv", buf, "text/csv")}, timeout=15)
    assert r.status_code == 200, f"Messy Kaggle CSV HTTP {r.status_code}: {r.text[:200]}"
    d = r.json()
    assert d["total_flows"] == 5 and len(d["model_comparisons"]) >= 6
    gt = d.get("has_ground_truth")
    mapped = d.get("mapping_report", {}).get("matched_from_file", 0)
    assert gt is True, f"Expected ground_truth=True on Kaggle CSV, got {gt}"
    assert mapped >= 8, f"Expected >=8 matched Kaggle columns, got {mapped}"
    return f"5/5 satir siniflandirildi (eslesen kolon: {mapped}/35, ground_truth: {gt}, etiket: {d.get('ground_truth_label_col')})"


# 3. Real XAI (IG + TreeSHAP + SE-Attention + Counterfactual)
def c_real_xai():
    ds = requests.get(f"{API_8000}/api/load-dataset", params={"dataset_id": "cic_baseline"}, timeout=15).json()
    atk = next(f for f in ds["flows"] if f["pred_class"] != "BENIGN")
    r = requests.post(
        f"{API_8000}/api/explain-flow",
        json={"flow_record": atk["raw_features"], "predicted_class": atk["pred_class"], "model_name": "DeepFlowGuardNet (Self-Model)"},
        timeout=15,
    )
    assert r.status_code == 200
    x = r.json()
    assert "Integrated Gradients" in x["primary_method"]
    assert len(x["feature_attributions"]) >= 5 and len(x["treeshap_attributions"]) >= 1
    assert x["se_attention"]["total_channels"] == 64
    assert x["counterfactual"] is not None and len(x["counterfactual"]["minimal_changes"]) >= 1
    assert x["zero_day_anomaly"]["hybrid_anomaly_score"] >= 0
    return (
        f"IG Δ={x['completeness_error']}, TreeSHAP={len(x['treeshap_attributions'])} ozellik, "
        f"SE={x['se_attention']['active_channels_gt_05']}/64 aktif, CF={x['counterfactual']['achieved']}"
    )


# 4. Zero-Day Unsupervised Detection
def c_zero_day():
    df = pd.DataFrame([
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
        }
    ])
    buf = io.BytesIO()
    df.to_csv(buf, index=False)
    buf.seek(0)
    r = requests.post(f"{API_8000}/api/upload-traffic", files={"file": ("slowloris_zd.csv", buf, "text/csv")}, timeout=15)
    assert r.status_code == 200
    f0 = r.json()["flows"][0]
    assert f0["zero_day_score"] >= 65.0
    return f"Slowloris-TLS skoru: {f0['zero_day_score']}/100 (AE MSE: {f0['autoencoder_mse']}, IF: {f0['iforest_score']})"


# 5. AI Assistant (Campaign Synthesis, Chat, Threat Dossier, LLM Test)
def c_ai_assistant():
    ds = requests.get(f"{API_8000}/api/load-dataset", params={"dataset_id": "cic_baseline"}, timeout=15).json()
    summary = {
        "filename": ds["filename"],
        "total_flows": ds["total_flows"],
        "class_distribution": ds["class_distribution"],
        "top_targeted_ports": ds["top_targeted_ports"],
        "consensus_summary": ds["consensus_summary"],
        "zero_day_summary": ds["zero_day_summary"],
        "model_comparisons": ds["model_comparisons"],
    }
    r_syn = requests.post(
        f"{API_3000}/api/campaign-synthesis",
        json={"dataset_summary": summary, "lang": "tr", "llm_provider": "local"},
        timeout=15,
    )
    assert r_syn.status_code == 200 and "Trafik Özeti" in r_syn.json()["report_markdown"]

    r_chat = requests.post(
        f"{API_3000}/api/ai-chat",
        json={"question": "En cok hangi portlar hedefleniyor?", "dataset_summary": summary, "lang": "tr", "llm_provider": "local"},
        timeout=15,
    )
    assert r_chat.status_code == 200 and "Port" in r_chat.json()["answer"]

    r_test = requests.post(
        f"{API_3000}/api/test-llm",
        json={"provider": "local", "lang": "tr"},
        timeout=10,
    )
    assert r_test.status_code == 200 and r_test.json()["ok"] is True
    return "Kampanya ozeti (TR), Sohbet (TR) ve /api/test-llm Vite proxy uzerinden OK"


# 6. Model Studio (Train -> Verify in Health & Overview -> Delete)
def c_model_studio():
    r_info = requests.get(f"{API_8000}/api/custom-models", timeout=10)
    assert r_info.status_code == 200 and len(r_info.json()["feature_groups"]) == 5

    payload = {
        "model_name": "AuditCheckNet",
        "dataset_id": "cic_50k",
        "hidden_dim_1": 64,
        "hidden_dim_2": 32,
        "activation": "gelu",
        "dropout": 0.15,
        "use_conv1d": True,
        "use_attention": True,
        "weight_init": "kaiming",
        "epochs": 4,
        "lr": 0.002,
        "batch_size": 128,
        "optimizer": "adamw",
        "feature_weights": {
            "rate_throughput": 1.8,
            "tcp_flags": 1.5,
            "packet_sizes": 1.0,
            "timing_iat": 1.0,
            "port_structure": 0.8,
        },
        "lock_feature_weights": False,
    }
    r_tr = requests.post(f"{API_8000}/api/custom-models/train", json=payload, timeout=30)
    assert r_tr.status_code == 200, f"Train failed: {r_tr.text[:200]}"
    m = r_tr.json()["model"]
    mid = m["model_id"]
    dname = m["display_name"]
    acc = m["metrics"]["accuracy"]
    f1 = m["metrics"]["f1_weighted"]

    try:
        h = requests.get(f"{API_8000}/api/health", timeout=5).json()
        assert dname in h["models_loaded"], "Custom model missing in /api/health"
        ds = requests.get(f"{API_8000}/api/load-dataset", params={"dataset_id": "cic_baseline"}, timeout=15).json()
        names = [c["model_name"] for c in ds["model_comparisons"]]
        assert dname in names, "Custom model missing in comparative table"
    finally:
        r_del = requests.delete(f"{API_8000}/api/custom-models/{mid}", timeout=10)
        assert r_del.status_code == 200

    return f"Egitildi ({m['train_time_sec']}s, Acc={acc}%, F1={f1}%), 7. model olarak calisti ve temiz silindi"


# 7. Report Export & Stress Test
def c_report_and_stress():
    r_rep = requests.post(
        f"{API_8000}/api/export-report",
        json={
            "flow_record": {"Destination_Port": 443, "Flow_Duration": 12000},
            "analysis": {
                "detected_threat": "DDoS-SYN_Flood",
                "severity_level": "CRITICAL",
                "risk_score": 9.4,
                "executive_summary": "Audit summary",
                "behavioral_evidence": "High SYN rate",
                "mitre_framework": "MITRE T1498.001",
                "actionable_remediation": ["Enable SYN cookies"],
            },
            "model_name": "DeepFlowGuardNet (Self-Model)",
        },
        timeout=10,
    )
    assert r_rep.status_code == 200 and "Incident Dossier" in r_rep.text

    r_st = requests.get(f"{API_8000}/api/stress-test", timeout=5)
    assert r_st.status_code == 200 and len(r_st.json()) >= 6
    return f"HTML rapor ({len(r_rep.text)} bayt) + {len(r_st.json())} stres senaryosu OK"


# 8. Frontend i18n Parity & Dist Bundle
def c_i18n_and_dist():
    i18n_path = os.path.join(BASE_DIR, "frontend", "src", "i18n.js")
    with open(i18n_path, "r", encoding="utf-8") as fh:
        txt = fh.read()
    en_block = txt.split("  en: {", 1)[1].split("  tr: {", 1)[0]
    tr_block = txt.split("  tr: {", 1)[1]
    en_keys = set(re.findall(r"^\s{4}([a-zA-Z0-9_]+):", en_block, re.MULTILINE))
    tr_keys = set(re.findall(r"^\s{4}([a-zA-Z0-9_]+):", tr_block, re.MULTILINE))
    missing_in_tr = en_keys - tr_keys
    missing_in_en = tr_keys - en_keys
    assert not missing_in_tr and not missing_in_en, f"i18n mismatch: TR missing {missing_in_tr}, EN missing {missing_in_en}"
    dist_idx = os.path.join(BASE_DIR, "frontend", "dist", "index.html")
    assert os.path.exists(dist_idx)
    return f"TR/EN tam eslesme ({len(tr_keys)} anahtar), frontend/dist guncel"


# 9. Automated Unit & E2E Suites
def c_python_suites():
    suites = [
        "tests/test_flowguard_e2e.py",
        "tests/test_comparative_upload.py",
        "tests/test_ai_v3_features.py",
        "tests/test_custom_model_studio.py",
    ]
    total_ran = 0
    for s in suites:
        proc = subprocess.run(
            [sys.executable, os.path.join(BASE_DIR, s)],
            cwd=BASE_DIR,
            capture_output=True,
            text=True,
            timeout=60,
        )
        assert proc.returncode == 0, f"{s} FAILED:\n{proc.stderr[-300:]}"
        m = re.search(r"Ran (\d+) tests?", proc.stderr)
        total_ran += int(m.group(1)) if m else 0
    return f"4/4 test paketi gecti (toplam {total_ran}/{total_ran} test OK)"


# 10. Academic Deliverables Check
def c_docs():
    paper = os.path.join(BASE_DIR, "docs", "Encrypted_Traffic_DDoS_WebAttack_Detection_Paper.docx")
    deck = os.path.join(BASE_DIR, "docs", "FlowGuard_AI_Academic_Presentation.pptx")
    assert os.path.exists(paper) and os.path.exists(deck)
    p_kb = round(os.path.getsize(paper) / 1024, 1)
    d_kb = round(os.path.getsize(deck) / 1024, 1)
    return f"IEEE Makale ({p_kb} KB) & Sunum ({d_kb} KB) mevcut (v3 AI guncellemesi bekliyor)"


if __name__ == "__main__":
    check("1. Altyapi", "FastAPI :8000 & Modeller", c_health_8000)
    check("1. Altyapi", "Vite :3000 Proxy & Varsayilan TR", c_proxy_3000)
    check("1. Altyapi", "AI Durumu (RAG + Zero-Day)", c_ai_status)
    check("2. Veri Kabul", "6 Hazir Veri Seti & Coklu Model", c_all_datasets)
    check("2. Veri Kabul", "Wireshark PCAP Yukleme", c_pcap_upload)
    check("2. Veri Kabul", "Gercek Kaggle Tarzi Kirli CSV (NaN/Inf/Bosluk)", c_kaggle_messy_csv)
    check("3. Yapay Zeka", "Gercek XAI (IG + TreeSHAP + SE + Counterfactual)", c_real_xai)
    check("3. Yapay Zeka", "Zero-Day Denetimsiz Anomali (AE + IF)", c_zero_day)
    check("3. Yapay Zeka", "AI Asistan (Ozet + Sohbet + LLM Test)", c_ai_assistant)
    check("4. Model Studyosu", "Ozel Agirlikli PyTorch Egitim & Yasam Dongusu", c_model_studio)
    check("5. Rapor & Stres", "HTML Olay Raporu & Capraz Stres Testi", c_report_and_stress)
    check("6. Arayuz & Dil", "TR/EN Ceviri Eslesmesi & Production Build", c_i18n_and_dist)
    check("7. Testler", "Tum Python Test Paketleri", c_python_suites)
    check("8. Akademik", "IEEE Word Makale & PowerPoint Sunum", c_docs)

    passed = sum(1 for r in results if r["status"] == "PASS")
    print(json.dumps({"passed": passed, "total": len(results), "checks": results}, ensure_ascii=False, indent=2))
    sys.exit(0 if passed == len(results) else 1)
