# FlowGuard AI

An open-source web platform for analyzing encrypted network traffic and detecting web attacks and DDoS attempts strictly from statistical flow metadata—without decrypting or reading packet contents.

## What It Does

- **Zero-Payload Traffic Analysis:** Accepts `.csv` flow logs and raw `.pcap` / `.pcapng` packet captures, automatically aligning diverse schemas into 35 standard behavioral flow features (duration, packet rates, packet sizes, inter-arrival timing, and TCP flags).
- **Multi-Model Classification:** Runs multiple machine learning and deep learning models side-by-side (`XGBoost`, `LightGBM`, `Random Forest`, `MLP`, `Logistic Regression`, and the custom `DeepFlowGuardNet` architecture) so traffic can be compared across classifiers.
- **Custom Model Studio:** Provides an interactive PyTorch studio to adjust feature-group weights, class loss weights, layer sizes, and training hyperparameters, then train and evaluate custom models directly from the web interface.
- **Unsupervised Anomaly Detection:** Uses a Deep Autoencoder and Isolation Forest trained on normal traffic to flag unusual or previously unseen flow patterns.
- **Explainable AI (XAI):** Highlights which flow features drove each prediction using Integrated Gradients, TreeSHAP, attention weights, and counterfactual ("what would need to change") analysis.
- **LLM Decision Support:** Uses a local TF-IDF knowledge base paired with local **Ollama**, optional **Google Gemini**, or an offline fallback to summarize suspicious flows and suggest basic mitigation steps.
- **Interactive Dashboard & Reporting:** Built with FastAPI and React (Material UI) with Light/Dark themes, Turkish/English language support, and one-click HTML summary report export.

## Tech Stack

- **Backend & ML:** Python, FastAPI, PyTorch, Scikit-Learn, XGBoost, LightGBM, Scapy
- **Frontend:** React, Vite, Material UI (MUI), Recharts
- **LLM & Retrieval:** Local TF-IDF RAG, Ollama (on-premises), Google Gemini API

## Quick Start

```bash
# 1. Install backend dependencies
pip install -r requirements.txt

# 2. Install frontend dependencies
cd frontend
npm install
```

Run backend and frontend in separate terminals:

```bash
# Backend (http://127.0.0.1:8000)
uvicorn backend.main:app --host 127.0.0.1 --port 8000

# Frontend (http://localhost:3000)
cd frontend
npm run dev
```

*(Optional)* For local on-premises LLM summaries, install [Ollama](https://ollama.com/) and pull a lightweight model such as `ollama pull qwen2.5:3b`.
