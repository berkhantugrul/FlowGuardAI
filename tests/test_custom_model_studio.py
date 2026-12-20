"""
Automated Verification Suite for Custom Model Studio & LLM Connection Test:
1. Unit checks on FEATURE_GROUPS partition and CustomWeightedFlowNet locked/learnable weights
2. Live REST API tests for GET /api/custom-models, POST /api/custom-models/train,
   DELETE /api/custom-models/{model_id}
3. Verification that trained custom models register live in /api/health and run inside
   /api/load-dataset comparative evaluation
4. Live REST API tests for POST /api/test-llm (local + gemini missing key)
"""

import os
import sys
import unittest

import requests
import torch

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS_DIR = os.path.join(ROOT_DIR, "models")
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)
if MODELS_DIR not in sys.path:
    sys.path.insert(0, MODELS_DIR)

from backend.universal_mapper import CANONICAL_FEATURES
from models.custom_model_builder import (
    FEATURE_GROUPS,
    FEATURE_GROUP_META,
    CustomWeightedFlowNet,
)

BASE_URL = "http://127.0.0.1:8000"


class TestCustomModelBuilderUnit(unittest.TestCase):
    def test_feature_groups_partition_all_35_canonical_features(self):
        self.assertEqual(len(FEATURE_GROUPS), 5)
        self.assertEqual(len(FEATURE_GROUP_META), 5)
        all_feats = [f for feats in FEATURE_GROUPS.values() for f in feats]
        self.assertEqual(len(all_feats), 35)
        self.assertEqual(len(set(all_feats)), 35)
        self.assertEqual(set(all_feats), set(CANONICAL_FEATURES))

    def test_custom_weighted_flownet_locked_and_unlocked_forward(self):
        init_w = [1.5] * 35
        net_locked = CustomWeightedFlowNet(
            input_dim=35,
            num_classes=6,
            hidden_dim_1=64,
            hidden_dim_2=32,
            activation="gelu",
            dropout=0.1,
            use_conv1d=True,
            use_attention=True,
            weight_init="kaiming",
            init_feature_weights=init_w,
            lock_feature_weights=True,
        )
        self.assertFalse(net_locked.feature_weights.requires_grad)
        out_locked = net_locked(torch.randn(4, 35))
        self.assertEqual(tuple(out_locked.shape), (4, 6))

        net_open = CustomWeightedFlowNet(
            input_dim=35,
            num_classes=6,
            hidden_dim_1=48,
            hidden_dim_2=24,
            activation="silu",
            dropout=0.0,
            use_conv1d=False,
            use_attention=False,
            weight_init="normal",
            init_feature_weights=init_w,
            lock_feature_weights=False,
        )
        self.assertTrue(net_open.feature_weights.requires_grad)
        out_open = net_open(torch.randn(4, 35))
        self.assertEqual(tuple(out_open.shape), (4, 6))


class TestCustomModelStudioAPI(unittest.TestCase):
    def test_01_get_custom_models_metadata(self):
        res = requests.get(f"{BASE_URL}/api/custom-models", timeout=15)
        self.assertEqual(res.status_code, 200)
        data = res.json()

        self.assertEqual(len(data["feature_groups"]), 5)
        total_group_feats = sum(len(g["features"]) for g in data["feature_groups"])
        self.assertEqual(total_group_feats, 35)

        self.assertEqual(len(data["classes"]), 6)
        ds_ids = {d["id"] for d in data["training_datasets"]}
        self.assertTrue({"cic_50k", "unsw_nb15", "cic_ddos2019", "botiot"}.issubset(ds_ids))

        benchmarks = data["baseline_benchmarks"]
        self.assertGreaterEqual(len(benchmarks), 6)
        self.assertIn("DeepFlowGuardNet (Self-Model)", benchmarks)
        self.assertGreater(benchmarks["DeepFlowGuardNet (Self-Model)"]["accuracy"], 90.0)
        self.assertIsInstance(data["saved_models"], list)

    def test_02_train_register_compare_and_delete_custom_model(self):
        model_id = None
        try:
            payload = {
                "model_name": "StudioTestNet",
                "dataset_id": "cic_50k",
                "hidden_dim_1": 64,
                "hidden_dim_2": 32,
                "activation": "relu",
                "dropout": 0.15,
                "use_conv1d": True,
                "use_attention": True,
                "weight_init": "xavier",
                "epochs": 4,
                "lr": 0.002,
                "batch_size": 128,
                "optimizer": "adamw",
                "feature_weights": {
                    "rate_throughput": 2.2,
                    "tcp_flags": 1.8,
                    "packet_sizes": 1.0,
                    "timing_iat": 0.7,
                    "port_structure": 0.5,
                },
                "lock_feature_weights": False,
                "class_weights": {
                    "BENIGN": 1.0,
                    "DDoS-HTTP_Flood": 1.3,
                    "DDoS-SYN_Flood": 1.8,
                    "PortScan": 1.2,
                    "Web_Attack-BruteForce": 1.1,
                    "Web_Attack-SQLi": 1.4,
                },
            }
            res = requests.post(f"{BASE_URL}/api/custom-models/train", json=payload, timeout=60)
            self.assertEqual(res.status_code, 200, res.text)
            data = res.json()
            self.assertEqual(data["status"], "trained")

            model_meta = data["model"]
            model_id = model_meta["model_id"]
            display_name = model_meta["display_name"]

            self.assertEqual(len(model_meta["training_history"]), 4)
            self.assertGreater(model_meta["metrics"]["accuracy"], 75.0)
            self.assertGreater(model_meta["metrics"]["f1_weighted"], 75.0)
            self.assertGreater(model_meta["total_params"], 1000)
            self.assertGreaterEqual(len(model_meta["architecture_layers"]), 5)

            # Confusion matrix is always 6x6 aligned to canonical classes
            cm = model_meta["confusion_matrix"]
            self.assertEqual(len(cm), 6)
            for row in cm:
                self.assertEqual(len(row), 6)

            # Weight comparison covers all 5 groups
            wc = model_meta["weight_comparison"]
            self.assertEqual(len(wc), 5)
            wc_by_id = {w["group_id"]: w for w in wc}
            self.assertAlmostEqual(wc_by_id["rate_throughput"]["initial_weight"], 2.2, places=2)

            # Confirm live registration in /api/health
            health = requests.get(f"{BASE_URL}/api/health", timeout=15).json()
            self.assertIn(display_name, health["models_loaded"])

            # Confirm custom model runs inside /api/load-dataset comparative evaluation
            ds_res = requests.get(
                f"{BASE_URL}/api/load-dataset",
                params={"dataset_id": "cic_baseline", "model_name": display_name},
                timeout=30,
            )
            self.assertEqual(ds_res.status_code, 200)
            ds_data = ds_res.json()
            self.assertEqual(ds_data["model_used"], display_name)
            comp_names = [m["model_name"] for m in ds_data["model_comparisons"]]
            self.assertIn(display_name, comp_names)
            custom_comp = next(m for m in ds_data["model_comparisons"] if m["model_name"] == display_name)
            self.assertTrue(custom_comp.get("is_custom_model"))
            self.assertIsNotNone(custom_comp["accuracy"])

            # Confirm model appears in GET /api/custom-models saved_models
            listing = requests.get(f"{BASE_URL}/api/custom-models", timeout=15).json()
            saved_ids = [m["model_id"] for m in listing["saved_models"]]
            self.assertIn(model_id, saved_ids)

            # Delete cleanly and confirm removal from /api/health and saved_models
            del_res = requests.delete(f"{BASE_URL}/api/custom-models/{model_id}", timeout=15)
            self.assertEqual(del_res.status_code, 200)
            self.assertEqual(del_res.json()["status"], "deleted")
            model_id = None

            health_after = requests.get(f"{BASE_URL}/api/health", timeout=15).json()
            self.assertNotIn(display_name, health_after["models_loaded"])
        finally:
            if model_id:
                requests.delete(f"{BASE_URL}/api/custom-models/{model_id}", timeout=15)

    def test_03_locked_feature_weights_remain_exact(self):
        model_id = None
        try:
            payload = {
                "model_name": "LockedWeightsNet",
                "dataset_id": "unsw_nb15",
                "hidden_dim_1": 48,
                "hidden_dim_2": 24,
                "activation": "leaky_relu",
                "dropout": 0.1,
                "use_conv1d": False,
                "use_attention": False,
                "weight_init": "kaiming",
                "epochs": 3,
                "lr": 0.002,
                "batch_size": 128,
                "optimizer": "adam",
                "feature_weights": {
                    "rate_throughput": 2.5,
                    "tcp_flags": 0.4,
                    "packet_sizes": 1.5,
                    "timing_iat": 0.8,
                    "port_structure": 1.2,
                },
                "lock_feature_weights": True,
            }
            res = requests.post(f"{BASE_URL}/api/custom-models/train", json=payload, timeout=60)
            self.assertEqual(res.status_code, 200, res.text)
            model_meta = res.json()["model"]
            model_id = model_meta["model_id"]

            # Confusion matrix must still be 6x6 even on 4-class unsw_nb15
            self.assertEqual(len(model_meta["confusion_matrix"]), 6)
            for row in model_meta["confusion_matrix"]:
                self.assertEqual(len(row), 6)

            for item in model_meta["weight_comparison"]:
                self.assertAlmostEqual(item["initial_weight"], item["learned_weight"], places=3)
                self.assertAlmostEqual(item["delta"], 0.0, places=3)
        finally:
            if model_id:
                requests.delete(f"{BASE_URL}/api/custom-models/{model_id}", timeout=15)

    def test_04_test_llm_endpoint_local_and_gemini_missing_key(self):
        res_local = requests.post(
            f"{BASE_URL}/api/test-llm",
            json={"provider": "local", "lang": "tr"},
            timeout=15,
        )
        self.assertEqual(res_local.status_code, 200)
        d_local = res_local.json()
        self.assertTrue(d_local["ok"])
        self.assertEqual(d_local["provider"], "local")
        self.assertIn("message", d_local)

        res_gem = requests.post(
            f"{BASE_URL}/api/test-llm",
            json={"provider": "gemini", "api_key": "", "lang": "tr"},
            timeout=15,
        )
        self.assertEqual(res_gem.status_code, 200)
        d_gem = res_gem.json()
        self.assertEqual(d_gem["provider"], "gemini")
        self.assertIn("message", d_gem)
        if not os.environ.get("GEMINI_API_KEY"):
            self.assertFalse(d_gem["ok"])


if __name__ == "__main__":
    unittest.main()
