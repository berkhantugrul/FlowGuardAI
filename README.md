# FlowGuard AI

**Privacy-Preserving Encrypted Network Traffic Analysis Combining Multi-Model Machine Learning, Feature-Weighted Custom Neural Networks, Unsupervised Anomaly Detection, Explainable AI (XAI), and Local RAG-LLM Decision Support.**

> **Academic Project:** Ankara University — Department of Computer Engineering (M.Sc. with Thesis)  
> **Course:** 802600715151 Artificial Intelligence (*Yapay Zeka*) — **Instructor:** Prof. Dr. Mehmet Serdar GÜZEL  
> **Author:** Berk Han Tuğrul (26812608)

---

## Overview

Over 95% of modern web traffic is encrypted with HTTPS/TLS. Traditional inspection tools rely on reading packet contents, which is ineffective on encrypted flows and raises data-privacy concerns under GDPR and KVKK.

**FlowGuard AI** analyzes encrypted network traffic strictly through **35 statistical connection metadata features** (flow duration, packet rates, packet-size distributions, inter-arrival timing gaps, and basic TCP flags) without decrypting or inspecting packet payloads. It combines five core AI capabilities in an interactive open-source web platform:

1. **8-Model Supervised Classification:** Compares 5 standard ML baselines (`XGBoost`, `LightGBM`, `Random Forest`, `MLP`, `Logistic Regression`), a custom self-model (`DeepFlowGuardNet`: 1D-CNN + Squeeze-and-Excitation Attention + Residual Dense blocks), and 2 interactive **Model Studio** PyTorch networks (`StudioFlowNet-Default` and `StudioFlowNet-Tuned`).
2. **Custom Model Studio (`CustomWeightedFlowNet`):** Lets users configure initial weights (`0.0×–3.0×`) for 5 semantic feature groups, per-class loss weights (`0.5×–3.0×`), hidden layer widths, activations, and optimizers, then train and compare custom PyTorch models live in the browser.
3. **Unsupervised Anomaly Detection:** A `HybridZeroDayDetector` combining a PyTorch Deep Bottleneck Autoencoder (`35→24→12→6→12→24→35`) and a 200-tree Isolation Forest trained strictly on **normal (`BENIGN`) flows** to flag unseen attack patterns.
4. **Mathematical Explainable AI (XAI):** Computes live 64-step PyTorch **Integrated Gradients** ($\Delta = 0.00612$), exact native C++ **TreeSHAP** (XGBoost/LightGBM), 64-channel **SE-Attention** weights, and **What-If Counterfactual Explanations** in physical units.
5. **Local TF-IDF RAG + Multi-LLM Decision Support:** Grounds technical XAI and anomaly outputs with a 12-document local TF-IDF knowledge base and routes them to **on-premises Ollama (`qwen2.5:3b`)** (zero external data transfer), optional **Google Gemini API**, or an instant deterministic offline synthesizer.

---

## Key Benchmark Results (Real Kaggle Datasets)

All models were trained and evaluated on real public Kaggle datasets (`cicids2017_cleaned.csv`, `Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv`, `02-16-2018.csv`, and `UNSW_NB15_testing-set.csv` — totaling **3.97M+ raw traffic records**).

### 1. Real CIC-IDS2017 Held-Out Test Set (60,143 Stratified Flows — 45,107 Train / 15,036 Test)

| Model Architecture | Accuracy | Weighted F1 | Macro F1 | ROC-AUC | Train Time | Latency (ms/flow) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **XGBoost** | **99.41%** | **99.41%** | **99.28%** | 0.9999 | 1.17 s | 0.0020 |
| **LightGBM** | 99.39% | 99.39% | 99.27% | 0.9999 | 1.00 s | 0.0054 |
| **Random Forest** | 99.22% | 99.22% | 99.07% | 0.9997 | 0.63 s | 0.0241 |
| **StudioFlowNet-Tuned (Model Studio)** | **98.09%** | **98.10%** | **97.47%** | **0.9988** | 18.90 s | 0.0032 |
| **StudioFlowNet-Default (Model Studio)** | 97.07% | 97.08% | 96.14% | 0.9978 | 10.84 s | 0.0023 |
| **MLP (Scikit-Learn)** | 96.92% | 96.93% | 96.12% | 0.9982 | 4.11 s | 0.0007 |
| **DeepFlowGuardNet (Self-Model)** | 95.78% | 95.78% | 94.89% | 0.9976 | 27.83 s | 0.0039 |
| **Logistic Regression (Baseline)** | 92.11% | 92.05% | 91.14% | 0.9905 | 1.12 s | 0.0001 |

### 2. Model Studio Tuning Impact (`StudioFlowNet-Default` vs. `StudioFlowNet-Tuned`)

- **Configuration changes:** Feature-group weights boosted (`Packet Sizes 2.2×`, `Timing 1.8×`, `Port/Balance 1.6×`, `TCP Flags 1.4×`, `Speed 1.2×`), minority class loss weights (`SQL Injection 2.2×`, `BruteForce 1.5×`), wider `256→128` GELU architecture with Kaiming init (`189,212` params vs. `59,740`).
- **Measured gains on 15,036 held-out test flows:**
  - Overall Accuracy: **+1.02 pp** (`97.07% → 98.09%`) | Macro F1: **+1.33 pp** (`96.14% → 97.47%`)
  - `Web_Attack-SQLi` F1: **+3.76 pp** (`89.10% → 92.86%`, `97.01%` recall)
  - `Web_Attack-BruteForce` F1: **+2.24 pp** (`95.21% → 97.45%`, `98.45%` recall)
  - Normal-traffic false positives reduced by **33%** (`303 → 202` out of 5,000)

### 3. Cross-Dataset Generalization & Unsupervised Anomaly Detection

| Real Kaggle Dataset | Mapped Features | Best Direct Transfer (Bin / W-F1) | Best Local Retrain W-F1 | Studio Retrain (Def / Tun) | Normal-Only Anomaly ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **CIC-IDS2017** (15.5k eval) | 31 / 35 | 98.29% / 99.33% (LGBM) | 99.51% (XGBoost) | 96.00% / 96.51% | 0.852 AE / 0.828 Hyb |
| **CIC-DDoS2019** (Friday) | 35 / 35 | 99.44% / 99.62% (RF/XGB/LGBM) | 99.95% (LGBM/MLP) | 99.89% / 99.89% | 0.846 AE / 0.795 Hyb |
| **CSE-CIC-IDS2018** (Cloud) | 33 / 35 | 83.98% (LR) / 66.57% (LGBM) | 99.92% (RF/XGB/LGBM) | 99.89% / 99.87% (`0.9996` AUC) | **0.995 AE / 0.997 Hyb** |
| **UNSW-NB15** (Testing) | 13 / 35 | 61.36% (LR) / 58.79% (LGBM) | 79.72% (RF) / 79.68% (XGB) | 75.73% / 76.91% (`78.96%` Acc) | 0.808 AE / 0.764 Hyb |

---

## Project Structure

```text
flowguard-ai/
├── backend/
│   ├── main.py                  # FastAPI REST server (inference, upload, XAI, Studio, RAG-LLM, report export)
│   ├── universal_mapper.py      # Automatic schema alignment into 35 canonical flow features
│   ├── pcap_parser.py           # Scapy bidirectional PCAP/PCAPNG flow extractor
│   └── report_generator.py      # Printable HTML incident summary report generator
├── models/
│   ├── flowguard_net.py         # DeepFlowGuardNet (1D-CNN + SE-Attention + Residual Dense)
│   ├── custom_model_builder.py  # CustomWeightedFlowNet + live PyTorch Model Studio trainer
│   ├── anomaly_detector.py      # Benign-only Deep Autoencoder + Isolation Forest
│   ├── xai_engine.py            # Integrated Gradients, Exact TreeSHAP, SE-Attention & Counterfactuals
│   └── train_real_kaggle_models.py # Full 6-model + Zero-Day training pipeline on Kaggle CIC-IDS2017
├── llm/
│   ├── rag_kb.py                # Local TF-IDF bi-gram retrieval engine (12 reference guides)
│   └── engine.py                # Multi-provider LLM router (Ollama / Google Gemini / Offline)
├── frontend/
│   └── src/
│       ├── App.jsx              # React + Material UI dashboard (Light/Dark theme, TR/EN)
│       ├── components/ModelStudio.jsx # Interactive SVG neural architecture & weight studio
│       └── i18n.js              # Full Turkish & English localization
├── scripts/
│   ├── train_custom_studio_pair.py # Reproduces StudioFlowNet-Default & StudioFlowNet-Tuned
│   └── run_paper_experiment.py  # Multi-dataset 8-model + XAI + Anomaly + LLM benchmark runner
├── saved_models/                # Trained classifiers, scaler, encoder, anomaly detector & Studio models
├── results/                     # Saved JSON benchmark reports across all 4 Kaggle datasets
└── tests/                       # Automated E2E, upload, XAI, Model Studio & full checklist tests
```

---

## Quick Start

### 1. Prerequisites
- Python 3.10+
- Node.js 18+
- *(Optional for local on-premises LLM)* [Ollama](https://ollama.com/) with `ollama pull qwen2.5:3b`

### 2. Install Dependencies
```bash
pip install -r requirements.txt

cd frontend
npm install
```

### 3. Run the Web Platform
Open two terminals from the project root:

```bash
# Terminal 1 — FastAPI Backend (http://127.0.0.1:8000)
uvicorn backend.main:app --host 127.0.0.1 --port 8000

# Terminal 2 — React + Vite Frontend (http://localhost:3000)
cd frontend
npm run dev
```

Visit **`http://localhost:3000`** to upload `.csv` or `.pcap`/`.pcapng` files, compare all trained models side-by-side, inspect live XAI explanations, design custom PyTorch networks in **Model Studio**, and query the **AI Assistant** (Local Ollama, Google Gemini, or Offline mode).

---

## Reproducing Benchmarks & Running Tests

```bash
# Run automated test suites (27 unit/E2E tests)
python -m unittest tests/test_flowguard_e2e.py tests/test_comparative_upload.py tests/test_ai_v3_features.py tests/test_custom_model_studio.py

# Run full 14-point system audit
python tests/run_full_checklist_audit.py

# Run multi-dataset experiment on any real Kaggle CSV or PCAP file
python scripts/run_paper_experiment.py --input path/to/dataset.csv --retrain-eval --ollama-model qwen2.5:3b
```

> **Note on Large Raw Datasets:** Multi-hundred-MB Kaggle CSVs (`cicids2017_cleaned.csv`, CSE-CIC-IDS2018, UNSW-NB15 raw files) are excluded from Git via `.gitignore` due to GitHub's 100 MB file limit. Ready-to-run sample captures (`data/real_cicids2017_live_sample.csv`, `data/sample_capture.pcap`) and all trained production models are included so the platform runs immediately out of the box.
