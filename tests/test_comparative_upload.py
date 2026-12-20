"""
Automated Test for Multi-Model Comparative Evaluation on CSV Ingestion
"""

import unittest
import requests
import io
import pandas as pd
import numpy as np

BASE_URL = "http://127.0.0.1:8000"

class TestComparativeUpload(unittest.TestCase):

    def test_labeled_csv_upload_comparative(self):
        # Create a small in-memory labeled CSV
        df = pd.DataFrame({
            'Destination_Port': [443, 80, 443, 8080, 22],
            'Flow_Duration': [12000, 450000, 8000, 950000, 30000],
            'Flow_Packets_s': [25000.0, 120.0, 18500.0, 80.0, 15.0],
            'Flow_Bytes_s': [1600000.0, 85000.0, 1200000.0, 42000.0, 8200.0],
            'SYN_Flag_Count': [45, 1, 38, 1, 1],
            'PSH_Flag_Count': [0, 12, 0, 8, 2],
            'Packet_Length_Variance': [12.0, 45000.0, 18.0, 32000.0, 1200.0],
            'Label': ['DDoS-SYN_Flood', 'DDoS-HTTP_Flood', 'DDoS-SYN_Flood', 'Web_Attack-BruteForce', 'BENIGN']
        })
        csv_buffer = io.BytesIO()
        df.to_csv(csv_buffer, index=False)
        csv_buffer.seek(0)

        res = requests.post(
            f"{BASE_URL}/api/upload-traffic",
            files={"file": ("synthetic_labeled_test.csv", csv_buffer, "text/csv")}
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertTrue(data.get("has_ground_truth"))
        self.assertEqual(data.get("ground_truth_label_col"), "Label")
        self.assertEqual(len(data.get("model_comparisons", [])), 6)

        # Verify comparison fields
        for comp in data["model_comparisons"]:
            self.assertIn("model_name", comp)
            self.assertIn("accuracy", comp)
            self.assertIn("f1_weighted", comp)
            self.assertIn("consensus_agreement", comp)
            self.assertIn("latency_ms", comp)
            self.assertIn("throughput_fps", comp)
            self.assertIn("threats_detected", comp)

        # Verify consensus summary
        summary = data.get("consensus_summary", {})
        self.assertEqual(summary.get("total_models"), 6)
        self.assertIn("unanimous_rate", summary)
        self.assertIn("top_model", summary)

        # Verify flow items have model_votes
        flows = data.get("flows", [])
        self.assertEqual(len(flows), 5)
        self.assertIn("model_votes", flows[0])
        self.assertEqual(len(flows[0]["model_votes"]), 6)
        self.assertIn("consensus_ratio", flows[0])

    def test_unlabeled_csv_upload_comparative(self):
        # Create an unlabeled CSV (no ground truth column)
        df = pd.DataFrame({
            'Destination_Port': [443, 80],
            'Flow_Duration': [10000, 50000],
            'Flow_Packets_s': [20000.0, 50.0],
            'Flow_Bytes_s': [1400000.0, 30000.0],
            'SYN_Flag_Count': [35, 1],
            'PSH_Flag_Count': [0, 4],
            'Packet_Length_Variance': [10.0, 5000.0]
        })
        csv_buffer = io.BytesIO()
        df.to_csv(csv_buffer, index=False)
        csv_buffer.seek(0)

        res = requests.post(
            f"{BASE_URL}/api/upload-traffic",
            files={"file": ("unlabeled_traffic_dump.csv", csv_buffer, "text/csv")}
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertFalse(data.get("has_ground_truth"))
        self.assertEqual(len(data.get("model_comparisons", [])), 6)
        for comp in data["model_comparisons"]:
            self.assertIsNone(comp["accuracy"])
            self.assertIsNotNone(comp["consensus_agreement"])
            self.assertIsNotNone(comp["threats_detected"])

if __name__ == '__main__':
    unittest.main()
