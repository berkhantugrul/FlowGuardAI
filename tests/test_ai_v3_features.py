"""
Automated Verification Suite for FlowGuard v3.0 AI Modules:
1. Real Explainable AI (Integrated Gradients, Exact TreeSHAP, SE-Attention, Counterfactuals)
2. Hybrid Unsupervised Zero-Day Detection (PyTorch Deep Autoencoder + Isolation Forest)
3. Agentic SOC Analyst + Local RAG Knowledge Base + Multi-Provider LLM Router
"""

import unittest
import io
import os
import sys
from unittest import mock
import pandas as pd
import requests

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from llm import engine as llm_engine

BASE_URL = "http://127.0.0.1:8000"


class TestFlowGuardAIv3(unittest.TestCase):

    def test_01_ai_status_endpoint(self):
        res = requests.get(f"{BASE_URL}/api/ai-status")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertIn("providers", data)
        self.assertGreaterEqual(data["providers"]["rag_knowledge_base"]["documents_indexed"], 10)
        self.assertIn("zero_day_metrics", data)
        zd_eval = data["zero_day_metrics"]["unseen_attack_eval"]
        novel_eval = data["zero_day_metrics"]["novel_zero_day_eval"]
        self.assertGreaterEqual(zd_eval["hybrid_roc_auc"], 0.75)
        self.assertGreaterEqual(novel_eval["hybrid_roc_auc"], 0.95)
        self.assertGreaterEqual(len(data["xai_capabilities"]), 4)

    def test_02_zero_day_scores_in_dataset_loader(self):
        res = requests.get(f"{BASE_URL}/api/load-dataset", params={"dataset_id": "cic_baseline"})
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertTrue(data["zero_day_summary"]["detector_active"])
        self.assertIn("anomalies_detected", data["zero_day_summary"])
        self.assertIn("zero_day_suspects", data["zero_day_summary"])
        self.assertIn("class_distribution", data)
        self.assertIn("top_targeted_ports", data)
        f0 = data["flows"][0]
        for key in ("zero_day_score", "autoencoder_score", "autoencoder_mse", "iforest_score", "is_zero_day_suspect"):
            self.assertIn(key, f0)

    def test_03_real_xai_explain_flow(self):
        # Fetch a real attack flow first
        ds = requests.get(f"{BASE_URL}/api/load-dataset", params={"dataset_id": "cic_baseline"}).json()
        attack_flow = next(f for f in ds["flows"] if f["pred_class"] != "BENIGN")

        res = requests.post(f"{BASE_URL}/api/explain-flow", json={
            "flow_record": attack_flow["raw_features"],
            "predicted_class": attack_flow["pred_class"],
            "model_name": "DeepFlowGuardNet (Self-Model)",
        })
        self.assertEqual(res.status_code, 200)
        xai = res.json()
        self.assertIn("Integrated Gradients", xai["primary_method"])
        self.assertGreater(len(xai["feature_attributions"]), 0)
        self.assertGreater(len(xai["treeshap_attributions"]), 0)
        self.assertIsNotNone(xai["se_attention"])
        self.assertEqual(xai["se_attention"]["total_channels"], 64)
        self.assertIsNotNone(xai["counterfactual"])
        self.assertIn("minimal_changes", xai["counterfactual"])
        self.assertIsNotNone(xai["zero_day_anomaly"])
        self.assertIn("top_reconstruction_residuals", xai["zero_day_anomaly"])

    def test_04_analyze_threat_returns_real_xai_and_rag(self):
        ds = requests.get(f"{BASE_URL}/api/load-dataset", params={"dataset_id": "cic_baseline"}).json()
        attack_flow = next(f for f in ds["flows"] if f["pred_class"] != "BENIGN")

        res = requests.post(f"{BASE_URL}/api/analyze-threat", json={
            "flow_record": attack_flow["raw_features"],
            "predicted_class": attack_flow["pred_class"],
            "confidence": attack_flow["confidence"],
            "model_name": "DeepFlowGuardNet (Self-Model)",
            "llm_provider": "local",
            "lang": "tr",
        })
        self.assertEqual(res.status_code, 200)
        dossier = res.json()
        self.assertIn("xai_meta", dossier)
        self.assertIn("treeshap_attributions", dossier)
        self.assertIn("rag_sources", dossier)
        self.assertGreaterEqual(len(dossier["rag_sources"]), 1)
        self.assertIsNotNone(dossier["xai_meta"]["counterfactual"])
        self.assertIsNotNone(dossier["xai_meta"]["se_attention"])

    def test_05_campaign_synthesis_and_rag_chat_bilingual(self):
        ds = requests.get(f"{BASE_URL}/api/load-dataset", params={"dataset_id": "cic_baseline"}).json()
        summary = {
            "filename": ds["filename"],
            "total_flows": ds["total_flows"],
            "class_distribution": ds["class_distribution"],
            "top_targeted_ports": ds["top_targeted_ports"],
            "consensus_summary": ds["consensus_summary"],
            "zero_day_summary": ds["zero_day_summary"],
            "model_comparisons": ds["model_comparisons"],
        }

        # Campaign synthesis in Turkish
        res_syn = requests.post(f"{BASE_URL}/api/campaign-synthesis", json={
            "dataset_summary": summary,
            "lang": "tr",
            "llm_provider": "local",
        })
        self.assertEqual(res_syn.status_code, 200)
        syn = res_syn.json()
        self.assertIn("Trafik Özeti", syn["report_markdown"])
        self.assertGreaterEqual(len(syn["rag_sources"]), 2)

        # Interactive RAG chat in Turkish
        res_chat = requests.post(f"{BASE_URL}/api/ai-chat", json={
            "question": "En çok hangi portlar hedefleniyor ve Zero-Day anomalisi var mı?",
            "dataset_summary": summary,
            "lang": "tr",
            "llm_provider": "local",
        })
        self.assertEqual(res_chat.status_code, 200)
        chat = res_chat.json()
        self.assertIn("Port", chat["answer"])
        self.assertIn("Autoencoder", chat["answer"])
        self.assertGreaterEqual(len(chat["rag_sources"]), 1)

    def test_06_novel_zero_day_csv_detection(self):
        # Inject an extreme Slowloris-over-TLS + C2 Exfil zero-day record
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
            },
            {
                "Destination_Port": 4444,
                "Flow_Duration": 1200000.0,
                "Total_Fwd_Packets": 1200,
                "Total_Backward_Packets": 10,
                "Total_Length_of_Fwd_Packets": 1700000.0,
                "Fwd_Packet_Length_Mean": 1420.0,
                "Packet_Length_Variance": 5.0,
                "Flow_Bytes_s": 1400000.0,
                "Down_Up_Ratio": 0.01,
            },
        ])
        buf = io.BytesIO()
        df.to_csv(buf, index=False)
        buf.seek(0)
        res = requests.post(
            f"{BASE_URL}/api/upload-traffic",
            files={"file": ("novel_zeroday_test.csv", buf, "text/csv")},
        )
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertGreaterEqual(data["zero_day_summary"]["anomalies_detected"], 2)
        for f in data["flows"]:
            self.assertGreaterEqual(f["zero_day_score"], 65.0)

    def test_07_gemini_provider_strict_isolation_no_ollama_leak(self):
        """
        Verify strict provider isolation:
        - llm_provider='gemini' without an API key must return selected_provider='gemini',
          effective_provider='local', NEVER probe/call Ollama, and NEVER mention 'Ollama'
          in source or warning (in both Turkish and English).
        - llm_provider='ollama' must NEVER call Gemini.
        - llm_provider='local' must skip both Gemini and Ollama.
        """
        sample_summary = {
            "filename": "isolation_test.csv",
            "total_flows": 10,
            "class_distribution": {"BENIGN": 8, "DDoS-SYN_Flood": 2},
            "top_targeted_ports": [{"port": 443, "count": 2}],
            "consensus_summary": {"unanimous_rate": 100.0, "disputed_count": 0, "total_threats": 2},
            "zero_day_summary": {"anomalies_detected": 1, "zero_day_suspects": 0, "mean_anomaly_score": 15.0},
            "model_comparisons": [],
        }
        sample_flow = {
            "Destination_Port": 443,
            "Flow_Packets_s": 12000.0,
            "Flow_Bytes_s": 800000.0,
            "Total_Fwd_Packets": 50,
            "Total_Backward_Packets": 1,
            "Flow_Duration": 5000.0,
            "SYN_Flag_Count": 40,
            "ACK_Flag_Count": 1,
        }

        clean_env = {k: v for k, v in os.environ.items() if k != "GEMINI_API_KEY"}
        with mock.patch.dict(os.environ, clean_env, clear=True), \
             mock.patch.object(llm_engine, "detect_llm_providers") as mock_detect, \
             mock.patch.object(llm_engine, "query_ollama_api") as mock_ollama, \
             mock.patch.object(llm_engine, "query_gemini_api") as mock_gemini:

            # Simulate Ollama being online if anyone mistakenly probed it
            mock_detect.return_value = {
                "ollama": {"online": True, "url": "http://127.0.0.1:11434", "models": ["llama3.2"], "recommended": "llama3.2"},
                "gemini": {"env_configured": False},
                "rag_knowledge_base": {"status": "active", "documents_indexed": 10},
            }

            for lang, expected_source in (("tr", "Çevrimdışı mod"), ("en", "Offline mode")):
                res_flow = llm_engine.analyze_traffic_flow(
                    flow_dict=sample_flow,
                    model_prediction="DDoS-SYN_Flood",
                    confidence=0.99,
                    api_key="",
                    llm_provider="gemini",
                    lang=lang,
                )
                res_syn = llm_engine.synthesize_campaign_report(
                    dataset_summary=sample_summary,
                    lang=lang,
                    api_key="",
                    llm_provider="gemini",
                )
                res_chat = llm_engine.chat_soc_analyst(
                    question="Hangi portlar hedefte?",
                    dataset_summary=sample_summary,
                    lang=lang,
                    api_key="",
                    llm_provider="gemini",
                )

                for res in (res_flow, res_syn, res_chat):
                    self.assertEqual(res["selected_provider"], "gemini")
                    self.assertEqual(res["effective_provider"], "local")
                    self.assertFalse(res["is_live_llm"])
                    self.assertEqual(res["source"], expected_source)
                    self.assertTrue(res["warning"])
                    self.assertNotIn("ollama", res["source"].lower())
                    self.assertNotIn("ollama", res["warning"].lower())

            # Critical isolation check: Ollama was NEVER probed or called
            mock_detect.assert_not_called()
            mock_ollama.assert_not_called()
            mock_gemini.assert_not_called()

            # Strict local mode skips both providers
            res_local = llm_engine.synthesize_campaign_report(
                dataset_summary=sample_summary,
                lang="tr",
                api_key="dummy-key",
                llm_provider="local",
            )
            self.assertEqual(res_local["selected_provider"], "local")
            self.assertEqual(res_local["effective_provider"], "local")
            self.assertEqual(res_local["source"], "Çevrimdışı mod")
            mock_detect.assert_not_called()
            mock_ollama.assert_not_called()
            mock_gemini.assert_not_called()

            # Strict ollama mode never calls Gemini even when an API key is supplied
            mock_detect.return_value["ollama"]["online"] = False
            mock_detect.return_value["ollama"]["models"] = []
            res_ol = llm_engine.chat_soc_analyst(
                question="Özet ver",
                dataset_summary=sample_summary,
                lang="tr",
                api_key="dummy-key",
                llm_provider="ollama",
            )
            self.assertEqual(res_ol["selected_provider"], "ollama")
            self.assertEqual(res_ol["effective_provider"], "local")
            mock_gemini.assert_not_called()

        # End-to-end API check against live backend endpoint
        res_api = requests.post(f"{BASE_URL}/api/campaign-synthesis", json={
            "dataset_summary": sample_summary,
            "lang": "tr",
            "llm_provider": "gemini",
            "api_key": "",
        })
        self.assertEqual(res_api.status_code, 200)
        api_data = res_api.json()
        self.assertEqual(api_data.get("selected_provider"), "gemini")
        self.assertNotIn("ollama", (api_data.get("source") or "").lower())
        self.assertNotIn("ollama", (api_data.get("warning") or "").lower())
        if not os.environ.get("GEMINI_API_KEY"):
            self.assertEqual(api_data.get("effective_provider"), "local")
            self.assertEqual(api_data.get("source"), "Çevrimdışı mod")

    def test_08_gemini_dynamic_model_discovery_and_error_formatting(self):
        """
        Verify Gemini 404 dynamic /v1beta/models discovery fallback, model caching,
        source labeling (`Gemini (<model>)`), and clean JSON error extraction without URL truncation.
        """
        prev_cached = llm_engine._WORKING_GEMINI_MODEL
        prev_disc_cache = dict(llm_engine._DISCOVERED_MODELS_CACHE)
        llm_engine._WORKING_GEMINI_MODEL = None
        llm_engine._DISCOVERED_MODELS_CACHE.clear()
        try:
            def make_http_response(status_code, payload=None, reason="Error", url="https://generativelanguage.googleapis.com/v1beta/models"):
                resp = mock.Mock(spec=requests.Response)
                resp.status_code = status_code
                resp.reason = reason
                resp.url = url
                resp.json.return_value = payload or {}
                if status_code >= 400:
                    err = requests.HTTPError(f"{status_code} Client Error: {reason} for url: {url}", response=resp)
                    resp.raise_for_status.side_effect = err
                else:
                    resp.raise_for_status.return_value = None
                return resp

            post_urls = []

            def fake_post(url, headers=None, json=None, timeout=14):
                post_urls.append(url)
                if "gemini-2.6-flash:generateContent" in url:
                    return make_http_response(
                        200,
                        {"candidates": [{"content": {"parts": [{"text": "Dynamic discovery OK"}]}}]},
                        reason="OK",
                        url=url,
                    )
                return make_http_response(
                    404,
                    {"error": {"code": 404, "status": "NOT_FOUND", "message": "Model is not found for API version v1beta."}},
                    reason="Not Found",
                    url=url,
                )

            models_list_payload = {
                "models": [
                    {"name": "models/text-embedding-004", "supportedGenerationMethods": ["embedContent"]},
                    {"name": "models/gemini-embedding-001", "supportedGenerationMethods": ["generateContent"]},
                    {"name": "models/gemini-2.5-flash-preview-tts", "supportedGenerationMethods": ["generateContent"]},
                    {"name": "models/gemini-2.5-flash-image", "supportedGenerationMethods": ["generateContent"]},
                    {"name": "models/gemini-pro-vision", "supportedGenerationMethods": ["generateContent"]},
                    {"name": "models/aqa", "supportedGenerationMethods": ["generateContent"]},
                    {"name": "models/gemini-2.6-pro", "supportedGenerationMethods": ["generateContent"]},
                    {"name": "models/gemini-2.6-flash", "supportedGenerationMethods": ["generateContent"]},
                ]
            }

            with mock.patch.object(llm_engine.requests, "post", side_effect=fake_post), \
                 mock.patch.object(llm_engine.requests, "get", return_value=make_http_response(200, models_list_payload, reason="OK")) as mock_get:

                text, model_used = llm_engine.query_gemini_api("Hello", "fake-api-key")
                self.assertEqual(text, "Dynamic discovery OK")
                self.assertEqual(model_used, "gemini-2.6-flash")
                self.assertEqual(llm_engine._WORKING_GEMINI_MODEL, "gemini-2.6-flash")
                # Tried all default models then retried with the top discovered flash model
                self.assertEqual(len(post_urls), len(llm_engine.DEFAULT_GEMINI_MODELS) + 1)
                mock_get.assert_called_once()
                self.assertIn("/v1beta/models?key=fake-api-key", mock_get.call_args[0][0])
                self.assertEqual(mock_get.call_args[1].get("timeout"), 10)

                # Subsequent router call reuses cached model directly and reports Gemini (<model>)
                post_urls.clear()
                r_text, source, is_live, warn, eff, sel = llm_engine._invoke_llm_router(
                    "Ping", api_key="fake-api-key", llm_provider="gemini", lang="tr"
                )
                self.assertEqual(r_text, "Dynamic discovery OK")
                self.assertEqual(source, "Gemini (gemini-2.6-flash)")
                self.assertTrue(is_live)
                self.assertIsNone(warn)
                self.assertEqual(eff, "gemini")
                self.assertEqual(sel, "gemini")
                self.assertEqual(len(post_urls), 1)

            # Error formatting check: extracts Google JSON error.message and never leaks/truncates URL
            llm_engine._WORKING_GEMINI_MODEL = None
            llm_engine._DISCOVERED_MODELS_CACHE.clear()
            err_resp = make_http_response(
                403,
                {"error": {"code": 403, "status": "PERMISSION_DENIED", "message": "API key invalid."}},
                reason="Forbidden",
                url="https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key=SECRET_KEY_XYZ",
            )
            with mock.patch.object(llm_engine.requests, "post", return_value=err_resp):
                r_text, source, is_live, warn, eff, sel = llm_engine._invoke_llm_router(
                    "Ping", api_key="SECRET_KEY_XYZ", llm_provider="gemini", lang="tr"
                )
                self.assertIsNone(r_text)
                self.assertFalse(is_live)
                self.assertEqual(eff, "local")
                self.assertIn("403", warn)
                self.assertIn("API key invalid", warn)
                self.assertNotIn("generativelanguage.googleapis.com", warn)
                self.assertNotIn("SECRET_KEY_XYZ", warn)
        finally:
            llm_engine._WORKING_GEMINI_MODEL = prev_cached
            llm_engine._DISCOVERED_MODELS_CACHE.clear()
            llm_engine._DISCOVERED_MODELS_CACHE.update(prev_disc_cache)

    def test_09_test_llm_connection_and_ollama_default(self):
        """
        Verify test_llm_connection for local, gemini (missing key & mocked live), and ollama,
        and confirm detect_llm_providers defaults recommended Ollama model to qwen2.5:3b.
        """
        with mock.patch.object(llm_engine.requests, "get", side_effect=requests.ConnectionError("refused")):
            detected = llm_engine.detect_llm_providers("http://127.0.0.1:11434")
            self.assertEqual(detected["ollama"]["recommended"], "qwen2.5:3b")

        # 1. Local provider
        res_local_tr = llm_engine.test_llm_connection("local", lang="tr")
        self.assertTrue(res_local_tr["ok"])
        self.assertEqual(res_local_tr["provider"], "local")
        self.assertEqual(res_local_tr["model"], "Built-in RAG Engine")
        self.assertEqual(res_local_tr["latency_ms"], 0)
        self.assertTrue(res_local_tr["message"])

        # 2. Gemini missing key
        clean_env = {k: v for k, v in os.environ.items() if k != "GEMINI_API_KEY"}
        with mock.patch.dict(os.environ, clean_env, clear=True):
            res_gem_missing = llm_engine.test_llm_connection("gemini", api_key="", lang="tr")
            self.assertFalse(res_gem_missing["ok"])
            self.assertEqual(res_gem_missing["provider"], "gemini")
            self.assertIsNone(res_gem_missing["model"])
            self.assertIn("API", res_gem_missing["message"])

        # 3. Gemini live (mocked)
        with mock.patch.object(llm_engine, "_discover_gemini_models", return_value=["gemini-2.5-flash-lite", "gemini-2.5-flash"]), \
             mock.patch.object(llm_engine, "query_gemini_api", return_value=("OK", "gemini-2.5-flash")):
            res_gem_ok = llm_engine.test_llm_connection("gemini", api_key="valid-key", lang="tr")
            self.assertTrue(res_gem_ok["ok"])
            self.assertEqual(res_gem_ok["provider"], "gemini")
            self.assertEqual(res_gem_ok["model"], "gemini-2.5-flash")
            self.assertEqual(res_gem_ok["available_models"], ["gemini-2.5-flash-lite", "gemini-2.5-flash"])
            self.assertIn("gemini-2.5-flash", res_gem_ok["message"])

        # 4. Ollama online with qwen2.5:3b installed
        ok_resp = mock.Mock(spec=requests.Response)
        ok_resp.status_code = 200
        ok_resp.raise_for_status.return_value = None
        ok_resp.json.return_value = {"models": [{"name": "qwen2.5:3b"}, {"name": "llama3.2:3b"}]}
        with mock.patch.object(llm_engine.requests, "get", return_value=ok_resp):
            res_ol_ok = llm_engine.test_llm_connection(
                "ollama", ollama_url="http://127.0.0.1:11434", ollama_model="qwen2.5:3b", lang="tr"
            )
            self.assertTrue(res_ol_ok["ok"])
            self.assertEqual(res_ol_ok["provider"], "ollama")
            self.assertEqual(res_ol_ok["model"], "qwen2.5:3b")
            self.assertEqual(res_ol_ok["installed_models"], ["qwen2.5:3b", "llama3.2:3b"])

        # 5. Ollama online with no installed models
        empty_resp = mock.Mock(spec=requests.Response)
        empty_resp.status_code = 200
        empty_resp.raise_for_status.return_value = None
        empty_resp.json.return_value = {"models": []}
        with mock.patch.object(llm_engine.requests, "get", return_value=empty_resp):
            res_ol_empty = llm_engine.test_llm_connection(
                "ollama", ollama_url="http://127.0.0.1:11434", ollama_model="qwen2.5:3b", lang="en"
            )
            self.assertFalse(res_ol_empty["ok"])
            self.assertEqual(res_ol_empty["installed_models"], [])
            self.assertIn("qwen2.5:3b", res_ol_empty["message"])

        # 6. Ollama unreachable
        with mock.patch.object(llm_engine.requests, "get", side_effect=requests.ConnectionError("refused")):
            res_ol_down = llm_engine.test_llm_connection(
                "ollama", ollama_url="http://127.0.0.1:11434", ollama_model="qwen2.5:3b", lang="tr"
            )
            self.assertFalse(res_ol_down["ok"])
            self.assertEqual(res_ol_down["installed_models"], [])

    def test_10_chat_soc_analyst_non_contradictory_consensus_count(self):
        """
        Verify chat_soc_analyst and synthesize_campaign_report count majority_count + disputed_count
        as non-unanimous flows so they never report '0 kararsız akış' alongside '#121 (4/6)'.
        """
        summary = {
            "filename": "consensus_check.csv",
            "total_flows": 200,
            "class_distribution": {"BENIGN": 160, "DDoS-SYN_Flood": 40},
            "top_targeted_ports": [{"port": 443, "count": 40}],
            "consensus_summary": {
                "unanimous_rate": 99.5,
                "unanimous_count": 199,
                "majority_count": 1,
                "disputed_count": 0,
                "total_threats": 40,
                "top_model": "DeepFlowGuardNet (Self-Model)",
                "fastest_model": "Logistic Regression",
            },
            "zero_day_summary": {"anomalies_detected": 0, "zero_day_suspects": 0, "mean_anomaly_score": 12.0},
            "model_comparisons": [
                {"model_name": "DeepFlowGuardNet (Self-Model)", "consensus_agreement": 99.5, "latency_ms": 0.4}
            ],
            "disputed_flow_samples": [{"id": 121, "consensus_ratio": "4/6"}],
        }

        res_tr = llm_engine.chat_soc_analyst(
            question="Modeller nerede çelişiyor? Model uzlaşısını özetle.",
            dataset_summary=summary,
            lang="tr",
            llm_provider="local",
        )
        self.assertIn("**1** ayrışan akış", res_tr["answer"])
        self.assertIn("#121 (4/6)", res_tr["answer"])
        self.assertNotIn("0 kararsız", res_tr["answer"])
        self.assertNotIn("**0** kararsız", res_tr["answer"])

        res_en = llm_engine.chat_soc_analyst(
            question="Where do models disagree? Summarize model agreement.",
            dataset_summary=summary,
            lang="en",
            llm_provider="local",
        )
        self.assertIn("**1** non-unanimous flows", res_en["answer"])
        self.assertIn("#121 (4/6)", res_en["answer"])
        self.assertNotIn("**0** split", res_en["answer"])

        syn_tr = llm_engine.synthesize_campaign_report(dataset_summary=summary, lang="tr", llm_provider="local")
        self.assertIn("**1** ayrışan akış", syn_tr["report_markdown"])
        syn_en = llm_engine.synthesize_campaign_report(dataset_summary=summary, lang="en", llm_provider="local")
        self.assertIn("**1** non-unanimous flows", syn_en["report_markdown"])

    def test_11_gemini_thinking_budget_timeouts_and_compact_prompt(self):
        """
        Verify Gemini timeout fixes:
        1. gemini-2.5-* payloads include generationConfig.thinkingConfig={"thinkingBudget": 0}
           and retry cleanly without thinkingConfig if a model rejects it with HTTP 400.
        2. Read timeout is >= 30s for normal calls ((8, 45)) and (8, 15) for test_llm_connection.
        3. ReadTimeout retries up to 2 fallback candidates (3 total attempts, 20s fallback timeout)
           and exposes model names + elapsed seconds.
        4. chat_soc_analyst compacts bulky dataset_summary fields and avoids indent=2 bloat.
        """
        prev_cached = llm_engine._WORKING_GEMINI_MODEL
        prev_disc_cache = dict(llm_engine._DISCOVERED_MODELS_CACHE)
        llm_engine._WORKING_GEMINI_MODEL = None
        llm_engine._DISCOVERED_MODELS_CACHE.clear()
        try:
            def make_resp(status_code, payload=None, reason="OK", url="https://generativelanguage.googleapis.com"):
                resp = mock.Mock(spec=requests.Response)
                resp.status_code = status_code
                resp.reason = reason
                resp.url = url
                resp.json.return_value = payload or {}
                if status_code >= 400:
                    resp.raise_for_status.side_effect = requests.HTTPError(
                        f"{status_code} {reason} for url: {url}", response=resp
                    )
                else:
                    resp.raise_for_status.return_value = None
                return resp

            # 1 & 2. Verify gemini-2.5 thinkingBudget=0, read timeout >= 30s, and clean 400 fallback without thinkingConfig
            captured_calls = []

            def fake_post_thinking_fallback(url, headers=None, json=None, timeout=None):
                captured_calls.append({"url": url, "json": json, "timeout": timeout})
                if len(captured_calls) == 1:
                    return make_resp(
                        400,
                        {"error": {"code": 400, "message": "Invalid JSON payload: unknown field thinkingConfig"}},
                        reason="Bad Request",
                        url=url,
                    )
                return make_resp(
                    200,
                    {"candidates": [{"content": {"parts": [{"text": "Recovered without thinkingConfig"}]}}]},
                    reason="OK",
                    url=url,
                )

            with mock.patch.object(llm_engine.requests, "post", side_effect=fake_post_thinking_fallback):
                text, model_used = llm_engine.query_gemini_api(
                    "Summarize flow", "fake-key", gemini_model="gemini-2.5-flash-lite"
                )
                self.assertEqual(text, "Recovered without thinkingConfig")
                self.assertEqual(model_used, "gemini-2.5-flash-lite")
                self.assertEqual(len(captured_calls), 2)

                # First call had thinkingConfig={"thinkingBudget": 0} and read timeout >= 30s
                first_cfg = captured_calls[0]["json"]["generationConfig"]
                self.assertEqual(first_cfg.get("thinkingConfig"), {"thinkingBudget": 0})
                first_timeout = captured_calls[0]["timeout"]
                self.assertIsInstance(first_timeout, tuple)
                self.assertGreaterEqual(first_timeout[1], 30)
                self.assertEqual(first_timeout, (8, 45))

                # Second call retried the same model without thinkingConfig
                self.assertEqual(captured_calls[0]["url"], captured_calls[1]["url"])
                second_cfg = captured_calls[1]["json"]["generationConfig"]
                self.assertNotIn("thinkingConfig", second_cfg)

            # Verify test_llm_connection uses crisp (8, 15) timeout and thinkingLevel="MINIMAL" for gemini-3*
            llm_engine._WORKING_GEMINI_MODEL = None
            llm_engine._DISCOVERED_MODELS_CACHE.clear()
            test_conn_calls = []

            def fake_post_test_conn(url, headers=None, json=None, timeout=None):
                test_conn_calls.append({"url": url, "json": json, "timeout": timeout})
                return make_resp(
                    200,
                    {"candidates": [{"content": {"parts": [{"text": "OK"}]}}]},
                    reason="OK",
                    url=url,
                )

            with mock.patch.object(llm_engine, "_discover_gemini_models", return_value=[]), \
                 mock.patch.object(llm_engine.requests, "post", side_effect=fake_post_test_conn):
                res_conn = llm_engine.test_llm_connection("gemini", api_key="fake-key", lang="en")
                self.assertTrue(res_conn["ok"])
                self.assertEqual(len(test_conn_calls), 1)
                self.assertEqual(test_conn_calls[0]["timeout"], (8, 15))
                self.assertEqual(
                    test_conn_calls[0]["json"]["generationConfig"].get("thinkingConfig"),
                    {"thinkingLevel": "MINIMAL"},
                )

            # 3. Verify ReadTimeout allows up to 2 fallback candidates (3 attempts total, 20s fallback)
            #    and includes models + elapsed in warning
            llm_engine._WORKING_GEMINI_MODEL = None
            llm_engine._DISCOVERED_MODELS_CACHE.clear()
            timeout_calls = []

            def fake_post_timeout(url, headers=None, json=None, timeout=None):
                timeout_calls.append({"url": url, "timeout": timeout})
                raise requests.ReadTimeout("Read timed out.")

            with mock.patch.object(llm_engine.requests, "post", side_effect=fake_post_timeout):
                r_text, source, is_live, warn, eff, sel = llm_engine._invoke_llm_router(
                    "Ping", api_key="fake-key", llm_provider="gemini", lang="en"
                )
                self.assertIsNone(r_text)
                self.assertFalse(is_live)
                self.assertEqual(eff, "local")
                self.assertEqual(len(timeout_calls), 3)
                self.assertEqual(timeout_calls[0]["timeout"], (8, 45))
                self.assertEqual(timeout_calls[1]["timeout"], (8, 20))
                self.assertEqual(timeout_calls[2]["timeout"], (8, 20))
                self.assertIn("gemini-3.5-flash-lite", warn)
                self.assertIn("gemini-2.5-flash-lite", warn)
                self.assertIn("gemini-2.5-flash", warn)
                self.assertRegex(warn, r"\d+\.\ds")

            # 4. Verify chat_soc_analyst compacts bulky dataset_summary and keeps prompt crisp
            bulky_summary = {
                "filename": "large_capture.csv",
                "total_flows": 500,
                "class_distribution": {"BENIGN": 420, "DDoS-SYN_Flood": 80},
                "top_targeted_ports": [{"port": p, "count": 10} for p in range(1, 20)],
                "consensus_summary": {
                    "unanimous_rate": 98.0,
                    "unanimous_count": 490,
                    "majority_count": 8,
                    "disputed_count": 2,
                    "total_threats": 80,
                },
                "zero_day_summary": {"anomalies_detected": 5, "zero_day_suspects": 2, "mean_anomaly_score": 21.3},
                "model_comparisons": [
                    {
                        "model_name": f"Model_{i}",
                        "f1_weighted": 99.1,
                        "consensus_agreement": 98.5,
                        "threats_detected": 80,
                        "latency_ms": 0.4,
                        "class_breakdown": {f"Class_{j}": j * 10 for j in range(15)},
                        "throughput_fps": 25000,
                    }
                    for i in range(6)
                ],
                "flows": [{"id": i, "raw_features": {"f": i}} for i in range(100)],
                "mapping_report": {"mapped": [f"col_{i}" for i in range(50)]},
            }
            captured_prompts = []

            def fake_router(prompt, **kwargs):
                captured_prompts.append(prompt)
                return ("Compact OK", "Gemini (gemini-2.5-flash)", True, None, "gemini", "gemini")

            with mock.patch.object(llm_engine, "_invoke_llm_router", side_effect=fake_router):
                res_chat = llm_engine.chat_soc_analyst(
                    question="Which ports are targeted?",
                    dataset_summary=bulky_summary,
                    selected_flow_context={"id": 7, "port": 443, "pred_class": "DDoS-SYN_Flood", "raw_features": {"a": 1, "b": 2}},
                    lang="en",
                    api_key="fake-key",
                    llm_provider="gemini",
                )
                self.assertTrue(res_chat["is_live_llm"])
                self.assertEqual(len(captured_prompts), 1)
                sent_prompt = captured_prompts[0]
                self.assertNotIn("mapping_report", sent_prompt)
                self.assertNotIn("class_breakdown", sent_prompt)
                self.assertNotIn("raw_features", sent_prompt)
                self.assertNotIn("\n  \"", sent_prompt)
                self.assertLess(len(sent_prompt), 2500)
        finally:
            llm_engine._WORKING_GEMINI_MODEL = prev_cached
            llm_engine._DISCOVERED_MODELS_CACHE.clear()
            llm_engine._DISCOVERED_MODELS_CACHE.update(prev_disc_cache)

    def test_12_explicit_gemini_model_priority_404_fallback_and_sync_endpoints(self):
        """
        Verify:
        1. DEFAULT_GEMINI_MODEL is 'gemini-3.5-flash-lite' and appears first in DEFAULT_GEMINI_MODELS.
        2. When gemini_model='gemini-3.5-flash-lite' is passed (with empty discovery cache), it is
           requested FIRST (even if _WORKING_GEMINI_MODEL holds a different cached model), includes
           thinkingConfig={'thinkingLevel': 'MINIMAL'}, and falls back cleanly on 404 to
           gemini-2.5-flash-lite (with thinkingBudget=0) and exact `Gemini (<model_used>)` reporting.
        3. The 4 LLM endpoints in backend/main.py are synchronous `def` (not `async def`)
           so blocking HTTP calls run in FastAPI's threadpool without stalling the event loop.
        """
        import inspect
        from backend import main as backend_main

        self.assertEqual(llm_engine.DEFAULT_GEMINI_MODEL, "gemini-3.5-flash-lite")
        self.assertEqual(llm_engine.DEFAULT_GEMINI_MODELS[0], "gemini-3.5-flash-lite")

        # Verify all 4 LLM endpoints are synchronous `def`
        for fn in (
            backend_main.analyze_threat,
            backend_main.campaign_synthesis_endpoint,
            backend_main.ai_chat_endpoint,
            backend_main.test_llm_endpoint,
        ):
            self.assertFalse(
                inspect.iscoroutinefunction(fn),
                f"{fn.__name__} must be synchronous def to avoid blocking uvicorn's event loop",
            )

        # Verify defensive JSON 500 error handling on unexpected exception in /api/ai-chat
        with mock.patch.object(backend_main, "chat_soc_analyst", side_effect=RuntimeError("simulated boom")):
            err_resp = backend_main.ai_chat_endpoint({"question": "test", "llm_provider": "local"})
            self.assertEqual(err_resp.status_code, 500)
            self.assertIn(b"simulated boom", err_resp.body)

        prev_cached = llm_engine._WORKING_GEMINI_MODEL
        prev_disc_cache = dict(llm_engine._DISCOVERED_MODELS_CACHE)
        llm_engine._WORKING_GEMINI_MODEL = "gemini-2.0-flash"
        llm_engine._DISCOVERED_MODELS_CACHE.clear()
        try:
            def make_resp(status_code, payload=None, reason="OK", url="https://generativelanguage.googleapis.com"):
                resp = mock.Mock(spec=requests.Response)
                resp.status_code = status_code
                resp.reason = reason
                resp.url = url
                resp.json.return_value = payload or {}
                if status_code >= 400:
                    resp.raise_for_status.side_effect = requests.HTTPError(
                        f"{status_code} {reason} for url: {url}", response=resp
                    )
                else:
                    resp.raise_for_status.return_value = None
                return resp

            called_models = []
            called_payloads = []

            def fake_post(url, headers=None, json=None, timeout=None):
                model_part = url.split("/models/", 1)[1].split(":generateContent", 1)[0]
                called_models.append(model_part)
                called_payloads.append(json)
                if model_part == "gemini-3.5-flash-lite":
                    return make_resp(
                        404,
                        {"error": {"code": 404, "status": "NOT_FOUND", "message": "Model not found"}},
                        reason="Not Found",
                        url=url,
                    )
                if model_part == "gemini-2.5-flash-lite":
                    return make_resp(
                        200,
                        {"candidates": [{"content": {"parts": [{"text": "Fallback OK"}]}}]},
                        reason="OK",
                        url=url,
                    )
                return make_resp(404, {"error": {"code": 404, "status": "NOT_FOUND"}}, reason="Not Found", url=url)

            with mock.patch.object(llm_engine.requests, "post", side_effect=fake_post), \
                 mock.patch.object(llm_engine, "_discover_gemini_models", return_value=[]):
                res_chat = llm_engine.chat_soc_analyst(
                    question="Hangi portlar hedefleniyor?",
                    dataset_summary={"filename": "test.csv", "total_flows": 10},
                    lang="tr",
                    api_key="fake-key",
                    llm_provider="gemini",
                    gemini_model="gemini-3.5-flash-lite",
                )
                self.assertTrue(res_chat["is_live_llm"])
                self.assertEqual(res_chat["answer"], "Fallback OK")
                self.assertEqual(res_chat["source"], "Gemini (gemini-2.5-flash-lite)")
                self.assertEqual(called_models, ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite"])
                # gemini-3.5-flash-lite uses thinkingLevel="MINIMAL"; gemini-2.5-flash-lite uses thinkingBudget=0
                self.assertEqual(
                    called_payloads[0]["generationConfig"].get("thinkingConfig"),
                    {"thinkingLevel": "MINIMAL"},
                )
                self.assertEqual(
                    called_payloads[1]["generationConfig"].get("thinkingConfig"),
                    {"thinkingBudget": 0},
                )

                # Explicit gemini_model passed to test_llm_connection also tries gemini-3.5-flash-lite first when discovery is empty
                called_models.clear()
                res_test = llm_engine.test_llm_connection(
                    "gemini",
                    api_key="fake-key",
                    lang="tr",
                    gemini_model="gemini-3.5-flash-lite",
                )
                self.assertTrue(res_test["ok"])
                self.assertEqual(res_test["model"], "gemini-2.5-flash-lite")
                self.assertEqual(called_models[0], "gemini-3.5-flash-lite")
                self.assertEqual(called_models[1], "gemini-2.5-flash-lite")
        finally:
            llm_engine._WORKING_GEMINI_MODEL = prev_cached
            llm_engine._DISCOVERED_MODELS_CACHE.clear()
            llm_engine._DISCOVERED_MODELS_CACHE.update(prev_disc_cache)

    def test_13_gemini3_thinking_ladder_flash_lite_ranking_and_live_discovery(self):
        """
        Verify Gemini 3.x fixes:
        1. gemini-3.8-flash sends thinkingConfig={"thinkingLevel": "MINIMAL"} first and steps through
           "LOW" (then thinkingBudget=0, then omit) on HTTP 400 rather than jumping straight to full thinking.
        2. _score_discovered_gemini_model ranks flash-lite models above non-lite flash models
           (gemini-3.8-flash-lite before gemini-3.8-flash), and _GEMINI_EXCLUDE_TOKENS excludes
           deep-research, robotics, computer-use, and thinking variants.
        3. test_llm_connection("gemini", ...) discovers /v1beta/models first, always returns
           available_models (even on ping timeout), immediately picks available_models[0] when
           requested_model is absent (zero 404 round-trips), and retries up to 2 fallback candidates
           on ReadTimeout.
        4. query_gemini_api prioritizes _DISCOVERED_MODELS_CACHE when requested_model is absent,
           and retries discovered fallback models on ReadTimeout with 20s fallback timeout.
        """
        prev_cached = llm_engine._WORKING_GEMINI_MODEL
        prev_disc_cache = dict(llm_engine._DISCOVERED_MODELS_CACHE)
        llm_engine._WORKING_GEMINI_MODEL = None
        llm_engine._DISCOVERED_MODELS_CACHE.clear()
        try:
            def make_resp(status_code, payload=None, reason="OK", url="https://generativelanguage.googleapis.com"):
                resp = mock.Mock(spec=requests.Response)
                resp.status_code = status_code
                resp.reason = reason
                resp.url = url
                resp.json.return_value = payload or {}
                if status_code >= 400:
                    resp.raise_for_status.side_effect = requests.HTTPError(
                        f"{status_code} {reason} for url: {url}", response=resp
                    )
                else:
                    resp.raise_for_status.return_value = None
                return resp

            # 1. Ranking: flash-lite preferred over regular flash; newest version first
            unsorted_models = [
                "gemini-3.8-pro",
                "gemini-3.8-flash",
                "gemini-2.5-flash",
                "gemini-3.8-flash-lite-preview",
                "gemini-2.5-flash-lite",
                "gemini-3.8-flash-lite",
            ]
            ranked = sorted(unsorted_models, key=llm_engine._score_discovered_gemini_model)
            self.assertEqual(ranked[0], "gemini-3.8-flash-lite")
            self.assertEqual(ranked[1], "gemini-2.5-flash-lite")
            self.assertLess(ranked.index("gemini-3.8-flash-lite"), ranked.index("gemini-3.8-flash"))
            self.assertLess(ranked.index("gemini-3.8-flash"), ranked.index("gemini-3.8-pro"))

            # 2. Gemini 3.8 thinkingConfig ladder: MINIMAL -> LOW on 400 (does NOT jump straight to full thinking)
            g3_configs = []

            def fake_post_g3_step(url, headers=None, json=None, timeout=None):
                g3_configs.append(json["generationConfig"].get("thinkingConfig"))
                if len(g3_configs) == 1:
                    return make_resp(
                        400,
                        {"error": {"code": 400, "message": "thinkingLevel MINIMAL is not supported for this model"}},
                        reason="Bad Request",
                        url=url,
                    )
                return make_resp(
                    200,
                    {"candidates": [{"content": {"parts": [{"text": "Fast LOW reply"}]}}]},
                    reason="OK",
                    url=url,
                )

            with mock.patch.object(llm_engine.requests, "post", side_effect=fake_post_g3_step):
                text, model_used = llm_engine.query_gemini_api(
                    "Ping", "g3-key", gemini_model="gemini-3.8-flash"
                )
                self.assertEqual(text, "Fast LOW reply")
                self.assertEqual(model_used, "gemini-3.8-flash")
                self.assertEqual(
                    g3_configs,
                    [{"thinkingLevel": "MINIMAL"}, {"thinkingLevel": "LOW"}],
                )

            # Full 4-step Gemini 3 ladder: MINIMAL -> LOW -> thinkingBudget:0 -> omit
            g3_full_ladder = []

            def fake_post_g3_full(url, headers=None, json=None, timeout=None):
                g3_full_ladder.append(json["generationConfig"].get("thinkingConfig"))
                if len(g3_full_ladder) < 4:
                    return make_resp(
                        400,
                        {"error": {"code": 400, "message": "thinking_level not supported"}},
                        reason="Bad Request",
                        url=url,
                    )
                return make_resp(
                    200,
                    {"candidates": [{"content": {"parts": [{"text": "Omitted OK"}]}}]},
                    reason="OK",
                    url=url,
                )

            with mock.patch.object(llm_engine.requests, "post", side_effect=fake_post_g3_full):
                text, _ = llm_engine.query_gemini_api("Ping", "g3-key-full", gemini_model="gemini-3.8-flash")
                self.assertEqual(text, "Omitted OK")
                self.assertEqual(
                    g3_full_ladder,
                    [
                        {"thinkingLevel": "MINIMAL"},
                        {"thinkingLevel": "LOW"},
                        {"thinkingBudget": 0},
                        None,
                    ],
                )

            # 3. test_llm_connection discovers /v1beta/models first, filters slow/excluded variants,
            #    returns available_models, and avoids 404s when requested_model is absent
            live_models_payload = {
                "models": [
                    {"name": "models/gemini-3.8-flash", "supportedGenerationMethods": ["generateContent"]},
                    {"name": "models/gemini-3.8-flash-lite", "supportedGenerationMethods": ["generateContent"]},
                    {"name": "models/gemini-2.5-flash-lite", "supportedGenerationMethods": ["generateContent"]},
                    {"name": "models/gemini-2.5-flash-thinking", "supportedGenerationMethods": ["generateContent"]},
                    {"name": "models/gemini-deep-research-pro", "supportedGenerationMethods": ["generateContent"]},
                    {"name": "models/gemini-robotics-er", "supportedGenerationMethods": ["generateContent"]},
                    {"name": "models/gemini-computer-use-preview", "supportedGenerationMethods": ["generateContent"]},
                ]
            }
            pinged_models = []

            def fake_post_live(url, headers=None, json=None, timeout=None):
                model_part = url.split("/models/", 1)[1].split(":generateContent", 1)[0]
                pinged_models.append({"model": model_part, "timeout": timeout, "cfg": json["generationConfig"]})
                return make_resp(
                    200,
                    {"candidates": [{"content": {"parts": [{"text": "OK"}]}}]},
                    reason="OK",
                    url=url,
                )

            with mock.patch.object(
                llm_engine.requests, "get", return_value=make_resp(200, live_models_payload)
            ) as mock_get, mock.patch.object(llm_engine.requests, "post", side_effect=fake_post_live):
                res = llm_engine.test_llm_connection(
                    "gemini",
                    api_key="live-key-1",
                    lang="en",
                    gemini_model="gemini-3.5-flash-lite",  # Not in live account models
                )
                self.assertTrue(res["ok"])
                self.assertEqual(res["model"], "gemini-3.8-flash-lite")
                self.assertEqual(
                    res["available_models"],
                    ["gemini-3.8-flash-lite", "gemini-2.5-flash-lite", "gemini-3.8-flash"],
                )
                mock_get.assert_called_once()
                # Immediately pinged gemini-3.8-flash-lite with ZERO 404s and 15s timeout
                self.assertEqual(len(pinged_models), 1)
                self.assertEqual(pinged_models[0]["model"], "gemini-3.8-flash-lite")
                self.assertEqual(pinged_models[0]["timeout"], (8, 15))
                self.assertEqual(
                    pinged_models[0]["cfg"].get("thinkingConfig"),
                    {"thinkingLevel": "MINIMAL"},
                )

                # Subsequent query_gemini_api with non-existent requested_model uses _DISCOVERED_MODELS_CACHE directly
                pinged_models.clear()
                text, used = llm_engine.query_gemini_api(
                    "Analyze flow", "live-key-1", gemini_model="gemini-3.5-flash-lite"
                )
                self.assertEqual(text, "OK")
                self.assertEqual(used, "gemini-3.8-flash-lite")
                self.assertEqual(len(pinged_models), 1)
                self.assertEqual(pinged_models[0]["model"], "gemini-3.8-flash-lite")

            # 4. Even if ping times out across all 3 models, test_llm_connection still returns available_models
            #    and retries up to 2 fallback candidates (3 total)
            timeout_models = []

            def fake_post_all_timeout(url, headers=None, json=None, timeout=None):
                model_part = url.split("/models/", 1)[1].split(":generateContent", 1)[0]
                timeout_models.append({"model": model_part, "timeout": timeout})
                raise requests.ReadTimeout("timed out")

            with mock.patch.object(
                llm_engine.requests, "get", return_value=make_resp(200, live_models_payload)
            ), mock.patch.object(llm_engine.requests, "post", side_effect=fake_post_all_timeout):
                res_fail = llm_engine.test_llm_connection("gemini", api_key="live-key-timeout", lang="en")
                self.assertFalse(res_fail["ok"])
                self.assertEqual(
                    res_fail["available_models"],
                    ["gemini-3.8-flash-lite", "gemini-2.5-flash-lite", "gemini-3.8-flash"],
                )
                self.assertEqual(
                    [m["model"] for m in timeout_models],
                    ["gemini-3.8-flash-lite", "gemini-2.5-flash-lite", "gemini-3.8-flash"],
                )
                for m in timeout_models:
                    self.assertEqual(m["timeout"], (8, 15))

            # 5. Discovered-model ReadTimeout fallback in query_gemini_api:
            #    static defaults 404 -> discover models -> 1st discovered times out -> 2nd discovered succeeds with 20s timeout
            llm_engine._WORKING_GEMINI_MODEL = None
            disc_timeout_calls = []

            def fake_post_disc_timeout(url, headers=None, json=None, timeout=None):
                model_part = url.split("/models/", 1)[1].split(":generateContent", 1)[0]
                disc_timeout_calls.append({"model": model_part, "timeout": timeout})
                if model_part == "gemini-3.8-flash-lite":
                    raise requests.ReadTimeout("slow model")
                if model_part == "gemini-3.8-flash":
                    return make_resp(
                        200,
                        {"candidates": [{"content": {"parts": [{"text": "Recovered on 2nd discovered"}]}}]},
                        reason="OK",
                        url=url,
                    )
                return make_resp(404, {"error": {"code": 404, "status": "NOT_FOUND"}}, reason="Not Found", url=url)

            disc_payload = {
                "models": [
                    {"name": "models/gemini-3.8-flash-lite", "supportedGenerationMethods": ["generateContent"]},
                    {"name": "models/gemini-3.8-flash", "supportedGenerationMethods": ["generateContent"]},
                ]
            }
            with mock.patch.object(
                llm_engine.requests, "get", return_value=make_resp(200, disc_payload)
            ), mock.patch.object(llm_engine.requests, "post", side_effect=fake_post_disc_timeout):
                text, used = llm_engine.query_gemini_api("Summarize", "disc-fallback-key")
                self.assertEqual(text, "Recovered on 2nd discovered")
                self.assertEqual(used, "gemini-3.8-flash")
                self.assertEqual(disc_timeout_calls[-2], {"model": "gemini-3.8-flash-lite", "timeout": (8, 45)})
                self.assertEqual(disc_timeout_calls[-1], {"model": "gemini-3.8-flash", "timeout": (8, 20)})
        finally:
            llm_engine._WORKING_GEMINI_MODEL = prev_cached
            llm_engine._DISCOVERED_MODELS_CACHE.clear()
            llm_engine._DISCOVERED_MODELS_CACHE.update(prev_disc_cache)


if __name__ == "__main__":
    unittest.main()
