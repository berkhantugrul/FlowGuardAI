"""
Real Explainable AI (XAI) Engine for Encrypted Flow Classification
Provides mathematically grounded, model-native explanations (zero hardcoded templates):
1. Exact TreeSHAP (Lundberg & Lee) via native XGBoost / LightGBM pred_contribs
2. Exact Integrated Gradients (Sundararajan et al., ICML 2017) via PyTorch autograd on DeepFlowGuardNet
3. Live Squeeze-and-Excitation (SE) Flow-Attention Channel Activations
4. Gradient-Based Counterfactual Explanations (Wachter et al.) in physical units via inverse scaling
5. Unsupervised Autoencoder Per-Feature Reconstruction Attribution
"""

import numpy as np
import torch
import torch.nn.functional as F
import xgboost as xgb


FEATURE_DESCRIPTIONS = {
    "Destination_Port": "Target port",
    "Flow_Duration": "Connection duration (µs)",
    "Total_Fwd_Packets": "Client packets sent",
    "Total_Backward_Packets": "Server packets sent",
    "Total_Length_of_Fwd_Packets": "Total bytes uploaded",
    "Total_Length_of_Bwd_Packets": "Total bytes downloaded",
    "Fwd_Packet_Length_Max": "Largest upload packet",
    "Fwd_Packet_Length_Min": "Smallest upload packet",
    "Fwd_Packet_Length_Mean": "Avg upload packet size",
    "Fwd_Packet_Length_Std": "Upload packet size spread",
    "Bwd_Packet_Length_Max": "Largest download packet",
    "Bwd_Packet_Length_Min": "Smallest download packet",
    "Bwd_Packet_Length_Mean": "Avg download packet size",
    "Bwd_Packet_Length_Std": "Download packet size spread",
    "Flow_Bytes_s": "Bytes per second",
    "Flow_Packets_s": "Packets per second",
    "Flow_IAT_Mean": "Avg gap between packets",
    "Flow_IAT_Std": "Packet timing jitter",
    "Flow_IAT_Max": "Longest packet gap",
    "Flow_IAT_Min": "Shortest packet gap",
    "Fwd_IAT_Total": "Total upload gap time",
    "Bwd_IAT_Total": "Total download gap time",
    "Fwd_Header_Length": "Upload header bytes",
    "Bwd_Header_Length": "Download header bytes",
    "Fwd_Packets_s": "Upload packets per second",
    "Bwd_Packets_s": "Download packets per second",
    "Packet_Length_Variance": "Packet size spread",
    "FIN_Flag_Count": "TCP close (FIN) flags",
    "SYN_Flag_Count": "TCP start (SYN) flags",
    "RST_Flag_Count": "TCP reset (RST) flags",
    "PSH_Flag_Count": "TCP push (PSH) flags",
    "ACK_Flag_Count": "TCP ack (ACK) flags",
    "URG_Flag_Count": "TCP urgent (URG) flags",
    "Down_Up_Ratio": "Download/upload ratio",
    "Average_Packet_Size": "Avg packet size",
}


def _format_physical_value(feat, val):
    v = float(val)
    if feat == "Destination_Port" or "Flag_Count" in feat or "Total_Fwd_Packets" == feat or "Total_Backward_Packets" == feat:
        return f"{int(round(v))}"
    if abs(v) >= 1e6:
        return f"{v / 1e6:.2f}M"
    if abs(v) >= 1e3:
        return f"{v:,.1f}"
    return f"{v:.2f}"


def compute_integrated_gradients(deep_clf, x_scaled_1d, target_class_idx, steps=64):
    """
    Exact Integrated Gradients on PyTorch DeepFlowGuardNet.
    Baseline x' is the zero vector in standardized feature space (dataset mean).
    """
    net = deep_clf.model
    net.eval()
    device = next(net.parameters()).device

    x = torch.tensor(x_scaled_1d, dtype=torch.float32, device=device).unsqueeze(0)
    baseline = torch.zeros_like(x)

    alphas = torch.linspace(0.0, 1.0, steps + 1, device=device).view(-1, 1)
    interpolated = baseline + alphas * (x - baseline)  # (steps+1, D)
    interpolated.requires_grad_(True)

    logits = net(interpolated)
    probs = F.softmax(logits, dim=1)
    target_probs = probs[:, target_class_idx]

    grads = torch.autograd.grad(target_probs.sum(), interpolated)[0]  # (steps+1, D)
    # Exact trapezoidal rule: mean of (g_k + g_{k+1}) / 2
    avg_grads = (0.5 * (grads[:-1] + grads[1:])).mean(dim=0)
    ig = ((x.squeeze(0) - baseline.squeeze(0)) * avg_grads).detach().cpu().numpy()

    prob_input = float(target_probs[-1].item())
    prob_base = float(target_probs[0].item())
    completeness_delta = abs(float(np.sum(ig)) - (prob_input - prob_base))

    # Extract live SE-Attention gate activations for this flow
    with torch.no_grad():
        x_conv = x.unsqueeze(1)
        h = torch.relu(net.bn1(net.conv1(x_conv)))
        h = torch.relu(net.bn2(net.conv2(h)))
        h_pool = net.pool(h).squeeze(-1)  # (1, 64)
        se_gates = net.attention.sigmoid(
            net.attention.fc2(net.attention.relu(net.attention.fc1(h_pool)))
        ).squeeze(0).cpu().numpy()

    top_channels = np.argsort(se_gates)[::-1][:8]
    se_summary = {
        "mean_gate": round(float(np.mean(se_gates)), 4),
        "max_gate": round(float(np.max(se_gates)), 4),
        "min_gate": round(float(np.min(se_gates)), 4),
        "active_channels_gt_05": int(np.sum(se_gates > 0.5)),
        "total_channels": int(len(se_gates)),
        "top_channels": [
            {"channel": int(c), "weight": round(float(se_gates[c]), 4)}
            for c in top_channels
        ],
    }

    return {
        "method": "Integrated Gradients (PyTorch Autograd, m=32)",
        "attributions": ig,
        "base_value": round(prob_base, 4),
        "predicted_prob": round(prob_input, 4),
        "completeness_error": round(completeness_delta, 5),
        "se_attention": se_summary,
    }


def compute_xgboost_treeshap(xgb_clf, x_scaled_1d, target_class_idx):
    """
    Exact Lundberg TreeSHAP via XGBoost C++ pred_contribs.
    """
    booster = xgb_clf.get_booster()
    dmat = xgb.DMatrix(np.asarray(x_scaled_1d, dtype=np.float32).reshape(1, -1))
    contribs = booster.predict(dmat, pred_contribs=True)
    # Shape: (1, num_classes, D+1) for multiclass
    if contribs.ndim == 3:
        class_contribs = contribs[0, target_class_idx, :]
    else:
        class_contribs = contribs[0, :]
    shap_vals = class_contribs[:-1]
    base_val = float(class_contribs[-1])
    return {
        "method": "Exact TreeSHAP (XGBoost C++ pred_contribs)",
        "attributions": shap_vals,
        "base_value": round(base_val, 4),
    }


def compute_lightgbm_treeshap(lgbm_clf, x_scaled_1d, target_class_idx):
    """
    Exact TreeSHAP via LightGBM pred_contrib=True.
    """
    x_2d = np.asarray(x_scaled_1d, dtype=np.float32).reshape(1, -1)
    n_feats = x_2d.shape[1]
    contribs = lgbm_clf.predict(x_2d, pred_contrib=True)
    contribs = np.asarray(contribs)
    # Multiclass returns shape (1, num_classes * (n_feats + 1))
    if contribs.ndim == 2 and contribs.shape[1] > (n_feats + 1):
        stride = n_feats + 1
        start = target_class_idx * stride
        class_contribs = contribs[0, start:start + stride]
    else:
        class_contribs = contribs[0, :]
    shap_vals = class_contribs[:-1]
    base_val = float(class_contribs[-1])
    return {
        "method": "Exact TreeSHAP (LightGBM pred_contrib)",
        "attributions": shap_vals,
        "base_value": round(base_val, 4),
    }


def compute_counterfactual(
    deep_clf,
    x_scaled_1d,
    scaler,
    feature_names,
    label_encoder,
    current_class_idx,
    target_class_name="BENIGN",
    max_steps=120,
    lr=0.12,
    l1_lambda=0.06,
):
    """
    Gradient-based Counterfactual Explanation (Wachter et al.) on DeepFlowGuardNet.
    Finds the minimal feature changes required to flip a detected threat into BENIGN
    (or, if already BENIGN, finds the closest boundary that would trigger an alert).
    """
    net = deep_clf.model
    net.eval()
    device = next(net.parameters()).device

    classes = list(label_encoder.classes_)
    benign_idx = classes.index(target_class_name) if target_class_name in classes else 0

    x_orig = torch.tensor(x_scaled_1d, dtype=torch.float32, device=device).unsqueeze(0)
    x_cf = x_orig.clone().detach().requires_grad_(True)
    optimizer = torch.optim.Adam([x_cf], lr=lr)

    is_currently_benign = (current_class_idx == benign_idx)
    desired_class_idx = benign_idx

    # If currently benign, target the highest-probability non-benign class to explain safety margin
    with torch.no_grad():
        init_probs = F.softmax(net(x_orig), dim=1).squeeze(0).cpu().numpy()
        if is_currently_benign:
            non_benign = [(i, float(init_probs[i])) for i in range(len(classes)) if i != benign_idx]
            desired_class_idx = max(non_benign, key=lambda t: t[1])[0]

    target_t = torch.tensor([desired_class_idx], dtype=torch.long, device=device)

    flipped = False
    final_prob = float(init_probs[desired_class_idx])
    steps_taken = 0

    for step in range(1, max_steps + 1):
        optimizer.zero_grad()
        logits = net(x_cf)
        probs = F.softmax(logits, dim=1)
        pred_cls = int(torch.argmax(probs, dim=1).item())
        p_target = float(probs[0, desired_class_idx].item())

        if pred_cls == desired_class_idx and p_target >= 0.72:
            flipped = True
            final_prob = p_target
            steps_taken = step
            break

        ce_loss = F.cross_entropy(logits, target_t)
        l1_dist = torch.mean(torch.abs(x_cf - x_orig))
        loss = ce_loss + l1_lambda * l1_dist
        loss.backward()
        optimizer.step()
        steps_taken = step
        final_prob = p_target

    x_orig_np = x_orig.detach().cpu().numpy()
    x_cf_np = x_cf.detach().cpu().numpy()

    orig_phys = scaler.inverse_transform(x_orig_np)[0]
    cf_phys = scaler.inverse_transform(x_cf_np)[0]
    # Non-negative physical constraints for reporting clarity
    cf_phys = np.maximum(cf_phys, 0.0)

    scaled_deltas = np.abs(x_cf_np[0] - x_orig_np[0])
    top_idx = np.argsort(scaled_deltas)[::-1]

    changes = []
    for j in top_idx:
        if scaled_deltas[j] < 0.08:
            continue
        feat = feature_names[j]
        orig_v = float(orig_phys[j])
        cf_v = float(cf_phys[j])
        orig_fmt = _format_physical_value(feat, orig_v)
        cf_fmt = _format_physical_value(feat, cf_v)
        if orig_fmt == cf_fmt:
            continue
        diff = cf_v - orig_v
        direction = "decrease" if diff < 0 else "increase"
        pct = ((cf_v - orig_v) / max(abs(orig_v), 1e-3)) * 100.0
        changes.append({
            "feature": feat,
            "description": FEATURE_DESCRIPTIONS.get(feat, feat),
            "original_value": orig_fmt,
            "counterfactual_value": cf_fmt,
            "direction": direction,
            "delta_zscore": round(float(x_cf_np[0, j] - x_orig_np[0, j]), 2),
            "relative_change_pct": round(float(np.clip(pct, -999.0, 999.0)), 1),
        })
        if len(changes) >= 4:
            break

    return {
        "achieved": flipped,
        "from_class": classes[current_class_idx],
        "to_class": classes[desired_class_idx],
        "target_confidence_pct": round(final_prob * 100.0, 1),
        "optimization_steps": steps_taken,
        "l1_distance_zscore": round(float(np.mean(scaled_deltas)), 3),
        "is_safety_margin_probe": is_currently_benign,
        "minimal_changes": changes,
    }


def explain_flow(
    flow_raw_dict,
    x_scaled_1d,
    scaler,
    label_encoder,
    feature_names,
    models_dict,
    zero_day_detector=None,
    active_model_name="DeepFlowGuardNet (Self-Model)",
    predicted_class=None,
    top_k=8,
):
    """
    Master XAI orchestrator for a single network flow.
    Produces:
      1. Primary real attribution vector (Integrated Gradients for DeepFlowGuardNet or Exact TreeSHAP for XGBoost/LightGBM)
      2. Cross-model TreeSHAP validation (XGBoost exact Shapley values alongside DeepFlowGuardNet IG)
      3. Live SE-Attention channel activations from DeepFlowGuardNet
      4. Gradient-based Counterfactual Explanation in real physical units
      5. Unsupervised Zero-Day Autoencoder + Isolation Forest breakdown
    """
    classes = list(label_encoder.classes_)
    x_1d = np.asarray(x_scaled_1d, dtype=np.float32)

    deep_clf = models_dict.get("DeepFlowGuardNet (Self-Model)")
    xgb_clf = models_dict.get("XGBoost")
    lgbm_clf = models_dict.get("LightGBM")

    if predicted_class and predicted_class in classes:
        target_idx = classes.index(predicted_class)
    elif deep_clf is not None:
        target_idx = int(deep_clf.predict(x_1d.reshape(1, -1))[0])
        predicted_class = classes[target_idx]
    else:
        target_idx = 0
        predicted_class = classes[0]

    # 1. Compute Integrated Gradients + SE Attention on DeepFlowGuardNet
    ig_result = None
    if deep_clf is not None:
        ig_result = compute_integrated_gradients(deep_clf, x_1d, target_idx, steps=64)

    # 2. Compute Exact TreeSHAP on XGBoost (and/or LightGBM)
    shap_result = None
    if active_model_name == "LightGBM" and lgbm_clf is not None:
        shap_result = compute_lightgbm_treeshap(lgbm_clf, x_1d, target_idx)
    elif xgb_clf is not None:
        shap_result = compute_xgboost_treeshap(xgb_clf, x_1d, target_idx)
    elif lgbm_clf is not None:
        shap_result = compute_lightgbm_treeshap(lgbm_clf, x_1d, target_idx)

    # Pick primary attribution source aligned with selected model
    if active_model_name in ("XGBoost", "LightGBM") and shap_result is not None:
        primary_raw = shap_result["attributions"]
        primary_method = shap_result["method"]
        base_value = shap_result["base_value"]
    elif ig_result is not None:
        primary_raw = ig_result["attributions"]
        primary_method = ig_result["method"]
        base_value = ig_result["base_value"]
    elif shap_result is not None:
        primary_raw = shap_result["attributions"]
        primary_method = shap_result["method"]
        base_value = shap_result["base_value"]
    else:
        primary_raw = np.zeros(len(feature_names))
        primary_method = "Unavailable"
        base_value = 0.0

    abs_sum = float(np.sum(np.abs(primary_raw))) + 1e-9
    order = np.argsort(np.abs(primary_raw))[::-1][:top_k]

    shap_vals_aux = shap_result["attributions"] if shap_result is not None else None
    ig_vals_aux = ig_result["attributions"] if ig_result is not None else None

    attributions_list = []
    for idx in order:
        feat = feature_names[idx]
        raw_val = flow_raw_dict.get(feat, 0.0)
        score = float(primary_raw[idx])
        norm_weight = abs(score) / abs_sum
        impact = "positive" if score >= 0 else "negative"
        item = {
            "feature": feat,
            "val": _format_physical_value(feat, raw_val),
            "raw_score": round(score, 5),
            "weight": round(norm_weight, 4),
            "impact": impact,
            "note": FEATURE_DESCRIPTIONS.get(feat, feat),
        }
        if shap_vals_aux is not None:
            item["treeshap_value"] = round(float(shap_vals_aux[idx]), 4)
        if ig_vals_aux is not None:
            item["ig_value"] = round(float(ig_vals_aux[idx]), 5)
        attributions_list.append(item)

    # Also build dedicated top-6 Exact TreeSHAP list for side-by-side XAI comparison
    treeshap_list = []
    if shap_vals_aux is not None:
        s_abs_sum = float(np.sum(np.abs(shap_vals_aux))) + 1e-9
        s_order = np.argsort(np.abs(shap_vals_aux))[::-1][:6]
        for idx in s_order:
            feat = feature_names[idx]
            s_val = float(shap_vals_aux[idx])
            if abs(s_val) < 1e-6:
                continue
            treeshap_list.append({
                "feature": feat,
                "val": _format_physical_value(feat, flow_raw_dict.get(feat, 0.0)),
                "shap_value": round(s_val, 4),
                "weight": round(abs(s_val) / s_abs_sum, 4),
                "impact": "positive" if s_val >= 0 else "negative",
                "note": FEATURE_DESCRIPTIONS.get(feat, feat),
            })

    # 3. Counterfactual explanation
    counterfactual = None
    if deep_clf is not None:
        counterfactual = compute_counterfactual(
            deep_clf=deep_clf,
            x_scaled_1d=x_1d,
            scaler=scaler,
            feature_names=feature_names,
            label_encoder=label_encoder,
            current_class_idx=target_idx,
        )

    # 4. Unsupervised Zero-Day anomaly breakdown
    anomaly_info = None
    if zero_day_detector is not None:
        anom = zero_day_detector.score_batch(x_1d.reshape(1, -1), feature_names=feature_names)
        anomaly_info = {
            "hybrid_anomaly_score": round(float(anom["hybrid_score"][0]), 1),
            "autoencoder_score": round(float(anom["ae_score"][0]), 1),
            "autoencoder_mse": round(float(anom["ae_mse"][0]), 5),
            "iforest_score": round(float(anom["iforest_score"][0]), 1),
            "is_anomaly": bool(anom["is_anomaly"][0]),
            "is_zero_day_suspect": bool(anom["is_anomaly"][0] and predicted_class == "BENIGN"),
            "top_reconstruction_residuals": anom["top_anomaly_features"][0],
        }

    return {
        "primary_method": primary_method,
        "secondary_method": (
            shap_result["method"] if primary_method.startswith("Integrated") and shap_result else
            (ig_result["method"] if ig_result else None)
        ),
        "predicted_class": predicted_class,
        "base_value": base_value,
        "completeness_error": ig_result["completeness_error"] if ig_result else None,
        "feature_attributions": attributions_list,
        "treeshap_attributions": treeshap_list,
        "se_attention": ig_result["se_attention"] if ig_result else None,
        "counterfactual": counterfactual,
        "zero_day_anomaly": anomaly_info,
    }
