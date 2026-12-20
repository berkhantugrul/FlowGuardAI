"""
Bilingual (EN + TR) Publication-Grade 300-DPI Figure Generator for FlowGuard AI
Written in clear Computer Science & Artificial Intelligence terminology (minimal security jargon)
for both English and natural Turkish academic papers and presentations.
"""

import json
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_ROOT = os.path.join(BASE_DIR, "docs", "figures")
os.makedirs(os.path.join(FIG_ROOT, "en"), exist_ok=True)
os.makedirs(os.path.join(FIG_ROOT, "tr"), exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.2,
    "axes.titlesize": 10.1,
    "axes.titleweight": "bold",
    "axes.labelsize": 9.1,
    "axes.edgecolor": "#334155",
    "axes.linewidth": 0.8,
    "xtick.labelsize": 8.1,
    "ytick.labelsize": 8.1,
    "legend.fontsize": 7.9,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "savefig.facecolor": "white",
})

NAVY = "#0F172A"
BLUE = "#1D4ED8"
TEAL = "#0D9488"
AMBER = "#D97706"
CORAL = "#DC2626"
SLATE = "#64748B"
PURPLE = "#7C3AED"
PINK = "#DB2777"
CYAN = "#0284C7"


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def generate_fig1_architecture(lang="en"):
    """Fig. 1: End-to-End FlowGuard AI Five-Stage Pipeline (CS-Friendly)."""
    fig, ax = plt.subplots(figsize=(11.8, 4.5))
    ax.set_xlim(0, 11.8)
    ax.set_ylim(0, 4.5)
    ax.axis("off")

    def box(x, y, w, h, title, body, fc="#F8FAFC", ec="#1E3A8A", tc="#0F172A", title_bg=None):
        rect = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.10",
                              facecolor=fc, edgecolor=ec, linewidth=1.25)
        ax.add_patch(rect)
        hdr_h = min(0.36, h * 0.30)
        hdr = FancyBboxPatch((x, y + h - hdr_h), w, hdr_h, boxstyle="round,pad=0.04,rounding_size=0.08",
                             facecolor=title_bg, edgecolor=ec, linewidth=1.0)
        ax.add_patch(hdr)
        ax.text(x + w / 2, y + h - hdr_h / 2, title, ha="center", va="center",
                fontsize=8.2, fontweight="bold", color="white")
        ax.text(x + w / 2, y + (h - hdr_h) / 2, body, ha="center", va="center",
                fontsize=6.9, color=tc, linespacing=1.30)

    def arrow(x1, y1, x2, y2, color="#334155"):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2),
                                     arrowstyle="-|>,head_length=5,head_width=3",
                                     color=color, linewidth=1.25, mutation_scale=1.0))

    if lang == "tr":
        t = {
            "s1_t": "1. Veri Girişi",
            "s1_b": "Şifreli Ağ Trafiği\nCSV Trafik Kayıtları\nveya PCAP Dosyaları\n(Paket içeriği okunmaz,\nyalnızca özet meta veri)",
            "s2_t": "2. Ön İşleme ve Hizalama",
            "s2_b": "Otomatik Sütun Eşleme\n35 Standart Akış Özelliği\n(Boyut, Süre, Hız,\nBağlantı Bayrakları)\nTemizleme + Z-Skoru",
            "s3a_t": "3A. 8 Modelli Sınıflandırma",
            "s3a_b": "XGBoost | LightGBM | RF | MLP | Lojistik Regresyon\nDeepFlowGuardNet (Özgün) + Model Stüdyosu:\nStudioFlowNet-Default & StudioFlowNet-Tuned\n(Ayarlanabilir 5 Grup Ağırlığı + 1D-CNN + Dikkat)",
            "s3b_t": "3B. Denetimsiz Anomali Tespiti",
            "s3b_b": "Yalnızca Normal Akışlarla Eğitim (12.750 kayıt)\nDerin Autoencoder (35→24→12→6→35)\n+ 200 Ağaçlı Isolation Forest (0.60 AE + 0.40 IF)",
            "s3c_t": "3C. Açıklanabilir Yapay Zeka (XAI)",
            "s3c_b": "PyTorch Integrated Gradients (m=64, Δ=0.0061)\nKesin TreeSHAP + 64-Kanal Dikkat Ağırlıkları\nKarşıt Senaryo ('Normal olması için ne değişmeli?')",
            "s4_t": "4. Bilgi Destekli LLM",
            "s4_b": "Yerel TF-IDF Bilgi Tabanı\n(12 Kılavuz Belgesi)\n\nEsnek Dil Modeli Seçimi:\n• Yerel Ollama\n  (qwen2.5:3b, ~1.5 sn)\n• Google Gemini API\n  (3.x / 2.5 Flash-Lite)\n• Çevrimdışı Özetleyici\n  (Kural Tabanlı, ~2.8 ms)",
            "s4b_t": "Karar Destek Özeti",
            "s4b_b": "8 Modelin Ortak Kararı\nEn Etkili Özellikler\nKarşıt Senaryo Farkları\nAnomali Skoru (0-100)",
            "s5_t": "5. Web Arayüzü",
            "s5_b": "FastAPI + React MUI\n(Açık/Koyu, TR/EN)\n\n• CSV/PCAP Yükleme ve\n  8 Model Karşılaştırması\n• Etkileşimli XAI ve\n  Anomali İnceleme\n• Model Stüdyosu\n  (Canlı PyTorch Eğitimi)\n• Yapay Zeka Asistanı &\n  Basit Önlem Önerileri\n• Tek Tıkla HTML Rapor",
        }
    else:
        t = {
            "s1_t": "1. Data Ingestion",
            "s1_b": "Encrypted Traffic\nMulti-Format CSV Logs\nor Raw PCAP Files\n(Zero payload reading,\nflow metadata only)",
            "s2_t": "2. Preprocessing & Align",
            "s2_b": "Automatic Column Match\n35 Standard Flow Features\n(Sizes, Timing, Rates,\nConnection Flags)\nCleaning + Z-Score Scale",
            "s3a_t": "3A. 8-Model Classification",
            "s3a_b": "XGBoost | LightGBM | RF | MLP | Logistic Reg.\nDeepFlowGuardNet (Self-Model) + Model Studio:\nStudioFlowNet-Default & StudioFlowNet-Tuned\n(Configurable 5-Group Gates + 1D-CNN + Attention)",
            "s3b_t": "3B. Unsupervised Anomaly Detection",
            "s3b_b": "Trained Strictly on Normal Flows (12,750 samples)\nDeep Autoencoder (35→24→12→6→35)\n+ 200-Tree Isolation Forest (0.60 AE + 0.40 IF)",
            "s3c_t": "3C. Explainable AI (XAI)",
            "s3c_b": "PyTorch Integrated Gradients (m=64, Δ=0.0061)\nExact TreeSHAP + Live 64-Ch Attention Weights\nWhat-If Counterfactuals (Physical Feature Units)",
            "s4_t": "4. RAG + Multi-LLM",
            "s4_b": "Local TF-IDF Retrieval\n(12 Reference Guides)\n\nFlexible LLM Router:\n• Local Ollama\n  (qwen2.5:3b, ~1.5s)\n• Cloud Google Gemini\n  (3.x / 2.5 Flash-Lite)\n• Offline Synthesizer\n  (Deterministic, ~2.8ms)",
            "s4b_t": "Decision Context",
            "s4b_b": "8-Model Majority Votes\nTop Influential Features\nWhat-If Feature Deltas\nAnomaly Score (0-100)",
            "s5_t": "5. Web Application",
            "s5_b": "FastAPI + React MUI\n(Light/Dark, TR/EN)\n\n• CSV/PCAP Upload &\n  8-Model Comparison\n• Interactive XAI &\n  Anomaly Inspector\n• Custom Model Studio\n  (Live PyTorch Trainer)\n• AI Chat Assistant &\n  Basic Defense Advice\n• 1-Click HTML Report",
        }

    box(0.15, 2.40, 2.00, 1.85, t["s1_t"], t["s1_b"], fc="#EFF6FF", ec=BLUE, title_bg=BLUE)
    box(0.15, 0.25, 2.00, 1.80, t["s2_t"], t["s2_b"], fc="#F0FDFA", ec=TEAL, title_bg=TEAL)
    arrow(1.15, 2.34, 1.15, 2.11, BLUE)

    box(2.60, 2.95, 3.85, 1.32, t["s3a_t"], t["s3a_b"], fc="#EFF6FF", ec=BLUE, title_bg=NAVY)
    box(2.60, 1.56, 3.85, 1.18, t["s3b_t"], t["s3b_b"], fc="#FEF3C7", ec=AMBER, title_bg=AMBER)
    box(2.60, 0.22, 3.85, 1.14, t["s3c_t"], t["s3c_b"], fc="#F5F3FF", ec=PURPLE, title_bg=PURPLE)

    arrow(2.21, 1.50, 2.54, 3.55, TEAL)
    arrow(2.21, 1.25, 2.54, 2.15, TEAL)
    arrow(2.21, 0.95, 2.54, 0.78, TEAL)

    box(6.95, 1.65, 2.40, 2.62, t["s4_t"], t["s4_b"], fc="#ECFDF5", ec="#047857", title_bg="#047857")
    box(6.95, 0.22, 2.40, 1.16, t["s4b_t"], t["s4b_b"], fc="#F8FAFC", ec="#475569", title_bg="#475569")

    arrow(6.51, 3.45, 6.89, 3.05, NAVY)
    arrow(6.51, 2.15, 6.89, 2.25, AMBER)
    arrow(6.51, 0.78, 6.89, 0.78, PURPLE)
    arrow(8.15, 1.43, 8.15, 1.59, "#475569")

    box(9.75, 0.25, 1.90, 4.00, t["s5_t"], t["s5_b"], fc="#F8FAFC", ec=NAVY, title_bg=NAVY)
    arrow(9.41, 2.95, 9.69, 2.95, "#047857")
    arrow(9.41, 0.90, 9.69, 1.25, "#475569")

    out = os.path.join(FIG_ROOT, lang, "fig1_system_architecture.png")
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Saved:", out)


def generate_fig2_8model_benchmark(lang="en"):
    """Fig. 2: Real 60k CIC-IDS2017 8-Model F1 Comparison & Accuracy-Speed Trade-off."""
    bm = load_json(os.path.join(BASE_DIR, "saved_models", "benchmark_metrics.json"))
    st = load_json(os.path.join(BASE_DIR, "results", "custom_studio_comparison.json"))

    rows = [
        ("XGBoost", "XGBoost", bm["results"]["XGBoost"]["f1_weighted"] * 100, bm["results"]["XGBoost"]["f1_macro"] * 100, bm["results"]["XGBoost"]["accuracy"] * 100, bm["results"]["XGBoost"]["inference_latency_ms"], BLUE, "o", 80),
        ("LightGBM", "LightGBM", bm["results"]["LightGBM"]["f1_weighted"] * 100, bm["results"]["LightGBM"]["f1_macro"] * 100, bm["results"]["LightGBM"]["accuracy"] * 100, bm["results"]["LightGBM"]["inference_latency_ms"], TEAL, "s", 80),
        ("Random Forest", "Random Forest", bm["results"]["Random Forest"]["f1_weighted"] * 100, bm["results"]["Random Forest"]["f1_macro"] * 100, bm["results"]["Random Forest"]["accuracy"] * 100, bm["results"]["Random Forest"]["inference_latency_ms"], CYAN, "^", 90),
        ("StudioFlowNet-Tuned\n(Custom)", "StudioFlowNet-Tuned\n(Özel - Ayarlı)", st["tuned_model"]["metrics"]["f1_weighted"], st["tuned_model"]["metrics"]["f1_macro"], st["tuned_model"]["metrics"]["accuracy"], st["tuned_model"]["metrics"]["inference_latency_ms"], PINK, "*", 210),
        ("StudioFlowNet-Default\n(Custom)", "StudioFlowNet-Default\n(Özel - Varsayılan)", st["default_model"]["metrics"]["f1_weighted"], st["default_model"]["metrics"]["f1_macro"], st["default_model"]["metrics"]["accuracy"], st["default_model"]["metrics"]["inference_latency_ms"], "#F472B6", "D", 90),
        ("MLP", "MLP", bm["results"]["MLP (Scikit-Learn)"]["f1_weighted"] * 100, bm["results"]["MLP (Scikit-Learn)"]["f1_macro"] * 100, bm["results"]["MLP (Scikit-Learn)"]["accuracy"] * 100, bm["results"]["MLP (Scikit-Learn)"]["inference_latency_ms"], AMBER, "v", 85),
        ("DeepFlowGuardNet\n(Self-Model)", "DeepFlowGuardNet\n(Özgün Model)", bm["results"]["DeepFlowGuardNet (Self-Model)"]["f1_weighted"] * 100, bm["results"]["DeepFlowGuardNet (Self-Model)"]["f1_macro"] * 100, bm["results"]["DeepFlowGuardNet (Self-Model)"]["accuracy"] * 100, bm["results"]["DeepFlowGuardNet (Self-Model)"]["inference_latency_ms"], PURPLE, "p", 115),
        ("Logistic Reg.\n(Baseline)", "Lojistik Reg.\n(Temel Model)", bm["results"]["Logistic Regression (Baseline)"]["f1_weighted"] * 100, bm["results"]["Logistic Regression (Baseline)"]["f1_macro"] * 100, bm["results"]["Logistic Regression (Baseline)"]["accuracy"] * 100, bm["results"]["Logistic Regression (Baseline)"]["inference_latency_ms"], SLATE, "P", 85),
    ]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 4.45), gridspec_kw={"width_ratios": [1.24, 1.0]})
    y = np.arange(len(rows))
    h = 0.37

    lbls = [r[1] if lang == "tr" else r[0] for r in rows]
    wf1 = [r[2] for r in rows]
    mf1 = [r[3] for r in rows]

    b1_cols = [PINK if "Tuned" in r[0] else ("#EC4899" if "Default" in r[0] else (PURPLE if "DeepFlowGuard" in r[0] else BLUE)) for r in rows]
    b2_cols = ["#F9A8D4" if "Tuned" in r[0] else ("#FBCFE8" if "Default" in r[0] else ("#C4B5FD" if "DeepFlowGuard" in r[0] else TEAL)) for r in rows]

    bars1 = ax1.barh(y - h / 2, wf1, height=h, color=b1_cols, edgecolor="white", linewidth=0.4)
    bars2 = ax1.barh(y + h / 2, mf1, height=h, color=b2_cols, edgecolor="white", linewidth=0.4)

    ax1.set_yticks(y)
    ax1.set_yticklabels(lbls, fontsize=8.0)
    ax1.invert_yaxis()
    ax1.set_xlim(88, 101.8)
    ax1.set_xlabel("Test Kümesi Başarım Skoru (%) (n = 15.036)" if lang == "tr" else "Test Set Performance (%) (n = 15,036)")
    ax1.set_title("(a) 8 Modelin Sınıflandırma Başarımı (CIC-IDS2017)" if lang == "tr" else "(a) 8-Model Classification Performance (CIC-IDS2017)")
    ax1.grid(axis="x", linestyle="--", alpha=0.45, color="#CBD5E1")
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    for b in bars1:
        w = b.get_width()
        ax1.text(w + 0.16, b.get_y() + b.get_height() / 2, f"{w:.2f}%", va="center", fontsize=7.3, fontweight="bold", color=NAVY)
    for b in bars2:
        w = b.get_width()
        ax1.text(w + 0.16, b.get_y() + b.get_height() / 2, f"{w:.2f}%", va="center", fontsize=7.1, color="#475569")

    p_std_w = mpatches.Patch(color=BLUE, label="Ağırlıklı F1 (Hazır)" if lang == "tr" else "Weighted F1 (Standard)")
    p_std_m = mpatches.Patch(color=TEAL, label="Makro F1 (Hazır)" if lang == "tr" else "Macro F1 (Standard)")
    p_cus = mpatches.Patch(color=PINK, label="Model Stüdyosu (Özel)" if lang == "tr" else "Model Studio (Custom)")
    p_self = mpatches.Patch(color=PURPLE, label="Özgün Model" if lang == "tr" else "Self-Model")
    ax1.legend(handles=[p_std_w, p_std_m, p_cus, p_self], loc="lower right", frameon=True, facecolor="white", edgecolor="#E2E8F0", fontsize=7.2)

    offsets = [
        (-54, -22),
        (8, -2),
        (-58, -16),
        (9, -2),
        (9, -4),
        (-62, -4),
        (-18, -25),
        (8, 3),
    ]
    short_p = [
        "XGBoost (99.41%)",
        "LightGBM\n(99.39%)",
        "RF (99.22%)",
        "Studio-Tuned\n(98.09%)",
        "Studio-Default\n(97.07%)",
        "MLP (96.92%)",
        "DeepFlowGuardNet\n(95.78%, XAI)",
        "LogReg (92.11%)",
    ]
    for i, r in enumerate(rows):
        ax2.scatter(r[5], r[4], c=r[6], marker=r[7], s=r[8], edgecolors="white", linewidth=0.9, zorder=5)
        dx, dy = offsets[i]
        is_hi = "Studio" in r[0] or "DeepFlowGuard" in r[0]
        ax2.annotate(short_p[i], (r[5], r[4]), xytext=(dx, dy), textcoords="offset points",
                     fontsize=7.2, fontweight="bold" if is_hi else "normal",
                     color=r[6] if is_hi else NAVY)

    ax2.set_xscale("log")
    ax2.set_xlim(6e-5, 0.06)
    ax2.set_ylim(91.0, 100.5)
    ax2.axvline(0.01, color="#94A3B8", linestyle=":", linewidth=1.1)
    ax2.text(0.011, 91.5, "100 bin kayıt/sn\nsınırı" if lang == "tr" else "100k flows/s\nthreshold", fontsize=7.1, color="#64748B")
    ax2.set_xlabel("Kayıt Başına Tahmin Süresi (ms, log ölçek)" if lang == "tr" else "Inference Time per Flow (ms, log scale)")
    ax2.set_ylabel("Doğruluk (%)" if lang == "tr" else "Accuracy (%)")
    ax2.set_title("(b) Doğruluk ve Tahmin Hızı Karşılaştırması" if lang == "tr" else "(b) Accuracy vs. Prediction Speed Trade-Off")
    ax2.grid(True, which="both", linestyle="--", alpha=0.38, color="#CBD5E1")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    plt.tight_layout(w_pad=2.0)
    out = os.path.join(FIG_ROOT, lang, "fig2_cicids2017_benchmark.png")
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Saved:", out)


def generate_fig6_studio_ablation(lang="en"):
    """Fig. 6: Model Studio Comparison — Default vs Tuned."""
    st = load_json(os.path.join(BASE_DIR, "results", "custom_studio_comparison.json"))
    d_m = st["default_model"]
    t_m = st["tuned_model"]

    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(11.6, 3.65), gridspec_kw={"width_ratios": [1.05, 1.15, 1.05]})

    d_ep = [h["epoch"] for h in d_m["training_history"]]
    d_va = [h["val_acc"] for h in d_m["training_history"]]
    t_ep = [h["epoch"] for h in t_m["training_history"]]
    t_va = [h["val_acc"] for h in t_m["training_history"]]

    ax1.plot(d_ep, d_va, marker="o", markersize=4, linewidth=1.8, color=SLATE, linestyle="--",
             label="Varsayılan (128→64, ReLU)" if lang == "tr" else "Default (128→64, ReLU, 10 ep)")
    ax1.plot(t_ep, t_va, marker="s", markersize=3.8, linewidth=2.0, color=PINK,
             label="Ayarlı (256→128, GELU)" if lang == "tr" else "Tuned (256→128, GELU, 20 ep)")
    ax1.set_xlabel("Eğitim Turu (Epoch)" if lang == "tr" else "Training Epoch")
    ax1.set_ylabel("Doğrulama Doğruluğu (%)" if lang == "tr" else "Validation Accuracy (%)")
    ax1.set_title("(a) Eğitim Süreci" if lang == "tr" else "(a) Validation Convergence")
    ax1.set_ylim(93.8, 98.5)
    ax1.grid(True, linestyle="--", alpha=0.45, color="#CBD5E1")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(loc="lower right", fontsize=7.0, frameon=True, facecolor="white")

    cls_keys = ["BENIGN", "DDoS-HTTP_Flood", "DDoS-SYN_Flood", "PortScan", "Web_Attack-BruteForce", "Web_Attack-SQLi"]
    cls_short_tr = ["Normal", "HTTP DDoS", "SYN DDoS", "Port Tarama", "Parola Den.", "SQL Enj."]
    cls_short_en = ["Normal", "HTTP Flood", "SYN Flood", "PortScan", "BruteForce", "SQLi"]
    f1_d = [d_m["per_class_metrics"][c]["f1"] for c in cls_keys]
    f1_t = [t_m["per_class_metrics"][c]["f1"] for c in cls_keys]

    x = np.arange(len(cls_keys))
    w = 0.36
    ax2.bar(x - w / 2, f1_d, width=w, color="#94A3B8", edgecolor="white", label="Varsayılan" if lang == "tr" else "Studio-Default")
    ax2.bar(x + w / 2, f1_t, width=w, color=PINK, edgecolor="white", label="Ayarlı" if lang == "tr" else "Studio-Tuned")

    for i in [0, 4, 5]:
        delta = f1_t[i] - f1_d[i]
        ax2.text(x[i] + w / 2, f1_t[i] + 0.45, f"+{delta:.2f}", ha="center", va="bottom",
                 fontsize=7.0, fontweight="bold", color=PINK)

    ax2.set_xticks(x)
    ax2.set_xticklabels(cls_short_tr if lang == "tr" else cls_short_en, rotation=24, ha="right", fontsize=7.7)
    ax2.set_ylim(85, 102.5)
    ax2.set_ylabel("Sınıf Bazlı F1 Skoru (%)" if lang == "tr" else "Per-Class F1-Score (%)")
    ax2.set_title("(b) Sınıf Bazlı İyileşme (SQL +3.76)" if lang == "tr" else "(b) Per-Class F1 Gain (SQLi +3.76 pp)")
    ax2.grid(axis="y", linestyle="--", alpha=0.45, color="#CBD5E1")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="lower left", fontsize=7.2, frameon=True, facecolor="white")

    g_names_en = ["Packet\nSizes", "Timing\n& Gaps", "Port &\nBalance", "TCP\nFlags", "Rate &\nSpeed"]
    g_names_tr = ["Paket\nBoyutu", "Zaman &\nAralık", "Port &\nDenge", "TCP\nBayrak", "Trafik\nHızı"]
    g_order = ["packet_sizes", "timing_iat", "port_structure", "tcp_flags", "rate_throughput"]
    d_map = {g["group_id"]: g for g in d_m["weight_comparison"]}
    t_map = {g["group_id"]: g for g in t_m["weight_comparison"]}

    w_def_l = [d_map[g]["learned_weight"] for g in g_order]
    w_tun_i = [t_map[g]["initial_weight"] for g in g_order]
    w_tun_l = [t_map[g]["learned_weight"] for g in g_order]

    xg = np.arange(len(g_order))
    wg = 0.25
    ax3.bar(xg - wg, w_def_l, width=wg, color="#94A3B8", edgecolor="white", label="Varsayılan (Son)" if lang == "tr" else "Default (Learned)")
    ax3.bar(xg, w_tun_i, width=wg, color="#F9A8D4", edgecolor=PINK, linewidth=0.7, hatch="///", label="Ayarlı (Başlangıç)" if lang == "tr" else "Tuned (Initial)")
    ax3.bar(xg + wg, w_tun_l, width=wg, color=BLUE, edgecolor="white", label="Ayarlı (Son)" if lang == "tr" else "Tuned (Learned)")

    ax3.set_xticks(xg)
    ax3.set_xticklabels(g_names_tr if lang == "tr" else g_names_en, fontsize=7.5)
    ax3.set_ylim(0, 2.65)
    ax3.set_ylabel("Özellik Grubu Ağırlığı (×)" if lang == "tr" else "Feature-Group Weight (×)")
    ax3.set_title("(c) Başlangıç ve Öğrenilen Ağırlıklar" if lang == "tr" else "(c) Initial vs. Learned Weights")
    ax3.grid(axis="y", linestyle="--", alpha=0.45, color="#CBD5E1")
    ax3.set_axisbelow(True)
    ax3.spines["top"].set_visible(False)
    ax3.spines["right"].set_visible(False)
    ax3.legend(loc="upper right", fontsize=6.7, frameon=True, facecolor="white")

    plt.tight_layout(w_pad=1.6)
    out = os.path.join(FIG_ROOT, lang, "fig6_studio_default_vs_tuned.png")
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Saved:", out)


def generate_fig3_cross_dataset(lang="en"):
    """Fig. 3: Cross-Dataset Direct Transfer vs. Retraining Across 4 Real Kaggle Datasets."""
    files = [
        ("CIC-IDS2017\n(31/35)" if lang == "tr" else "CIC-IDS2017\n(31/35 feat.)", "paper_experiment_cicids2017_cleaned.json"),
        ("CIC-DDoS2019\n(35/35)" if lang == "tr" else "CIC-DDoS2019\n(35/35 feat.)", "paper_experiment_Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.json"),
        ("CSE-CIC-2018\n(33/35 Bulut)" if lang == "tr" else "CSE-CIC-2018\n(33/35 Cloud)", "paper_experiment_02-16-2018.json"),
        ("UNSW-NB15\n(13/35)" if lang == "tr" else "UNSW-NB15\n(13/35 feat.)", "paper_experiment_UNSW_NB15_testing-set.json"),
    ]
    models = [
        ("XGBoost", "XGBoost", BLUE),
        ("LightGBM", "LightGBM", TEAL),
        ("Random Forest", "RF", CYAN),
        ("StudioFlowNet-Tuned (Custom)", "Studio-Tuned*", PINK),
        ("StudioFlowNet-Default (Custom)", "Studio-Default*", "#F472B6"),
        ("DeepFlowGuardNet (Self-Model)", "DeepFlowGuard*", PURPLE),
        ("MLP (Scikit-Learn)", "MLP", AMBER),
        ("Logistic Regression (Baseline)", "LogReg", SLATE),
    ]

    ds_labels = [x[0] for x in files]
    zs_bin = {m[0]: [] for m in models}
    indom_wf1 = {m[0]: [] for m in models}

    for _, fn in files:
        d = load_json(os.path.join(BASE_DIR, "results", fn))
        zs_map = {m["model_name"]: m for m in d["zero_shot_models"]}
        in_map = {m["model_name"]: m for m in d["in_domain_retrained"]["models"]}
        for m_name, _, _ in models:
            zs_bin[m_name].append(zs_map[m_name]["binary_attack_f1"])
            indom_wf1[m_name].append(in_map[m_name]["f1_weighted"])

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.25), sharey=True)
    x = np.arange(len(ds_labels))
    n_m = len(models)
    width = 0.10

    for idx, (m_name, short_lbl, col) in enumerate(models):
        offset = (idx - (n_m - 1) / 2) * width
        ax1.bar(x + offset, zs_bin[m_name], width=width * 0.90, label=short_lbl, color=col, edgecolor="white", linewidth=0.35)
        ax2.bar(x + offset, indom_wf1[m_name], width=width * 0.90, label=short_lbl, color=col, edgecolor="white", linewidth=0.35)

    t1 = "(a) Yeni Veride Doğrudan Test (Saldırı/Normal F1 %)" if lang == "tr" else "(a) Direct Cross-Dataset Transfer (Attack vs. Normal F1 %)"
    t2 = "(b) Hedef Veride Yeniden Eğitim Sonrası (Ağırlıklı F1 %)" if lang == "tr" else "(b) After Local Retraining on Target Dataset (Weighted F1 %)"
    yl = "F1 Skoru (%)" if lang == "tr" else "F1-Score (%)"

    for ax, title, ylabel in [(ax1, t1, yl), (ax2, t2, "")]:
        ax.set_xticks(x)
        ax.set_xticklabels(ds_labels, fontsize=8.0)
        ax.set_ylim(0, 116)
        ax.set_title(title)
        if ylabel:
            ax.set_ylabel(ylabel)
        ax.grid(axis="y", linestyle="--", alpha=0.45, color="#CBD5E1")
        ax.set_axisbelow(True)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    ax1.annotate("%99.4 doğrudan uyum\n(XGB/LGBM/RF)" if lang == "tr" else "99.4% direct transfer\n(XGB/LGBM/RF)",
                 xy=(1 - 2 * width, 99.4), xytext=(0.75, 103.5), fontsize=7.1, fontweight="bold", color=BLUE, ha="center")
    ax1.annotate("Ortam farkı\n(Bulut trafiği)" if lang == "tr" else "Distribution shift\n(Cloud traffic)",
                 xy=(2, 84.5), xytext=(2.0, 95.0), fontsize=7.1, color=CORAL, ha="center",
                 arrowprops=dict(arrowstyle="->", color=CORAL, lw=0.8))
    ax1.annotate("Eksik sütunlar\n(13/35 özellik)" if lang == "tr" else "Missing columns\n(13/35 features)",
                 xy=(3, 62.0), xytext=(3.0, 77.0), fontsize=7.1, color=AMBER, ha="center",
                 arrowprops=dict(arrowstyle="->", color=AMBER, lw=0.8))
    ax2.annotate("Tuned %76.9 W-F1\n(Default %75.7)" if lang == "tr" else "Tuned 76.9% W-F1\n(Default 75.7%)",
                 xy=(3 - 0.5 * width, 77.5), xytext=(3.0, 91.5), fontsize=7.0, fontweight="bold", color=PINK, ha="center",
                 arrowprops=dict(arrowstyle="->", color=PINK, lw=0.8))
    ax2.annotate("%99.9 başarı\n(tüm 8 model)" if lang == "tr" else "99.9% recovery\n(all 8 models)",
                 xy=(2, 99.9), xytext=(2.0, 104.5), fontsize=7.1, fontweight="bold", color=TEAL, ha="center")

    handles, labels_leg = ax1.get_legend_handles_labels()
    fig.legend(handles, labels_leg, loc="lower center", ncol=8, frameon=True,
               facecolor="white", edgecolor="#E2E8F0", bbox_to_anchor=(0.5, -0.05), fontsize=7.3)
    plt.tight_layout(rect=[0, 0.05, 1, 1], w_pad=1.4)
    out = os.path.join(FIG_ROOT, lang, "fig3_cross_dataset_comparison.png")
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Saved:", out)


def generate_fig4_confusion_and_zeroday(lang="en"):
    """Fig. 4: StudioFlowNet-Tuned Confusion Matrix + Unsupervised Anomaly Detection."""
    st = load_json(os.path.join(BASE_DIR, "results", "custom_studio_comparison.json"))
    am = load_json(os.path.join(BASE_DIR, "saved_models", "anomaly_metrics.json"))
    d18 = load_json(os.path.join(BASE_DIR, "results", "paper_experiment_02-16-2018.json"))
    dunsw = load_json(os.path.join(BASE_DIR, "results", "paper_experiment_UNSW_NB15_testing-set.json"))
    d19 = load_json(os.path.join(BASE_DIR, "results", "paper_experiment_Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.json"))

    cm = np.array(st["tuned_model"]["confusion_matrix"], dtype=float)
    cm_norm = cm / cm.sum(axis=1, keepdims=True) * 100.0
    cls_labels = ["Normal", "HTTP DDoS", "SYN DDoS", "Port Tarama", "Parola Den.", "SQL Enj."] if lang == "tr" else ["Normal", "HTTP Flood", "SYN Flood", "PortScan", "BruteForce", "SQLi"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.6, 4.2), gridspec_kw={"width_ratios": [1.05, 1.15]})

    ax1.imshow(cm_norm, cmap="Blues", vmin=0, vmax=100, aspect="auto")
    ax1.set_xticks(range(len(cls_labels)))
    ax1.set_yticks(range(len(cls_labels)))
    ax1.set_xticklabels(cls_labels, rotation=30, ha="right", fontsize=7.9)
    ax1.set_yticklabels(cls_labels, fontsize=7.9)
    ax1.set_xlabel("Modelin Tahmini" if lang == "tr" else "Predicted Class")
    ax1.set_ylabel("Gerçek Sınıf" if lang == "tr" else "True Class")
    ax1.set_title("(a) StudioFlowNet-Tuned Karışıklık Matrisi (%)" if lang == "tr" else "(a) StudioFlowNet-Tuned Confusion Matrix (%)")

    for i in range(len(cls_labels)):
        for j in range(len(cls_labels)):
            val = cm_norm[i, j]
            cnt = int(cm[i, j])
            txt_col = "white" if val > 52 else NAVY
            if val >= 0.5 or i == j:
                ax1.text(j, i, f"{val:.1f}%\n({cnt})", ha="center", va="center", fontsize=6.6, color=txt_col,
                         fontweight="bold" if i == j else "normal")
            elif cnt > 0:
                ax1.text(j, i, f"{cnt}", ha="center", va="center", fontsize=6.1, color="#64748B")

    scenarios_en = ["CIC-IDS2017\nUnseen Attacks", "CIC-DDoS2019\nNormal-Only", "CSE-CIC-2018\nNormal-Only", "UNSW-NB15\nNormal-Only", "Novel Unseen\nAttack Patterns"]
    scenarios_tr = ["CIC-IDS2017\nYeni Saldırılar", "CIC-DDoS2019\nSadece Normal", "CSE-CIC-2018\nSadece Normal", "UNSW-NB15\nSadece Normal", "Bilinmeyen\nYeni Örüntüler"]

    ae_aucs = [
        am["unseen_attack_eval"]["autoencoder_roc_auc"],
        d19["in_domain_retrained"]["zero_day_retrained"]["autoencoder_roc_auc"],
        d18["in_domain_retrained"]["zero_day_retrained"]["autoencoder_roc_auc"],
        dunsw["in_domain_retrained"]["zero_day_retrained"]["autoencoder_roc_auc"],
        am["novel_zero_day_eval"]["autoencoder_roc_auc"],
    ]
    if_aucs = [
        am["unseen_attack_eval"]["iforest_roc_auc"],
        d19["in_domain_retrained"]["zero_day_retrained"]["iforest_roc_auc"],
        d18["in_domain_retrained"]["zero_day_retrained"]["iforest_roc_auc"],
        dunsw["in_domain_retrained"]["zero_day_retrained"]["iforest_roc_auc"],
        am["novel_zero_day_eval"]["iforest_roc_auc"],
    ]
    hyb_aucs = [
        am["unseen_attack_eval"]["hybrid_roc_auc"],
        d19["in_domain_retrained"]["zero_day_retrained"]["hybrid_roc_auc"],
        d18["in_domain_retrained"]["zero_day_retrained"]["hybrid_roc_auc"],
        dunsw["in_domain_retrained"]["zero_day_retrained"]["hybrid_roc_auc"],
        am["novel_zero_day_eval"]["hybrid_roc_auc"],
    ]

    x = np.arange(len(scenarios_en))
    w = 0.25
    b1 = ax2.bar(x - w, ae_aucs, width=w, label="Autoencoder (0.60)", color=BLUE, edgecolor="white")
    ax2.bar(x, if_aucs, width=w, label="Isolation Forest (0.40)", color=AMBER, edgecolor="white")
    b3 = ax2.bar(x + w, hyb_aucs, width=w, label="Hibrit Model" if lang == "tr" else "Hybrid Model", color=TEAL, edgecolor="white")

    for bars in (b1, b3):
        for b in bars:
            h_val = b.get_height()
            ax2.text(b.get_x() + b.get_width() / 2, h_val + 0.012, f"{h_val:.2f}", ha="center", va="bottom",
                     fontsize=6.8, fontweight="bold", color=NAVY)

    ax2.set_xticks(x)
    ax2.set_xticklabels(scenarios_tr if lang == "tr" else scenarios_en, fontsize=7.6)
    ax2.set_ylim(0.55, 1.09)
    ax2.set_ylabel("ROC-AUC (Yalnızca Normal Veri ile Eğitim)" if lang == "tr" else "ROC-AUC (Normal-Only Training)")
    ax2.set_title("(b) Denetimsiz Anomali Tespiti Başarımı" if lang == "tr" else "(b) Unsupervised Anomaly Detection Across Benchmarks")
    ax2.grid(axis="y", linestyle="--", alpha=0.45, color="#CBD5E1")
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#E2E8F0", fontsize=7.5)

    plt.tight_layout(w_pad=2.0)
    out = os.path.join(FIG_ROOT, lang, "fig4_confusion_and_zeroday.png")
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Saved:", out)


def generate_fig5_feature_importance(lang="en"):
    """Fig. 5: Top-12 Most Influential Flow Features Colored by Group."""
    bm = load_json(os.path.join(BASE_DIR, "saved_models", "benchmark_metrics.json"))
    xgb_imp = bm["feature_importances"]["XGBoost"]
    rf_imp = bm["feature_importances"]["Random Forest"]

    group_map = {
        "Flow_Packets_s": BLUE, "Fwd_Packets_s": BLUE, "Bwd_Packets_s": BLUE, "Flow_Bytes_s": BLUE,
        "FIN_Flag_Count": CORAL, "SYN_Flag_Count": CORAL, "RST_Flag_Count": CORAL,
        "PSH_Flag_Count": CORAL, "ACK_Flag_Count": CORAL, "URG_Flag_Count": CORAL,
        "Flow_Duration": AMBER, "Flow_IAT_Mean": AMBER, "Flow_IAT_Std": AMBER,
        "Flow_IAT_Max": AMBER, "Flow_IAT_Min": AMBER, "Fwd_IAT_Total": AMBER, "Bwd_IAT_Total": AMBER,
        "Destination_Port": PURPLE, "Total_Fwd_Packets": PURPLE, "Total_Backward_Packets": PURPLE,
        "Fwd_Header_Length": PURPLE, "Bwd_Header_Length": PURPLE, "Down_Up_Ratio": PURPLE,
    }

    combined = []
    for feat in xgb_imp:
        score = 0.5 * xgb_imp[feat] + 0.5 * rf_imp.get(feat, 0.0)
        g_col = group_map.get(feat, TEAL)
        combined.append((feat, xgb_imp[feat], rf_imp.get(feat, 0.0), score, g_col))
    combined.sort(key=lambda t: t[3], reverse=True)
    top12 = combined[:12]

    fig, ax = plt.subplots(figsize=(7.6, 3.85))
    y = np.arange(len(top12))
    h = 0.36
    names = [t[0].replace("_", " ") for t in top12]
    xgb_vals = [t[1] * 100 for t in top12]
    rf_vals = [t[2] * 100 for t in top12]
    cols = [t[4] for t in top12]

    ax.barh(y - h / 2, xgb_vals, height=h, color=cols, alpha=0.92, edgecolor="white")
    ax.barh(y + h / 2, rf_vals, height=h, color=cols, alpha=0.45, edgecolor=cols, linewidth=0.8, hatch="///")

    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=8.1)
    ax.invert_yaxis()
    ax.set_xlabel("Özellik Önem Skoru (%) — Gerçek CIC-IDS2017" if lang == "tr" else "Normalized Feature Importance (%) — Real CIC-IDS2017")
    ax.set_title("Kararda En Etkili 12 Trafik Özelliği (Gruba Göre)" if lang == "tr" else "Top-12 Most Influential Flow Features (by Group)")
    ax.grid(axis="x", linestyle="--", alpha=0.45, color="#CBD5E1")
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    if lang == "tr":
        patches = [
            mpatches.Patch(color=TEAL, label="Paket Boyutları"),
            mpatches.Patch(color=AMBER, label="Zamanlama ve Aralıklar"),
            mpatches.Patch(color=PURPLE, label="Port ve Trafik Dengesi"),
            mpatches.Patch(color=CORAL, label="TCP Bayrakları"),
            mpatches.Patch(color=BLUE, label="Trafik Hızı"),
            mpatches.Patch(facecolor="#475569", label="Dolu: XGBoost"),
            mpatches.Patch(facecolor="#CBD5E1", edgecolor="#475569", hatch="///", label="Taralı: RF"),
        ]
    else:
        patches = [
            mpatches.Patch(color=TEAL, label="Packet Sizes"),
            mpatches.Patch(color=AMBER, label="Timing & Gaps"),
            mpatches.Patch(color=PURPLE, label="Port & Balance"),
            mpatches.Patch(color=CORAL, label="TCP Flags"),
            mpatches.Patch(color=BLUE, label="Traffic Speed"),
            mpatches.Patch(facecolor="#475569", label="Solid: XGBoost"),
            mpatches.Patch(facecolor="#CBD5E1", edgecolor="#475569", hatch="///", label="Hatched: RF"),
        ]
    ax.legend(handles=patches, loc="lower right", ncol=2, frameon=True, facecolor="white", edgecolor="#E2E8F0", fontsize=7.5)

    plt.tight_layout()
    out = os.path.join(FIG_ROOT, lang, "fig5_feature_importance.png")
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print("Saved:", out)


if __name__ == "__main__":
    for lg in ("en", "tr"):
        generate_fig1_architecture(lg)
        generate_fig2_8model_benchmark(lg)
        generate_fig3_cross_dataset(lg)
        generate_fig4_confusion_and_zeroday(lg)
        generate_fig5_feature_importance(lg)
        generate_fig6_studio_ablation(lg)
    print("All CS-friendly EN & TR figures generated successfully.")
