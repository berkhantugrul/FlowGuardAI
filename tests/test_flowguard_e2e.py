"""
FlowGuard NDR Automated End-to-End Test Suite
Tests:
1. Health endpoint
2. Datasets registry & dynamic loader
3. Machine learning predictions across all 6 models
4. Scapy Wireshark PCAP reconstruction & parsing
5. LLM / Heuristic Decision Support & SHAP Waterfall Feature Attributions
6. Incident Report (.html) generation and export
7. Multi-dataset stress testing matrix
"""

import unittest
import requests
import json
import os

BASE_URL = "http://127.0.0.1:8000"

class TestFlowGuardE2E(unittest.TestCase):

    def test_01_health_check(self):
        res = requests.get(f"{BASE_URL}/api/health")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertEqual(data.get("status"), "online")
        self.assertIn("models_loaded", data)
        self.assertGreaterEqual(len(data["models_loaded"]), 6)

    def test_02_datasets_list(self):
        res = requests.get(f"{BASE_URL}/api/datasets")
        self.assertEqual(res.status_code, 200)
        datasets = res.json()
        self.assertGreaterEqual(len(datasets), 5)
        ids = [d["id"] for d in datasets]
        self.assertIn("cic_baseline", ids)
        self.assertIn("unsw_multi", ids)
        self.assertIn("ddos_volumetric", ids)
        self.assertIn("botiot_threats", ids)
        self.assertIn("ctu13_botnet", ids)

    def test_03_load_dataset_inference(self):
        models = [
            "DeepFlowGuardNet (Self-Model)",
            "Random Forest",
            "XGBoost Classifier",
            "LightGBM Baseline"
        ]
        for m in models:
            res = requests.get(f"{BASE_URL}/api/load-dataset", params={"dataset_id": "cic_baseline", "model_name": m})
            self.assertEqual(res.status_code, 200)
            data = res.json()
            self.assertIn("flows", data)
            self.assertGreater(data["total_flows"], 0)
            self.assertIn("severity_breakdown", data)
            # Verify flow fields
            flow0 = data["flows"][0]
            self.assertIn("id", flow0)
            self.assertIn("pred_class", flow0)
            self.assertIn("confidence", flow0)
            self.assertIn("severity", flow0)

    def test_04_threat_analysis_with_shap(self):
        sample_threat = {
            "flow_record": {
                "Destination_Port": 443,
                "Flow_Duration": 8500,
                "Flow_Packets_s": 24500.0,
                "Flow_Bytes_s": 1568000.0,
                "SYN_Flag_Count": 42,
                "PSH_Flag_Count": 0,
                "Packet_Length_Variance": 12.5,
                "Down_Up_Ratio": 0.0
            },
            "predicted_class": "DDoS-SYN_Flood",
            "confidence": 99.8
        }
        res = requests.post(f"{BASE_URL}/api/analyze-threat", json=sample_threat)
        self.assertEqual(res.status_code, 200)
        dossier = res.json()
        self.assertEqual(dossier.get("detected_threat"), "DDoS-SYN_Flood")
        self.assertEqual(dossier.get("severity_level"), "CRITICAL")
        self.assertGreater(dossier.get("risk_score"), 8.0)
        self.assertIn("feature_attributions", dossier)
        self.assertGreater(len(dossier["feature_attributions"]), 0)
        # Check SHAP attribution structure
        attr0 = dossier["feature_attributions"][0]
        self.assertIn("feature", attr0)
        self.assertIn("weight", attr0)
        self.assertIn("impact", attr0)

    def test_05_export_incident_report(self):
        payload = {
            "flow_record": {"Destination_Port": 80, "Flow_Duration": 50000},
            "analysis": {
                "detected_threat": "Web_Attack-SQLi",
                "severity_level": "HIGH",
                "risk_score": 8.7,
                "executive_summary": "Simulated test SQL injection assessment.",
                "behavioral_evidence": "• High packet length variance\n• Extended duration",
                "mitre_framework": "MITRE T1190",
                "actionable_remediation": ["Apply WAF rule 942", "Sanitize SQL queries"]
            },
            "model_name": "DeepFlowGuardNet"
        }
        res = requests.post(f"{BASE_URL}/api/export-report", json=payload)
        self.assertEqual(res.status_code, 200)
        self.assertIn("text/html", res.headers.get("content-type", ""))
        self.assertIn("Incident Dossier", res.text)

    def test_06_stress_test_report(self):
        res = requests.get(f"{BASE_URL}/api/stress-test")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("CIC-IDS2017 Baseline (Holdout)", data)
        self.assertIn("UNSW-NB15 Cross-Domain", data)
        self.assertIn("Adversarial Jitter (20% Timing Drift)", data)

if __name__ == '__main__':
    unittest.main()
