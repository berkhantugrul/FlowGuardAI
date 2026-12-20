"""
Agentic AI + RAG Cyber Decision Support Engine
Supports:
1. Local Open-Source LLMs via Ollama (Llama 3, Qwen 2.5, Mistral, Gemma, etc.)
2. Google Gemini REST API (when API key is configured)
3. Local RAG-Grounded Autonomous Synthesis (100% offline fallback backed by real XAI + Zero-Day telemetry)

Provides:
- Single-flow Threat Dossier with Real XAI (Integrated Gradients, TreeSHAP, Counterfactual) & RAG citations
- Dataset / Campaign-Level Executive AI Synthesis across uploaded CSV / PCAP captures
- Interactive SOC AI Analyst Q&A Chat with live dataset context and RAG retrieval
"""

import os
import re
import time
import json
import requests
from llm.rag_kb import get_rag_retriever

DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"
DEFAULT_GEMINI_MODELS = (
    "gemini-3.5-flash-lite",
    "gemini-2.5-flash-lite",
    "gemini-2.5-flash",
    "gemini-2.0-flash-lite",
    "gemini-2.0-flash",
)
GEMINI_CONNECT_TIMEOUT = 8
GEMINI_READ_TIMEOUT = 45
GEMINI_TEST_READ_TIMEOUT = 15
GEMINI_FALLBACK_READ_TIMEOUT = 20
GEMINI_REQUEST_TIMEOUT = (GEMINI_CONNECT_TIMEOUT, GEMINI_READ_TIMEOUT)
GEMINI_TEST_TIMEOUT = (GEMINI_CONNECT_TIMEOUT, GEMINI_TEST_READ_TIMEOUT)
_WORKING_GEMINI_MODEL = None
_DISCOVERED_MODELS_CACHE = {}
_GEMINI_EXCLUDE_TOKENS = (
    "embedding",
    "aqa",
    "vision",
    "tts",
    "image",
    "deep-research",
    "robotics",
    "computer-use",
    "thinking",
)
_UNSET = object()

FALLBACK_TEMPLATES = {
    'DDoS-SYN_Flood': {
        'severity': 'CRITICAL',
        'risk_score': 9.4,
        'threat_category': 'Network Flood (TCP SYN)',
        'cve_mitre': 'MITRE T1498.001 — SYN Flood',
        'summary': 'High-rate TCP SYN burst targeting port {port} with almost no completed handshakes, aimed at filling the server connection queue.',
        'behavioral_evidence': (
            "• Packet rate: {flow_pkts_s:.1f} pkts/s (duration: {duration_ms:.1f} ms)\n"
            "• Traffic ratio: {fwd_pkts} sent vs {bwd_pkts} replies\n"
            "• Flags: {syn_flags} SYN, {ack_flags} ACK"
        ),
        'impact': 'Fills the OS pending-connection queue and blocks legitimate users from connecting.',
        'remediation_steps': [
            "Enable TCP SYN cookies: `sysctl -w net.ipv4.tcp_syncookies=1`",
            "Rate-limit SYN packets on port {port}: `nft add rule inet filter input tcp dport {port} tcp flags syn meter syn_lim {{ ip saddr limit rate 20/second }} accept`",
            "Lower half-open retry count: `sysctl -w net.ipv4.tcp_synack_retries=2`"
        ]
    },
    'DDoS-HTTP_Flood': {
        'severity': 'CRITICAL',
        'risk_score': 9.1,
        'threat_category': 'Web Request Flood (HTTP/HTTPS)',
        'cve_mitre': 'MITRE T1499.003 — HTTP Flood',
        'summary': 'Rapid burst of HTTP/HTTPS requests on port {port} designed to exhaust web workers or database connections.',
        'behavioral_evidence': (
            "• Throughput: {flow_bytes_s:.1f} B/s ({flow_pkts_s:.1f} pkts/s) on port {port}\n"
            "• Push flags (PSH): {psh_flags} | Avg request packet: {fwd_len_mean:.1f} bytes"
        ),
        'impact': 'Saturates web server workers and database pools, causing timeouts or 502/504 errors.',
        'remediation_steps': [
            "Add per-IP rate limiting in Nginx: `limit_req_zone $binary_remote_addr zone=api_limit:10m rate=15r/s;`",
            "Cap concurrent connections per IP on port {port}: `nft add rule inet filter input tcp dport {port} ct state new meter conn_lim {{ ip saddr ct count over 30 }} drop`",
            "Limit concurrent HTTP/2 streams at the reverse proxy."
        ]
    },
    'Web_Attack-SQLi': {
        'severity': 'HIGH',
        'risk_score': 8.7,
        'threat_category': 'Web Injection (SQLi)',
        'cve_mitre': 'OWASP A03 / MITRE T1190 — SQL Injection',
        'summary': 'Encrypted web flow shows unusually large, variable request packets and uneven replies—a common traffic pattern for SQL injection queries.',
        'behavioral_evidence': (
            "• Avg forward packet: {fwd_len_mean:.1f} bytes (variance: {pkt_var:.1f})\n"
            "• Push flags (PSH): {psh_flags} on port {port}"
        ),
        'impact': 'Risks unauthorized database reads/writes, login bypass, or data leakage.',
        'remediation_steps': [
            "Use parameterized queries / prepared statements instead of string concatenation.",
            "Enable SQL injection filtering on your reverse proxy or WAF.",
            "Restrict database account privileges and review query logs."
        ]
    },
    'Web_Attack-BruteForce': {
        'severity': 'HIGH',
        'risk_score': 7.9,
        'threat_category': 'Automated Login Guessing (Brute Force)',
        'cve_mitre': 'MITRE T1110 — Brute Force',
        'summary': 'Repetitive, evenly timed connections with nearly identical packet sizes on port {port}, typical of an automated password-guessing script.',
        'behavioral_evidence': (
            "• Repetitive timing: mean packet gap {iat_mean:.2f} ms\n"
            "• Uniform request size: {fwd_len_mean:.1f} bytes across {fwd_pkts} sent packets (port {port})"
        ),
        'impact': 'Account takeover risk and extra load on login endpoints.',
        'remediation_steps': [
            "Throttle failed logins per IP (e.g., block after 5 failures in 3 minutes via Fail2ban or Redis).",
            "Require multi-factor authentication (MFA) on login routes.",
            "Add progressive backoff after repeated failed attempts."
        ]
    },
    'PortScan': {
        'severity': 'MEDIUM',
        'risk_score': 5.8,
        'threat_category': 'Port Scanning / Service Discovery',
        'cve_mitre': 'MITRE T1046 — Service Discovery',
        'summary': 'Very short, tiny TCP probes hitting port {port} to check whether a service is open.',
        'behavioral_evidence': (
            "• Short probe: {duration_ms:.2f} ms ({fwd_pkts} sent, {bwd_pkts} replies)\n"
            "• Header-only packet size: ~{fwd_len_mean:.1f} bytes targeting port {port}"
        ),
        'impact': 'Maps open ports and exposed services for follow-up attacks.',
        'remediation_steps': [
            "Drop traffic to unused ports by default instead of replying with TCP RST.",
            "Keep admin ports behind a VPN or firewall allowlist.",
            "Auto-block rapid multi-port scanners with firewall rate limits."
        ]
    },
    'ZERO_DAY_SUSPECT': {
        'severity': 'HIGH',
        'risk_score': 8.4,
        'threat_category': 'Unknown Pattern (Unsupervised Anomaly)',
        'cve_mitre': 'Unseen Pattern — Anomaly Escalation',
        'summary': 'Supervised models labeled this flow normal, but the Autoencoder and Isolation Forest detected a strong deviation from normal traffic.',
        'behavioral_evidence': (
            "• Port {port} | Duration {duration_ms:.1f} ms | Down/Up ratio {down_up_ratio:.2f}\n"
            "• Rate: {flow_pkts_s:.1f} pkts/s | Bandwidth: {flow_bytes_s:.1f} B/s"
        ),
        'impact': 'May indicate a novel attack, slow connection-holding flood, or abnormal data upload not seen in training.',
        'remediation_steps': [
            "Limit concurrent connections per IP on port {port}: `nft add rule inet filter input tcp dport {port} ct state new meter zd_lim {{ ip saddr ct count over 15 }} drop`",
            "Enforce tight server request timeouts (e.g., 10s) to stop slow-drip sockets.",
            "Review the flow manually and add its verified label to future training data."
        ]
    },
    'BENIGN': {
        'severity': 'INFO / SAFE',
        'risk_score': 0.5,
        'threat_category': 'Normal Traffic',
        'cve_mitre': 'N/A — Benign',
        'summary': 'Normal bidirectional connection with balanced packet sizes, standard timing, and clean TCP flags.',
        'behavioral_evidence': (
            "• Down/Up ratio: {down_up_ratio:.2f} | Avg packet size: {avg_pkt_size:.1f} bytes\n"
            "• Mean packet gap: {iat_mean:.2f} ms | ACK flags: {ack_flags}"
        ),
        'impact': 'No threat detected; traffic matches normal baseline behavior.',
        'remediation_steps': [
            "No action needed."
        ]
    }
}

FALLBACK_TEMPLATES_TR = {
    'DDoS-SYN_Flood': {
        'severity': 'CRITICAL',
        'risk_score': 9.4,
        'threat_category': 'Ağ Taşkını (TCP SYN)',
        'cve_mitre': 'MITRE T1498.001 — SYN Taşkını',
        'summary': 'Port {port} üzerinde el sıkışması tamamlanmayan çok yüksek hızlı TCP SYN paketleri tespit edildi; amaç sunucunun bağlantı kuyruğunu doldurmaktır.',
        'behavioral_evidence': (
            "• Paket hızı: {flow_pkts_s:.1f} paket/sn (süre: {duration_ms:.1f} ms)\n"
            "• Trafik dengesi: {fwd_pkts} giden / {bwd_pkts} yanıt\n"
            "• Bayraklar: {syn_flags} SYN, {ack_flags} ACK"
        ),
        'impact': 'İşletim sisteminin bekleyen bağlantı kuyruğunu doldurarak normal kullanıcıların bağlanmasını engeller.',
        'remediation_steps': [
            "TCP SYN çerezlerini etkinleştirin: `sysctl -w net.ipv4.tcp_syncookies=1`",
            "Port {port} için SYN hız limiti ekleyin: `nft add rule inet filter input tcp dport {port} tcp flags syn meter syn_lim {{ ip saddr limit rate 20/second }} accept`",
            "Yarı açık bağlantı tekrar sayısını azaltın: `sysctl -w net.ipv4.tcp_synack_retries=2`"
        ]
    },
    'DDoS-HTTP_Flood': {
        'severity': 'CRITICAL',
        'risk_score': 9.1,
        'threat_category': 'Web İstek Taşkını (HTTP/HTTPS)',
        'cve_mitre': 'MITRE T1499.003 — HTTP Taşkını',
        'summary': 'Port {port} üzerinden web sunucusunu veya veritabanı bağlantılarını tüketmeye yönelik çok hızlı HTTP/HTTPS istek artışı görüldü.',
        'behavioral_evidence': (
            "• Veri hızı: {flow_bytes_s:.1f} B/sn ({flow_pkts_s:.1f} paket/sn) — Port {port}\n"
            "• PSH bayrağı: {psh_flags} | Ort. istek paketi: {fwd_len_mean:.1f} bayt"
        ),
        'impact': 'Web işçilerini ve veritabanı havuzlarını doldurarak zaman aşımı veya 502/504 hatalarına yol açar.',
        'remediation_steps': [
            "Nginx üzerinde IP başına istek limiti ekleyin: `limit_req_zone $binary_remote_addr zone=api_limit:10m rate=15r/s;`",
            "Port {port} için IP başına eşzamanlı bağlantıyı sınırlayın: `nft add rule inet filter input tcp dport {port} ct state new meter conn_lim {{ ip saddr ct count over 30 }} drop`",
            "Ters vekil sunucuda eşzamanlı HTTP/2 akış sayısını sınırlayın."
        ]
    },
    'Web_Attack-SQLi': {
        'severity': 'HIGH',
        'risk_score': 8.7,
        'threat_category': 'Web Enjeksiyonu (SQLi)',
        'cve_mitre': 'OWASP A03 / MITRE T1190 — SQL Enjeksiyonu',
        'summary': 'Şifreli web akışında normalden büyük, değişken boyutlu istek paketleri ve dengesiz yanıtlar görüldü; bu desen SQL enjeksiyonu denemelerine özgüdür.',
        'behavioral_evidence': (
            "• Ort. giden paket: {fwd_len_mean:.1f} bayt (varyans: {pkt_var:.1f})\n"
            "• PSH bayrağı: {psh_flags} — Port {port}"
        ),
        'impact': 'Yetkisiz veritabanı okuma/yazma, giriş atlatma veya veri sızıntısı riski oluşturur.',
        'remediation_steps': [
            "SQL sorgularında metin birleştirme yerine parametreli sorgular (prepared statements) kullanın.",
            "Ters vekil sunucu veya WAF üzerinde SQL enjeksiyonu filtrelemesini etkinleştirin.",
            "Veritabanı kullanıcı yetkilerini kısıtlayın ve sorgu günlüklerini inceleyin."
        ]
    },
    'Web_Attack-BruteForce': {
        'severity': 'HIGH',
        'risk_score': 7.9,
        'threat_category': 'Otomatik Parola Denemesi (Brute Force)',
        'cve_mitre': 'MITRE T1110 — Kaba Kuvvet',
        'summary': 'Port {port} üzerinde sabit aralıklarla tekrarlanan ve neredeyse aynı boyuttaki paketler, otomatik parola deneme betiğine işaret ediyor.',
        'behavioral_evidence': (
            "• Düzenli zamanlama: ortalama paket aralığı {iat_mean:.2f} ms\n"
            "• Tekdüze istek boyutu: {fwd_pkts} giden pakette ort. {fwd_len_mean:.1f} bayt (Port {port})"
        ),
        'impact': 'Hesap ele geçirme riski ve giriş servisinde gereksiz yük oluşturur.',
        'remediation_steps': [
            "Başarısız girişleri IP başına sınırlayın (örn. Fail2ban veya Redis ile 3 dakikada 5 hata sonrası engel).",
            "Giriş sayfalarında çok faktörlü doğrulama (MFA) zorunlu kılın.",
            "Art arda hatalı denemelerde bekleme süresini kademeli artırın."
        ]
    },
    'PortScan': {
        'severity': 'MEDIUM',
        'risk_score': 5.8,
        'threat_category': 'Port Taraması / Servis Keşfi',
        'cve_mitre': 'MITRE T1046 — Servis Keşfi',
        'summary': 'Port {port} üzerinde bir servisin açık olup olmadığını yoklayan çok kısa ve küçük TCP paketleri tespit edildi.',
        'behavioral_evidence': (
            "• Kısa yoklama: {duration_ms:.2f} ms ({fwd_pkts} giden, {bwd_pkts} yanıt)\n"
            "• Yalnızca başlık boyutunda paket: ~{fwd_len_mean:.1f} bayt (Port {port})"
        ),
        'impact': 'Sonraki saldırılar için açık portların ve çalışan servislerin haritalanmasını sağlar.',
        'remediation_steps': [
            "Kullanılmayan portlara gelen trafiği TCP RST yanıtı vermek yerine varsayılan olarak düşürün.",
            "Yönetim portlarını VPN veya güvenlik duvarı izin listesi arkasında tutun.",
            "Hızlı çoklu-port tarayıcılarını güvenlik duvarı hız sınırlarıyla otomatik engelleyin."
        ]
    },
    'ZERO_DAY_SUSPECT': {
        'severity': 'HIGH',
        'risk_score': 8.4,
        'threat_category': 'Bilinmeyen Örüntü (Denetimsiz Anomali)',
        'cve_mitre': 'Görülmemiş Örüntü — Anomali Uyarısı',
        'summary': 'Denetimli modeller bu akışı normal etiketledi ancak Autoencoder ve Isolation Forest normal trafikten güçlü bir sapma saptadı.',
        'behavioral_evidence': (
            "• Port {port} | Süre {duration_ms:.1f} ms | İndirme/Yükleme oranı {down_up_ratio:.2f}\n"
            "• Hız: {flow_pkts_s:.1f} paket/sn | Bant genişliği: {flow_bytes_s:.1f} B/sn"
        ),
        'impact': 'Eğitim verisinde bulunmayan yeni bir saldırı, yavaş bağlantı tüketme veya olağandışı veri yükleme olabilir.',
        'remediation_steps': [
            "Port {port} için IP başına eşzamanlı bağlantıları sınırlayın: `nft add rule inet filter input tcp dport {port} ct state new meter zd_lim {{ ip saddr ct count over 15 }} drop`",
            "Yavaş bağlantı tutma saldırılarını kesmek için kısa sunucu zaman aşımı (örn. 10 sn) uygulayın.",
            "Akışı elle inceleyip doğrulanan etiketi gelecek model eğitimine ekleyin."
        ]
    },
    'BENIGN': {
        'severity': 'INFO / SAFE',
        'risk_score': 0.5,
        'threat_category': 'Normal Trafik',
        'cve_mitre': 'Yok — Normal',
        'summary': 'Dengeli paket boyutları, olağan zamanlama ve temiz TCP bayraklarıyla standart çift yönlü bağlantı.',
        'behavioral_evidence': (
            "• İndirme/Yükleme oranı: {down_up_ratio:.2f} | Ort. paket boyutu: {avg_pkt_size:.1f} bayt\n"
            "• Ort. paket aralığı: {iat_mean:.2f} ms | ACK bayrağı: {ack_flags}"
        ),
        'impact': 'Tehdit saptanmadı; trafik normal davranış profiliyle uyumlu.',
        'remediation_steps': [
            "Ek işlem gerekmiyor."
        ]
    }
}


def _local_source_label(lang="en"):
    return "Çevrimdışı mod" if (lang or "en").strip().lower() == "tr" else "Offline mode"


def detect_llm_providers(ollama_url="http://127.0.0.1:11434"):
    """
    Probe available open-source local Ollama daemon and cloud Gemini configuration.
    """
    rag = get_rag_retriever()
    clean_url = (ollama_url or "http://127.0.0.1:11434").strip() or "http://127.0.0.1:11434"
    ollama_online = False
    ollama_models = []
    try:
        resp = requests.get(f"{clean_url.rstrip('/')}/api/tags", timeout=1.5)
        if resp.status_code == 200:
            ollama_online = True
            ollama_models = [m.get("name") for m in resp.json().get("models", []) if m.get("name")]
    except Exception:
        pass

    gemini_env = bool((os.environ.get("GEMINI_API_KEY") or "").strip())

    return {
        "ollama": {
            "online": ollama_online,
            "url": clean_url,
            "models": ollama_models,
            "recommended": ollama_models[0] if ollama_models else "qwen2.5:3b",
        },
        "gemini": {
            "env_configured": gemini_env,
            "default_model": DEFAULT_GEMINI_MODEL,
        },
        "rag_knowledge_base": {
            "status": "active",
            "documents_indexed": len(rag.docs),
            "engine": "TF-IDF Bi-Gram Cosine Vector Retriever (Local Open-Source)",
        },
    }


def query_ollama_api(prompt, model="qwen2.5:3b", ollama_url="http://127.0.0.1:11434", timeout=35):
    """
    Call local open-source Ollama REST API (/api/generate).
    """
    url = f"{ollama_url.rstrip('/')}/api/generate"
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.25, "num_predict": 900},
    }
    resp = requests.post(url, json=payload, timeout=timeout)
    resp.raise_for_status()
    data = resp.json()
    return data.get("response", "").strip()


def _format_gemini_error(exc):
    """
    Extract a clean, human-readable error message from a Gemini API failure.
    Never exposes API keys or truncates mid-URL.
    """
    if isinstance(exc, requests.HTTPError) and getattr(exc, "response", None) is not None:
        resp = exc.response
        status = getattr(resp, "status_code", None)
        reason = getattr(resp, "reason", "") or "HTTP Error"
        detail = None
        try:
            body = resp.json()
            if isinstance(body, dict):
                err_obj = body.get("error")
                if isinstance(err_obj, dict):
                    detail = err_obj.get("message") or err_obj.get("status")
                elif isinstance(err_obj, str):
                    detail = err_obj
        except Exception:
            detail = None

        if detail:
            clean = re.sub(r"https?://\S+", "", str(detail))
            clean = re.sub(r"key=[^&\s]+", "key=***", clean)
            clean = " ".join(clean.split()).strip(" .:-")
            if len(clean) > 140:
                clean = clean[:137].rstrip() + "..."
            return f"{status} {clean}" if status else clean

        if status == 401:
            return "401 Unauthorized (invalid API key)"
        if status == 403:
            return "403 API key invalid or permission denied"
        if status == 404:
            return "404 Model not found"
        if status == 429:
            return "429 Quota exceeded"
        return f"{status} {reason}".strip()

    if isinstance(exc, requests.Timeout):
        kind = "Connection timed out" if isinstance(exc, requests.ConnectTimeout) else "Request timed out"
        summary = getattr(exc, "gemini_timeout_summary", None)
        if summary:
            return f"{kind} ({summary})"
        model_info = getattr(exc, "gemini_model", None)
        elapsed = getattr(exc, "elapsed_seconds", None)
        details = []
        if model_info:
            details.append(str(model_info))
        if elapsed is not None:
            details.append(f"{elapsed:.1f}s")
        if details:
            return f"{kind} ({', '.join(details)})"
        return kind
    if isinstance(exc, requests.ConnectionError):
        return "Connection failed"

    raw = re.sub(r"\s*for url:\s*https?://\S+", "", str(exc), flags=re.IGNORECASE)
    raw = re.sub(r"https?://\S+", "", raw)
    raw = re.sub(r"key=[^&\s]+", "key=***", raw)
    raw = " ".join(raw.split()).strip(" .:-")
    if len(raw) > 140:
        raw = raw[:137].rstrip() + "..."
    return raw or "Unknown Gemini API error"


def _format_ollama_error(exc):
    """
    Format an Ollama request error concisely without raw mid-URL truncation.
    """
    if isinstance(exc, requests.Timeout):
        return "Request timed out"
    if isinstance(exc, requests.ConnectionError):
        return "Connection refused"
    if isinstance(exc, requests.HTTPError) and getattr(exc, "response", None) is not None:
        resp = exc.response
        status = getattr(resp, "status_code", None)
        try:
            body = resp.json()
            if isinstance(body, dict) and body.get("error"):
                clean = " ".join(str(body["error"]).split())
                if len(clean) > 120:
                    clean = clean[:117].rstrip() + "..."
                return f"{status} {clean}" if status else clean
        except Exception:
            pass
        return f"{status} {getattr(resp, 'reason', '') or 'HTTP Error'}".strip()
    raw = re.sub(r"\s*for url:\s*https?://\S+", "", str(exc), flags=re.IGNORECASE)
    raw = " ".join(raw.split()).strip()
    return (raw[:117].rstrip() + "...") if len(raw) > 120 else (raw or "Unknown error")


def _is_gemini_model_not_found(exc):
    if isinstance(exc, requests.HTTPError) and getattr(exc, "response", None) is not None:
        resp = exc.response
        if getattr(resp, "status_code", None) == 404:
            return True
        try:
            err_obj = (resp.json() or {}).get("error") or {}
            status_str = str(err_obj.get("status") or "").upper()
            msg_str = str(err_obj.get("message") or "").lower()
            if status_str == "NOT_FOUND" or "not found" in msg_str or "not supported for generatecontent" in msg_str:
                return True
        except Exception:
            pass
    low = str(exc).lower()
    return "404" in low or "not found" in low or "not_found" in low


def _is_gemini_auth_error(exc):
    if isinstance(exc, requests.HTTPError) and getattr(exc, "response", None) is not None:
        resp = exc.response
        status = getattr(resp, "status_code", None)
        if status in (401, 403):
            return True
        if status == 400:
            try:
                msg = str(((resp.json() or {}).get("error") or {}).get("message") or "").lower()
                if "api key" in msg or "api_key_invalid" in msg:
                    return True
            except Exception:
                pass
    return False


def _score_discovered_gemini_model(model_id):
    low = model_id.lower()
    is_flash = 0 if "flash" in low else 1
    is_lite = 0 if "lite" in low else 1
    is_preview = 1 if ("preview" in low or "exp" in low) else 0
    ver_match = re.search(r"gemini-(\d+(?:\.\d+)?)", low)
    ver = -float(ver_match.group(1)) if ver_match else 0.0
    return (is_flash, is_lite, is_preview, ver, low)


def _discover_gemini_models(api_key, force_refresh=False):
    """
    Dynamically query Google Gemini /v1beta/models to find active generateContent-capable models.
    Prefers fastest flash-lite models and excludes embedding/aqa/vision/tts/image/reasoning-only models.
    Caches discovered models per API key in _DISCOVERED_MODELS_CACHE.
    """
    if not force_refresh and api_key in _DISCOVERED_MODELS_CACHE:
        return list(_DISCOVERED_MODELS_CACHE[api_key])

    url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    data = resp.json() or {}
    discovered = []
    for entry in data.get("models", []):
        methods = entry.get("supportedGenerationMethods") or []
        if "generateContent" not in methods:
            continue
        raw_name = str(entry.get("name") or "").strip()
        model_id = raw_name.split("models/", 1)[-1] if raw_name.startswith("models/") else raw_name
        low = model_id.lower()
        if "gemini" not in low:
            continue
        if any(tok in low for tok in _GEMINI_EXCLUDE_TOKENS):
            continue
        discovered.append(model_id)

    discovered.sort(key=_score_discovered_gemini_model)
    if discovered:
        _DISCOVERED_MODELS_CACHE[api_key] = list(discovered)
    return discovered


def _supports_gemini_thinking_budget(model_id):
    low = (model_id or "").strip().lower()
    return low.startswith("gemini-2.5") or low.startswith("gemini-3")


def _gemini_thinking_ladder(model_id):
    """
    Return the ordered list of thinkingConfig dicts (or None to omit thinkingConfig)
    to try for a given Gemini model ID:
    - gemini-3*: thinkingLevel MINIMAL -> LOW -> thinkingBudget 0 -> omit
    - gemini-2.5*: thinkingBudget 0 -> omit
    - others: omit
    """
    low = (model_id or "").strip().lower()
    if low.startswith("gemini-3"):
        return [
            {"thinkingLevel": "MINIMAL"},
            {"thinkingLevel": "LOW"},
            {"thinkingBudget": 0},
            None,
        ]
    if low.startswith("gemini-2.5"):
        return [
            {"thinkingBudget": 0},
            None,
        ]
    return [None]


def _is_gemini_thinking_config_error(exc):
    if _is_gemini_model_not_found(exc):
        return False
    if isinstance(exc, requests.HTTPError) and getattr(exc, "response", None) is not None:
        resp = exc.response
        if getattr(resp, "status_code", None) == 400:
            msg = ""
            try:
                err_obj = (resp.json() or {}).get("error") or {}
                msg = str(err_obj.get("message") or "").lower()
            except Exception:
                msg = ""
            if not msg:
                msg = str(exc).lower()
            if any(
                tok in msg
                for tok in (
                    "thinkingconfig",
                    "thinking_config",
                    "thinkingbudget",
                    "thinking_budget",
                    "thinkinglevel",
                    "thinking_level",
                    "thinking mode",
                    "thinking",
                    "minimal",
                    "not supported",
                )
            ):
                return True
    return False


def _build_gemini_payload(
    prompt,
    model_id,
    max_output_tokens=1024,
    disable_thinking=True,
    thinking_config=_UNSET,
):
    gen_cfg = {"temperature": 0.25, "maxOutputTokens": max_output_tokens}
    if thinking_config is not _UNSET:
        if thinking_config is not None:
            gen_cfg["thinkingConfig"] = thinking_config
    elif disable_thinking:
        ladder = _gemini_thinking_ladder(model_id)
        if ladder and ladder[0] is not None:
            gen_cfg["thinkingConfig"] = ladder[0]
    return {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": gen_cfg,
    }


def _extract_gemini_text(res_data):
    candidates = (res_data or {}).get("candidates") or []
    if not candidates:
        return ""
    parts = (candidates[0].get("content") or {}).get("parts") or []
    non_thought = [
        p.get("text", "")
        for p in parts
        if isinstance(p, dict) and not p.get("thought") and p.get("text")
    ]
    if non_thought:
        return "".join(non_thought).strip()
    return "".join(p.get("text", "") for p in parts if isinstance(p, dict)).strip()


def query_gemini_api(
    prompt,
    api_key,
    timeout=GEMINI_REQUEST_TIMEOUT,
    max_output_tokens=1024,
    gemini_model=None,
):
    """
    Call Google Gemini REST API with model-aware thinkingConfig ladders:
    - gemini-3*: thinkingLevel MINIMAL -> LOW -> thinkingBudget 0 -> omit
    - gemini-2.5*: thinkingBudget 0 -> omit
    Uses per-key discovered model caching (_DISCOVERED_MODELS_CACHE), explicit gemini_model
    priority, ReadTimeout fallback retries (up to 2 fallback candidates), and dynamic
    /v1beta/models discovery when static model IDs return 404 / model-not-found.

    Returns (text, model_id_used).
    """
    global _WORKING_GEMINI_MODEL

    headers = {"Content-Type": "application/json"}

    requested_model = (gemini_model or "").strip()
    if requested_model.startswith("models/"):
        requested_model = requested_model.split("models/", 1)[-1]

    cached_live = list(_DISCOVERED_MODELS_CACHE.get(api_key) or [])
    candidates = []
    if cached_live:
        if requested_model and requested_model in cached_live:
            candidates.append(requested_model)
        elif _WORKING_GEMINI_MODEL and _WORKING_GEMINI_MODEL in cached_live:
            candidates.append(_WORKING_GEMINI_MODEL)
        for model_id in cached_live:
            if model_id not in candidates:
                candidates.append(model_id)
        for model_id in DEFAULT_GEMINI_MODELS:
            if model_id not in candidates:
                candidates.append(model_id)
    else:
        if requested_model:
            candidates.append(requested_model)
        elif _WORKING_GEMINI_MODEL:
            candidates.append(_WORKING_GEMINI_MODEL)
        for model_id in DEFAULT_GEMINI_MODELS:
            if model_id not in candidates:
                candidates.append(model_id)

    tried = set()
    last_err = None
    first_timeout_err = None
    timeout_notes = []
    saw_not_found = False
    max_timeout_attempts = 3  # 1 initial attempt + up to 2 fallback candidates on ReadTimeout

    def _effective_timeout(base_timeout, is_post_timeout_retry=False):
        if not is_post_timeout_retry:
            return base_timeout
        if isinstance(base_timeout, tuple) and len(base_timeout) == 2:
            return (base_timeout[0], min(base_timeout[1], GEMINI_FALLBACK_READ_TIMEOUT))
        if isinstance(base_timeout, (int, float)):
            return (GEMINI_CONNECT_TIMEOUT, min(base_timeout, GEMINI_FALLBACK_READ_TIMEOUT))
        return (GEMINI_CONNECT_TIMEOUT, GEMINI_FALLBACK_READ_TIMEOUT)

    def _attempt(model_id, req_timeout):
        global _WORKING_GEMINI_MODEL
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_id}:generateContent?key={api_key}"
        ladder = _gemini_thinking_ladder(model_id)
        t0 = time.perf_counter()
        response = None
        for idx, thinking_cfg in enumerate(ladder):
            payload = _build_gemini_payload(
                prompt,
                model_id,
                max_output_tokens=max_output_tokens,
                thinking_config=thinking_cfg,
            )
            try:
                response = requests.post(url, headers=headers, json=payload, timeout=req_timeout)
                response.raise_for_status()
                break
            except requests.HTTPError as http_err:
                has_next = idx + 1 < len(ladder)
                if thinking_cfg is not None and has_next and _is_gemini_thinking_config_error(http_err):
                    continue
                raise http_err
            except requests.Timeout as timeout_err:
                elapsed = time.perf_counter() - t0
                timeout_err.gemini_model = model_id
                timeout_err.elapsed_seconds = elapsed
                raise timeout_err

        text = _extract_gemini_text(response.json())
        _WORKING_GEMINI_MODEL = model_id
        return text, model_id

    for model_id in candidates:
        tried.add(model_id)
        req_timeout = _effective_timeout(timeout, is_post_timeout_retry=bool(timeout_notes))
        try:
            return _attempt(model_id, req_timeout)
        except Exception as e:
            last_err = e
            if model_id == _WORKING_GEMINI_MODEL and _is_gemini_model_not_found(e):
                _WORKING_GEMINI_MODEL = None
            if _is_gemini_auth_error(e):
                raise e
            if isinstance(e, requests.ConnectTimeout):
                # Host/network unreachable — retrying other models on the same host only stalls
                raise e
            if isinstance(e, requests.Timeout):
                elapsed = getattr(e, "elapsed_seconds", None)
                note = f"{model_id} {elapsed:.1f}s" if elapsed is not None else model_id
                timeout_notes.append(note)
                if first_timeout_err is None:
                    first_timeout_err = e
                # Allow up to 2 fallback candidates after a read timeout
                if len(timeout_notes) >= max_timeout_attempts:
                    e.gemini_timeout_summary = "; ".join(timeout_notes)
                    raise e
                continue
            if _is_gemini_model_not_found(e):
                saw_not_found = True
                if timeout_notes:
                    # Do not mask an earlier real timeout with a fallback model's 404 or trigger slow discovery
                    first_timeout_err.gemini_timeout_summary = "; ".join(timeout_notes)
                    raise first_timeout_err

    if first_timeout_err is not None and timeout_notes:
        first_timeout_err.gemini_timeout_summary = "; ".join(timeout_notes)
        raise first_timeout_err

    if saw_not_found:
        try:
            discovered = _discover_gemini_models(api_key)
        except Exception as disc_err:
            if _is_gemini_auth_error(disc_err):
                raise disc_err
            discovered = []

        retried = 0
        for model_id in discovered:
            if model_id in tried:
                continue
            if retried >= 3:
                break
            tried.add(model_id)
            retried += 1
            req_timeout = _effective_timeout(timeout, is_post_timeout_retry=bool(timeout_notes))
            try:
                return _attempt(model_id, req_timeout)
            except Exception as e:
                last_err = e
                if _is_gemini_auth_error(e):
                    raise e
                if isinstance(e, requests.ConnectTimeout):
                    raise e
                if isinstance(e, requests.Timeout):
                    elapsed = getattr(e, "elapsed_seconds", None)
                    note = f"{model_id} {elapsed:.1f}s" if elapsed is not None else model_id
                    timeout_notes.append(note)
                    if first_timeout_err is None:
                        first_timeout_err = e
                    if len(timeout_notes) >= max_timeout_attempts:
                        e.gemini_timeout_summary = "; ".join(timeout_notes)
                        raise e
                    continue

        if first_timeout_err is not None and timeout_notes:
            first_timeout_err.gemini_timeout_summary = "; ".join(timeout_notes)
            raise first_timeout_err

    raise last_err


def test_llm_connection(
    provider,
    api_key=None,
    ollama_url="http://127.0.0.1:11434",
    ollama_model="qwen2.5:3b",
    lang="tr",
    gemini_model=None,
):
    """
    Test connectivity for the selected LLM provider ('gemini', 'ollama', 'local', or 'auto').
    Used by POST /api/test-llm.
    """
    selected = (provider or "local").strip().lower()
    is_tr = (lang or "tr").strip().lower() == "tr"
    effective_key = (api_key or "").strip() or (os.environ.get("GEMINI_API_KEY") or "").strip() or None
    clean_url = (ollama_url or "http://127.0.0.1:11434").strip() or "http://127.0.0.1:11434"
    desired_model = (ollama_model or "qwen2.5:3b").strip() or "qwen2.5:3b"
    requested_gemini = (gemini_model or "").strip() or None

    if selected == "local":
        return {
            "ok": True,
            "provider": "local",
            "model": "Built-in RAG Engine",
            "latency_ms": 0,
            "message": (
                "Yerleşik çevrimdışı RAG motoru aktif (API anahtarı gerekmez)."
                if is_tr
                else "Built-in offline RAG engine is active (no API key required)."
            ),
        }

    if selected == "gemini":
        if not effective_key:
            return {
                "ok": False,
                "provider": "gemini",
                "model": None,
                "available_models": [],
                "latency_ms": 0,
                "message": (
                    "Google Gemini API anahtarı girilmedi."
                    if is_tr
                    else "Google Gemini API key is missing."
                ),
            }
        t0 = time.perf_counter()
        available_models = []
        try:
            available_models = _discover_gemini_models(effective_key) or []
        except Exception as disc_err:
            if _is_gemini_auth_error(disc_err):
                latency_ms = int(round((time.perf_counter() - t0) * 1000))
                err_msg = _format_gemini_error(disc_err)
                return {
                    "ok": False,
                    "provider": "gemini",
                    "model": None,
                    "available_models": [],
                    "latency_ms": latency_ms,
                    "message": (
                        f"Gemini bağlantısı başarısız: {err_msg}"
                        if is_tr
                        else f"Gemini connection failed: {err_msg}"
                    ),
                }
            available_models = []

        ping_model = requested_gemini
        if ping_model and ping_model.startswith("models/"):
            ping_model = ping_model.split("models/", 1)[-1]
        if available_models and (not ping_model or ping_model not in available_models):
            ping_model = available_models[0]

        try:
            res = query_gemini_api(
                "Reply with OK only.",
                effective_key,
                timeout=GEMINI_TEST_TIMEOUT,
                max_output_tokens=64,
                gemini_model=ping_model,
            )
            latency_ms = int(round((time.perf_counter() - t0) * 1000))
            if not available_models:
                available_models = list(_DISCOVERED_MODELS_CACHE.get(effective_key) or [])
            if isinstance(res, tuple):
                text, model_used = res
            else:
                text, model_used = res, ping_model or _WORKING_GEMINI_MODEL or DEFAULT_GEMINI_MODEL
            if text:
                return {
                    "ok": True,
                    "provider": "gemini",
                    "model": model_used,
                    "available_models": available_models[:10],
                    "latency_ms": latency_ms,
                    "message": (
                        f"Gemini aktif: {model_used} ({latency_ms} ms)"
                        if is_tr
                        else f"Gemini active: {model_used} ({latency_ms} ms)"
                    ),
                }
            return {
                "ok": False,
                "provider": "gemini",
                "model": model_used,
                "available_models": available_models[:10],
                "latency_ms": latency_ms,
                "message": (
                    "Gemini boş yanıt döndürdü."
                    if is_tr
                    else "Gemini returned an empty response."
                ),
            }
        except Exception as e:
            latency_ms = int(round((time.perf_counter() - t0) * 1000))
            if not available_models:
                available_models = list(_DISCOVERED_MODELS_CACHE.get(effective_key) or [])
            err_msg = _format_gemini_error(e)
            return {
                "ok": False,
                "provider": "gemini",
                "model": None,
                "available_models": available_models[:10],
                "latency_ms": latency_ms,
                "message": (
                    f"Gemini bağlantısı başarısız: {err_msg}"
                    if is_tr
                    else f"Gemini connection failed: {err_msg}"
                ),
            }

    if selected == "ollama":
        t0 = time.perf_counter()
        try:
            resp = requests.get(f"{clean_url.rstrip('/')}/api/tags", timeout=3.0)
            resp.raise_for_status()
            latency_ms = int(round((time.perf_counter() - t0) * 1000))
            models = [m.get("name") for m in (resp.json() or {}).get("models", []) if m.get("name")]
        except Exception as e:
            latency_ms = int(round((time.perf_counter() - t0) * 1000))
            err_msg = _format_ollama_error(e)
            return {
                "ok": False,
                "provider": "ollama",
                "model": desired_model,
                "installed_models": [],
                "latency_ms": latency_ms,
                "message": (
                    f"Ollama servisine ulaşılamadı ({clean_url}): {err_msg}. Kurulum için: ollama pull {desired_model}"
                    if is_tr
                    else f"Ollama daemon not reachable at {clean_url}: {err_msg}. Run: ollama pull {desired_model}"
                ),
            }

        if not models:
            return {
                "ok": False,
                "provider": "ollama",
                "model": desired_model,
                "installed_models": [],
                "latency_ms": latency_ms,
                "message": (
                    f"Ollama çalışıyor ancak yüklü model yok. Kurmak için: ollama pull {desired_model}"
                    if is_tr
                    else f"Ollama is online, but no models are installed. Run: ollama pull {desired_model}"
                ),
            }

        if desired_model in models:
            chosen = desired_model
            msg = (
                f"Ollama aktif: {chosen} ({latency_ms} ms)"
                if is_tr
                else f"Ollama active: {chosen} ({latency_ms} ms)"
            )
        elif f"{desired_model}:latest" in models:
            chosen = f"{desired_model}:latest"
            msg = (
                f"Ollama aktif: {chosen} ({latency_ms} ms)"
                if is_tr
                else f"Ollama active: {chosen} ({latency_ms} ms)"
            )
        else:
            chosen = models[0]
            msg = (
                f"Ollama aktif: {chosen} kullanılacak ('{desired_model}' yüklü değil, {latency_ms} ms)"
                if is_tr
                else f"Ollama active: using {chosen} ('{desired_model}' not installed, {latency_ms} ms)"
            )

        return {
            "ok": True,
            "provider": "ollama",
            "model": chosen,
            "installed_models": models,
            "latency_ms": latency_ms,
            "message": msg,
        }

    # Auto mode: check Gemini (if key present), else Ollama, else Local RAG Engine
    if effective_key:
        gem_res = test_llm_connection(
            "gemini", api_key=effective_key, lang=lang, gemini_model=requested_gemini
        )
        if gem_res["ok"]:
            return gem_res
    ol_res = test_llm_connection("ollama", ollama_url=clean_url, ollama_model=desired_model, lang=lang)
    if ol_res["ok"]:
        return ol_res
    return test_llm_connection("local", lang=lang)


def _invoke_llm_router(
    prompt,
    api_key=None,
    llm_provider="auto",
    ollama_model=None,
    ollama_url="http://127.0.0.1:11434",
    lang="en",
    gemini_model=None,
):
    """
    Unified LLM router with strict provider isolation:
    - "local": skip external/local LLMs immediately -> offline mode
    - "gemini": ONLY attempt Gemini; never probe or call Ollama; fallback strictly to offline mode
    - "ollama": ONLY attempt Ollama; never call Gemini; fallback strictly to offline mode
    - "auto": try Gemini (if key configured) -> else try Ollama (if online with models) -> offline mode

    Returns (text_or_None, source_label, is_live_llm, warning_or_None, effective_provider, selected_provider).
    """
    selected_provider = (llm_provider or "auto").strip().lower()
    if selected_provider not in ("auto", "gemini", "ollama", "local"):
        selected_provider = "auto"

    is_tr = (lang or "en").strip().lower() == "tr"
    local_source = _local_source_label(lang)
    effective_key = (api_key or "").strip() or (os.environ.get("GEMINI_API_KEY") or "").strip() or None
    clean_ollama_url = (ollama_url or "http://127.0.0.1:11434").strip() or "http://127.0.0.1:11434"
    requested_gemini = (gemini_model or "").strip() or None

    # 1. Explicit offline mode: skip both Gemini and Ollama
    if selected_provider == "local":
        return None, local_source, False, None, "local", "local"

    # 2. Strict Gemini mode: NEVER probe or call Ollama
    if selected_provider == "gemini":
        if not effective_key:
            warning = (
                "Google Gemini seçildi ancak API anahtarı girilmedi. Çevrimdışı mod kullanılıyor."
                if is_tr
                else "Google Gemini selected, but no API key was provided. Using offline mode."
            )
            return None, local_source, False, warning, "local", "gemini"
        try:
            gem_res = query_gemini_api(prompt, effective_key, gemini_model=requested_gemini)
            if isinstance(gem_res, tuple):
                text, model_used = gem_res
            else:
                text, model_used = gem_res, requested_gemini or _WORKING_GEMINI_MODEL or DEFAULT_GEMINI_MODEL
            if text:
                return text, f"Gemini ({model_used})", True, None, "gemini", "gemini"
            warning = (
                "Google Gemini boş yanıt döndürdü. Çevrimdışı mod kullanılıyor."
                if is_tr
                else "Google Gemini returned an empty response. Using offline mode."
            )
        except Exception as e:
            err_msg = _format_gemini_error(e)
            warning = (
                f"Google Gemini API bağlantısı başarısız ({err_msg}). Çevrimdışı mod kullanılıyor."
                if is_tr
                else f"Google Gemini API unreachable ({err_msg}). Using offline mode."
            )
        return None, local_source, False, warning, "local", "gemini"

    # 3. Strict Ollama mode: NEVER call Gemini
    if selected_provider == "ollama":
        status = detect_llm_providers(clean_ollama_url)
        if status["ollama"]["online"] and status["ollama"]["models"]:
            chosen_model = (
                ollama_model
                if ollama_model in status["ollama"]["models"]
                else status["ollama"]["models"][0]
            )
            try:
                text = query_ollama_api(prompt, model=chosen_model, ollama_url=clean_ollama_url)
                if text:
                    return text, f"Ollama ({chosen_model})", True, None, "ollama", "ollama"
                warning = (
                    "Ollama boş yanıt döndürdü. Çevrimdışı mod kullanılıyor."
                    if is_tr
                    else "Ollama returned an empty response. Using offline mode."
                )
            except Exception as e:
                err_msg = _format_ollama_error(e)
                warning = (
                    f"Ollama yanıt üretemedi ({err_msg}). Çevrimdışı mod kullanılıyor."
                    if is_tr
                    else f"Ollama generation failed ({err_msg}). Using offline mode."
                )
        elif status["ollama"]["online"]:
            warning = (
                f"Ollama servisi çalışıyor ({clean_ollama_url}) ancak yüklü model bulunamadı. Çevrimdışı mod kullanılıyor."
                if is_tr
                else f"Ollama is online at {clean_ollama_url}, but no models are installed. Using offline mode."
            )
        else:
            warning = (
                f"Ollama servisine ulaşılamadı ({clean_ollama_url}). Çevrimdışı mod kullanılıyor."
                if is_tr
                else f"Ollama daemon not reachable at {clean_ollama_url}. Using offline mode."
            )
        return None, local_source, False, warning, "local", "ollama"

    # 4. Auto mode: Gemini (if key set) -> Ollama (if online with models) -> Offline mode
    gemini_err = None
    warning = None
    if effective_key:
        try:
            gem_res = query_gemini_api(prompt, effective_key, gemini_model=requested_gemini)
            if isinstance(gem_res, tuple):
                text, model_used = gem_res
            else:
                text, model_used = gem_res, requested_gemini or _WORKING_GEMINI_MODEL or DEFAULT_GEMINI_MODEL
            if text:
                return text, f"Gemini ({model_used})", True, None, "gemini", "auto"
        except Exception as e:
            gemini_err = _format_gemini_error(e)

    status = detect_llm_providers(clean_ollama_url)
    if status["ollama"]["online"] and status["ollama"]["models"]:
        chosen_model = (
            ollama_model
            if ollama_model in status["ollama"]["models"]
            else status["ollama"]["models"][0]
        )
        try:
            text = query_ollama_api(prompt, model=chosen_model, ollama_url=clean_ollama_url)
            if text:
                if gemini_err:
                    warning = (
                        f"Google Gemini API bağlantısı başarısız ({gemini_err}). Ollama kullanılıyor."
                        if is_tr
                        else f"Google Gemini API unreachable ({gemini_err}). Falling back to Ollama."
                    )
                return text, f"Ollama ({chosen_model})", True, warning, "ollama", "auto"
        except Exception as e:
            err_msg = _format_ollama_error(e)
            warning = (
                f"Ollama yanıt üretemedi ({err_msg}). Çevrimdışı mod kullanılıyor."
                if is_tr
                else f"Ollama generation failed ({err_msg}). Using offline mode."
            )

    if gemini_err and not warning:
        warning = (
            f"Google Gemini API bağlantısı başarısız ({gemini_err}). Çevrimdışı mod kullanılıyor."
            if is_tr
            else f"Google Gemini API unreachable ({gemini_err}). Using offline mode."
        )

    return None, local_source, False, warning, "local", "auto"


def _compact_json(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def _compact_dataset_summary(dataset_summary):
    """
    Strip bulky/redundant telemetry fields so LLM prompts stay crisp and fast.
    """
    ds = dataset_summary or {}
    if not isinstance(ds, dict):
        return {}

    compact = {}
    for key in ("filename", "total_flows", "model_used", "severity_breakdown", "class_distribution"):
        if key in ds and ds[key] is not None:
            compact[key] = ds[key]

    top_ports = ds.get("top_targeted_ports")
    if isinstance(top_ports, list):
        compact["top_targeted_ports"] = top_ports[:6]

    consensus = ds.get("consensus_summary")
    if isinstance(consensus, dict):
        compact["consensus_summary"] = {
            k: consensus[k]
            for k in (
                "total_models",
                "unanimous_rate",
                "unanimous_count",
                "majority_count",
                "disputed_count",
                "total_threats",
                "top_model",
                "fastest_model",
            )
            if k in consensus
        }

    zd = ds.get("zero_day_summary")
    if isinstance(zd, dict):
        compact["zero_day_summary"] = {
            k: zd[k]
            for k in ("anomalies_detected", "zero_day_suspects", "mean_anomaly_score", "max_anomaly_score")
            if k in zd
        }

    comps = ds.get("model_comparisons")
    if isinstance(comps, list):
        compact["model_comparisons"] = [
            {
                k: m.get(k)
                for k in ("model_name", "f1_weighted", "consensus_agreement", "threats_detected", "latency_ms")
                if k in m and m.get(k) is not None
            }
            for m in comps[:8]
            if isinstance(m, dict)
        ]

    disputed = ds.get("disputed_flow_samples")
    if isinstance(disputed, list) and disputed:
        compact["disputed_flow_samples"] = disputed[:5]

    zd_samples = ds.get("zero_day_flow_samples")
    if isinstance(zd_samples, list) and zd_samples:
        compact["zero_day_flow_samples"] = zd_samples[:5]

    return compact


def _compact_selected_flow(selected_flow_context):
    if not isinstance(selected_flow_context, dict) or not selected_flow_context:
        return {}
    keep_keys = (
        "id",
        "port",
        "pred_class",
        "confidence",
        "severity",
        "zero_day_score",
        "is_zero_day_suspect",
        "consensus_ratio",
    )
    compact = {k: selected_flow_context[k] for k in keep_keys if k in selected_flow_context}
    if compact:
        return compact
    return {k: v for k, v in list(selected_flow_context.items())[:8] if k != "raw_features"}


def generate_local_expert_advisory(flow_dict, model_pred, confidence, xai_data=None, rag_docs=None, lang="en"):
    """
    Generate structured threat report grounded in REAL XAI metrics, Zero-Day Autoencoder scores,
    and retrieved RAG knowledge base documents.
    """
    zd_info = (xai_data or {}).get("zero_day_anomaly") or {}
    is_zd_suspect = bool(zd_info.get("is_zero_day_suspect", False))

    templates = FALLBACK_TEMPLATES_TR if lang == "tr" else FALLBACK_TEMPLATES
    if is_zd_suspect:
        target_class = 'ZERO_DAY_SUSPECT'
    else:
        target_class = model_pred if model_pred in templates else 'BENIGN'
    tpl = templates[target_class]

    port = int(flow_dict.get('Destination_Port', 443))
    flow_pkts_s = float(flow_dict.get('Flow_Packets_s', 0.0))
    flow_bytes_s = float(flow_dict.get('Flow_Bytes_s', 0.0))
    fwd_pkts = int(flow_dict.get('Total_Fwd_Packets', 1))
    bwd_pkts = int(flow_dict.get('Total_Backward_Packets', 0))
    duration_ms = float(flow_dict.get('Flow_Duration', 1000)) / 1000.0
    syn_flags = int(flow_dict.get('SYN_Flag_Count', 0))
    ack_flags = int(flow_dict.get('ACK_Flag_Count', 0))
    psh_flags = int(flow_dict.get('PSH_Flag_Count', 0))
    pkt_var = float(flow_dict.get('Packet_Length_Variance', 0.0))
    fwd_len_mean = float(flow_dict.get('Fwd_Packet_Length_Mean', 0.0))
    iat_mean = float(flow_dict.get('Flow_IAT_Mean', 0.0)) / 1000.0
    down_up_ratio = float(flow_dict.get('Down_Up_Ratio', 1.0))
    avg_pkt_size = float(flow_dict.get('Average_Packet_Size', 400.0))

    fmt_kwargs = {
        'port': port,
        'flow_pkts_s': flow_pkts_s,
        'flow_bytes_s': flow_bytes_s,
        'fwd_pkts': fwd_pkts,
        'bwd_pkts': bwd_pkts,
        'duration_ms': duration_ms,
        'syn_flags': syn_flags,
        'ack_flags': ack_flags,
        'psh_flags': psh_flags,
        'pkt_var': pkt_var,
        'fwd_len_mean': fwd_len_mean,
        'iat_mean': iat_mean,
        'down_up_ratio': down_up_ratio,
        'avg_pkt_size': avg_pkt_size,
    }

    evidence = tpl['behavioral_evidence'].format(**fmt_kwargs)
    if zd_info:
        if lang == "tr":
            evidence += (
                f"\n• Anomali skoru: {zd_info.get('hybrid_anomaly_score', 0)}/100 "
                f"(Autoencoder: {zd_info.get('autoencoder_score', 0)}, Isolation Forest: {zd_info.get('iforest_score', 0)})"
            )
        else:
            evidence += (
                f"\n• Anomaly score: {zd_info.get('hybrid_anomaly_score', 0)}/100 "
                f"(Autoencoder: {zd_info.get('autoencoder_score', 0)}, Isolation Forest: {zd_info.get('iforest_score', 0)})"
            )

    summary = tpl['summary'].format(**fmt_kwargs)
    if xai_data and xai_data.get("feature_attributions"):
        top2 = xai_data["feature_attributions"][:2]
        top_desc = ", ".join([f"{a['feature']}={a['val']}" for a in top2])
        if lang == "tr":
            summary += f" Öne çıkan özellikler: {top_desc}."
        else:
            summary += f" Top model features: {top_desc}."

    steps = [s.format(**fmt_kwargs) for s in tpl['remediation_steps']]

    return {
        'source': _local_source_label(lang),
        'detected_threat': 'ZERO_DAY_SUSPECT' if is_zd_suspect else model_pred,
        'confidence_score': f"{confidence * 100:.1f}%",
        'severity_level': tpl['severity'],
        'risk_score': tpl['risk_score'],
        'threat_category': tpl['threat_category'],
        'mitre_framework': tpl['cve_mitre'],
        'executive_summary': summary,
        'behavioral_evidence': evidence,
        'operational_impact': tpl['impact'],
        'actionable_remediation': steps,
        'feature_attributions': (xai_data or {}).get('feature_attributions', []),
        'treeshap_attributions': (xai_data or {}).get('treeshap_attributions', []),
        'xai_meta': {
            'primary_method': (xai_data or {}).get('primary_method'),
            'secondary_method': (xai_data or {}).get('secondary_method'),
            'base_value': (xai_data or {}).get('base_value'),
            'completeness_error': (xai_data or {}).get('completeness_error'),
            'se_attention': (xai_data or {}).get('se_attention'),
            'counterfactual': (xai_data or {}).get('counterfactual'),
            'zero_day_anomaly': zd_info,
        },
        'rag_sources': rag_docs or [],
    }


def analyze_traffic_flow(
    flow_dict,
    model_prediction,
    confidence,
    api_key=None,
    xai_data=None,
    llm_provider="auto",
    ollama_model=None,
    ollama_url="http://127.0.0.1:11434",
    lang="en",
    gemini_model=None,
):
    """
    Master single-flow analysis combining Real XAI + Unsupervised Zero-Day + RAG + LLM Router.
    """
    rag = get_rag_retriever()
    zd_info = (xai_data or {}).get("zero_day_anomaly") or {}
    rag_query = f"{model_prediction} port {flow_dict.get('Destination_Port', 443)} firewall defense mitre xai"
    if zd_info.get("is_zero_day_suspect") or zd_info.get("hybrid_anomaly_score", 0) >= 65:
        rag_query += " zero-day autoencoder anomaly slowloris exfiltration"
    rag_docs = rag.retrieve(rag_query, top_k=3)

    # Always prepare structured base report with real XAI + RAG
    base_report = generate_local_expert_advisory(
        flow_dict, model_prediction, confidence, xai_data=xai_data, rag_docs=rag_docs, lang=lang
    )

    # Try live LLM (Gemini or Local Ollama) to produce natural-language grounded narrative
    rag_context_str = "\n".join([f"- {d['title']}: {d['snippet']}" for d in rag_docs])
    top_xai = (xai_data or {}).get("feature_attributions", [])[:5]
    cf = (xai_data or {}).get("counterfactual") or {}
    lang_directive = "Respond in plain, concise Turkish." if lang == "tr" else "Respond in plain, concise English."

    prompt = (
        f"You are FlowGuard AI. {lang_directive}\n"
        f"Explain this network flow clearly for a software engineer (avoid heavy security jargon, keep it brief).\n\n"
        f"Prediction: {model_prediction} ({confidence * 100:.1f}%)\n"
        f"Anomaly Score: {zd_info.get('hybrid_anomaly_score', 'N/A')}/100 (Unknown-pattern flag: {zd_info.get('is_zero_day_suspect', False)})\n"
        f"Top XAI Features: {_compact_json(top_xai)}\n"
        f"Counterfactual to reach {cf.get('to_class', 'BENIGN')}: {_compact_json(cf.get('minimal_changes', []))}\n"
        f"Reference Notes:\n{rag_context_str}\n\n"
        f"Reply in 3 short bullet points (max 5 sentences total): (1) Why it was flagged, (2) Anomaly check, (3) Top 2 fixes."
    )

    llm_text, source_label, is_live, warn, effective_provider, selected_provider = _invoke_llm_router(
        prompt,
        api_key=api_key,
        llm_provider=llm_provider,
        ollama_model=ollama_model,
        ollama_url=ollama_url,
        lang=lang,
        gemini_model=gemini_model,
    )

    base_report["source"] = source_label
    base_report["is_live_api"] = is_live
    base_report["is_live_llm"] = is_live
    base_report["selected_provider"] = selected_provider
    base_report["effective_provider"] = effective_provider
    base_report["warning"] = warn
    if llm_text:
        base_report["llm_narrative"] = llm_text
        base_report["executive_summary"] = llm_text
    if warn:
        base_report["api_warning"] = warn
    return base_report


def synthesize_campaign_report(
    dataset_summary,
    lang="en",
    api_key=None,
    llm_provider="auto",
    ollama_model=None,
    ollama_url="http://127.0.0.1:11434",
    gemini_model=None,
):
    """
    Agentic Campaign-Level AI Executive Synthesis over an entire uploaded CSV / PCAP dataset.
    Correlates attack distribution, 6-model consensus/disagreements, zero-day outliers, and RAG playbooks.
    """
    rag = get_rag_retriever()
    dataset_summary = dataset_summary if isinstance(dataset_summary, dict) else {}
    filename = dataset_summary.get("filename", "Unknown capture")
    total_flows = dataset_summary.get("total_flows", 0)
    class_dist = dataset_summary.get("class_distribution", {})
    top_ports = dataset_summary.get("top_targeted_ports", [])
    consensus = dataset_summary.get("consensus_summary", {})
    zd_stats = dataset_summary.get("zero_day_summary", {})
    comparisons = dataset_summary.get("model_comparisons", [])

    # Build RAG query from dominant attacks + zero-day presence
    dominant_attacks = [k for k, v in sorted(class_dist.items(), key=lambda kv: kv[1], reverse=True) if k != "BENIGN"][:3]
    q_parts = dominant_attacks + ["ensemble consensus disagreement defense playbook"]
    if zd_stats.get("zero_day_suspects", 0) > 0:
        q_parts.append("zero-day autoencoder anomaly slowloris exfiltration")
    rag_docs = rag.retrieve(" ".join(q_parts), top_k=4)
    rag_context_str = "\n".join([f"- {d['title']}: {d['snippet']}" for d in rag_docs])

    lang_directive = (
        "Write in clear, concise Turkish for a software engineer (avoid heavy cybersecurity jargon)."
        if lang == "tr"
        else "Write in clear, concise English for a software engineer (avoid heavy cybersecurity jargon)."
    )
    prompt = (
        f"You are FlowGuard AI. {lang_directive}\n"
        f"Summarize this traffic capture in 4 short, scannable bullet sections (~120 words max, no [RAG-...] tags):\n"
        f"1) Traffic summary, 2) Model agreement, 3) Unusual / unknown patterns, 4) Recommended actions.\n\n"
        f"File: {filename} ({total_flows} flows)\n"
        f"Classes: {_compact_json(class_dist)}\n"
        f"Top Ports: {_compact_json(top_ports[:6])}\n"
        f"Model Consensus: {_compact_json(consensus)}\n"
        f"Anomaly Summary: {_compact_json(zd_stats)}\n"
        f"Models: {_compact_json([{k: m.get(k) for k in ('model_name', 'f1_weighted', 'consensus_agreement', 'threats_detected', 'latency_ms') if k in m} for m in comparisons[:8]])}\n"
        f"Reference Notes:\n{rag_context_str}"
    )

    llm_text, source_label, is_live, warn, effective_provider, selected_provider = _invoke_llm_router(
        prompt,
        api_key=api_key,
        llm_provider=llm_provider,
        ollama_model=ollama_model,
        ollama_url=ollama_url,
        lang=lang,
        gemini_model=gemini_model,
    )

    # Concise, plain-CS offline synthesis if no live LLM daemon/key is active
    if not llm_text:
        total_threats = consensus.get("total_threats", 0)
        threat_ratio = round((total_threats / max(total_flows, 1)) * 100.0, 1)
        unanimous = consensus.get("unanimous_rate", 100.0)
        non_unanimous = consensus.get("majority_count", 0) + consensus.get("disputed_count", 0)
        top_model = consensus.get("top_model", "DeepFlowGuardNet (Self-Model)")
        fastest = consensus.get("fastest_model", "Logistic Regression")
        zd_anoms = zd_stats.get("anomalies_detected", 0)
        zd_suspects = zd_stats.get("zero_day_suspects", 0)
        avg_zd = zd_stats.get("mean_anomaly_score", 0.0)
        ports_str = ", ".join([f"Port {p['port']} ({p['count']})" for p in top_ports[:4]]) or "N/A"
        top_port_num = top_ports[0]["port"] if top_ports else 443
        attacks_str = ", ".join([f"{k}: {v}" for k, v in class_dist.items() if k != "BENIGN"]) or ("Yok" if lang == "tr" else "None")

        if lang == "tr":
            llm_text = (
                f"### 1. Trafik Özeti ({filename})\n"
                f"- **{total_flows}** akıştan **{total_threats}** tanesi (**%{threat_ratio}**) şüpheli bulundu (şifre çözmeden, yalnızca trafik istatistikleriyle).\n"
                f"- **Dağılım:** {attacks_str} | **Öne çıkan portlar:** {ports_str}.\n\n"
                f"### 2. Model Uyumu\n"
                f"- 6 modelin tam uzlaşı oranı **%{unanimous}** (**{non_unanimous}** ayrışan akış).\n"
                f"- En uyumlu model **{top_model}**, en hızlı model **{fastest}**.\n\n"
                f"### 3. Olağandışı / Bilinmeyen Örüntüler\n"
                f"- Autoencoder ve Isolation Forest toplam **{zd_anoms}** sıra dışı akış (ort. skor **{avg_zd}/100**) ve **{zd_suspects}** bilinmeyen (Zero-Day) aday işaretledi.\n\n"
                f"### 4. Önerilen Adımlar\n"
                f"- **Hız sınırlama:** Port **{top_port_num}** için `nftables` bağlantı limiti ve `tcp_syncookies=1` etkinleştirin.\n"
                f"- **Uygulama koruması:** Web servislerinde IP başına istek limiti (Nginx `limit_req`) ve parametreli SQL sorguları kullanın.\n"
                f"- **İnceleme:** Anomali skoru 65+ olan akışları Akış Detayları (XAI) sekmesinden kontrol edin."
            )
        else:
            llm_text = (
                f"### 1. Traffic Summary ({filename})\n"
                f"- **{total_threats} of {total_flows}** flows (**{threat_ratio}%**) flagged as suspicious using metadata alone (no decryption).\n"
                f"- **Breakdown:** {attacks_str} | **Top ports:** {ports_str}.\n\n"
                f"### 2. Model Agreement\n"
                f"- All 6 models agreed on **{unanimous}%** of flows (**{non_unanimous}** non-unanimous flows).\n"
                f"- Best overall match: **{top_model}** | Fastest: **{fastest}**.\n\n"
                f"### 3. Unusual / Unknown Patterns\n"
                f"- Autoencoder + Isolation Forest flagged **{zd_anoms}** outlier flows (avg score **{avg_zd}/100**), including **{zd_suspects}** unknown-pattern (Zero-Day) suspects.\n\n"
                f"### 4. Recommended Actions\n"
                f"- **Rate limiting:** Enable `tcp_syncookies=1` and per-IP connection limits on port **{top_port_num}**.\n"
                f"- **App protection:** Apply per-IP request throttling (e.g., Nginx `limit_req`) and parameterized SQL queries.\n"
                f"- **Review outliers:** Check flows with anomaly score >= 65 in the Flow Details (XAI) view."
            )

    return {
        "source": source_label,
        "is_live_llm": is_live,
        "selected_provider": selected_provider,
        "effective_provider": effective_provider,
        "warning": warn,
        "report_markdown": llm_text,
        "rag_sources": rag_docs,
    }


def chat_soc_analyst(
    question,
    dataset_summary,
    selected_flow_context=None,
    history=None,
    lang="en",
    api_key=None,
    llm_provider="auto",
    ollama_model=None,
    ollama_url="http://127.0.0.1:11434",
    gemini_model=None,
):
    """
    Interactive RAG + Live-Telemetry Tool-Grounded SOC AI Analyst Chat.
    Answers free-form analyst questions about the uploaded dataset, models, XAI, zero-day anomalies,
    and defensive rules in Turkish or English.
    """
    rag = get_rag_retriever()
    q_lower = (question or "").lower()

    # Translate common Turkish security keywords to augment TF-IDF retrieval
    tr_en_boost = {
        "port": "port portscan",
        "risk": "ddos syn http sqli risk",
        "sıfırıncı": "zero-day autoencoder anomaly",
        "zero": "zero-day autoencoder anomaly",
        "anomali": "zero-day autoencoder isolation forest anomaly",
        "çeliş": "consensus disagreement split vote ensemble",
        "model": "consensus ensemble deepflowguardnet",
        "kural": "nftables iptables firewall defense playbook",
        "savunma": "nftables iptables firewall defense playbook",
        "neden": "xai shap integrated gradients counterfactual",
        "açıkla": "xai shap integrated gradients counterfactual",
        "gizlilik": "privacy gdpr kvkk tls 1.3 zero-payload",
        "şifreli": "encrypted tls 1.3 zero-payload",
        "sql": "sqli sql injection waf modsecurity",
        "ddos": "ddos syn http flood",
        "kaba": "brute force credential fail2ban",
    }
    expanded_q = question
    for k, v in tr_en_boost.items():
        if k in q_lower:
            expanded_q += " " + v

    rag_docs = rag.retrieve(expanded_q, top_k=3)
    rag_context_str = "\n".join([f"- {d['title']}: {d['snippet']}" for d in rag_docs])

    history_str = ""
    if history and isinstance(history, list):
        recent = [m for m in history[-4:] if isinstance(m, dict)]
        history_str = "\n".join(
            [f"{str(m.get('role') or 'user').upper()}: {str(m.get('content', ''))[:300]}" for m in recent]
        )

    compact_ds = _compact_dataset_summary(dataset_summary)
    compact_flow = _compact_selected_flow(selected_flow_context)

    lang_directive = (
        "Reply in plain, concise Turkish (2-4 short sentences or bullets, no heavy jargon or [RAG-...] tags)."
        if lang == "tr"
        else "Reply in plain, concise English (2-4 short sentences or bullets, no heavy jargon or [RAG-...] tags)."
    )
    prompt_parts = [
        f"You are FlowGuard AI, helping a software engineer inspect network traffic. {lang_directive}",
        "Answer the question directly using the live numbers below.",
        f"DATASET: {_compact_json(compact_ds)}",
    ]
    if compact_flow:
        prompt_parts.append(f"SELECTED FLOW: {_compact_json(compact_flow)}")
    if rag_context_str:
        prompt_parts.append(f"REFERENCE NOTES:\n{rag_context_str}")
    if history_str:
        prompt_parts.append(f"HISTORY:\n{history_str}")
    prompt_parts.append(f"QUESTION: {question}")
    prompt = "\n".join(prompt_parts)

    llm_text, source_label, is_live, warn, effective_provider, selected_provider = _invoke_llm_router(
        prompt,
        api_key=api_key,
        llm_provider=llm_provider,
        ollama_model=ollama_model,
        ollama_url=ollama_url,
        lang=lang,
        gemini_model=gemini_model,
    )

    # Concise, data-grounded local answer when running 100% offline without Ollama/Gemini
    if not llm_text:
        ds = dataset_summary or {}
        total_flows = ds.get("total_flows", 0)
        top_ports = ds.get("top_targeted_ports", [])
        consensus = ds.get("consensus_summary", {})
        zd = ds.get("zero_day_summary", {})
        comps = ds.get("model_comparisons", [])
        disputed_flows = ds.get("disputed_flow_samples", [])
        zd_flows = ds.get("zero_day_flow_samples", [])

        sections = []

        if any(w in q_lower for w in ["port", "hedef", "target"]):
            p_list = ", ".join([f"**Port {p['port']}** ({p['count']})" for p in top_ports[:5]]) or "N/A"
            if lang == "tr":
                sections.append(f"**En çok hedeflenen portlar:** {p_list}. Bu portlarda IP başına hız sınırı önerilir.")
            else:
                sections.append(f"**Most targeted ports:** {p_list}. Consider adding per-IP rate limits on these ports.")

        if any(w in q_lower for w in ["zero", "sıfırıncı", "anomali", "autoencoder", "bilinmeyen", "unknown"]):
            top_zd_ids = ", ".join([f"#{f['id']} ({f['zero_day_score']}/100, {f['pred_class']})" for f in zd_flows[:3]])
            if lang == "tr":
                sections.append(
                    f"**Olağandışı / Zero-Day akışlar:** Autoencoder + Isolation Forest **{zd.get('anomalies_detected', 0)}** anomali "
                    f"ve **{zd.get('zero_day_suspects', 0)}** bilinmeyen (Zero-Day) aday buldu (ort. skor: **{zd.get('mean_anomaly_score', 0)}/100**)."
                    + (f" Öne çıkanlar: {top_zd_ids}." if top_zd_ids else "")
                )
            else:
                sections.append(
                    f"**Unusual / Zero-Day flows:** Autoencoder + Isolation Forest found **{zd.get('anomalies_detected', 0)}** anomalies "
                    f"and **{zd.get('zero_day_suspects', 0)}** unknown-pattern suspects (avg score: **{zd.get('mean_anomaly_score', 0)}/100**)."
                    + (f" Top examples: {top_zd_ids}." if top_zd_ids else "")
                )

        if any(w in q_lower for w in ["çeliş", "disagree", "model", "kıyas", "karşılaştır", "en iyi", "best", "f1", "accuracy", "uzlaşı"]):
            top_m = comps[0] if comps else {}
            disp_ids = ", ".join([f"#{f['id']} ({f['consensus_ratio']})" for f in disputed_flows[:4]])
            non_unanimous = max(
                consensus.get("majority_count", 0) + consensus.get("disputed_count", 0),
                len(disputed_flows),
            )
            if lang == "tr":
                sections.append(
                    f"**Model uyumu:** 6 modelin tam uzlaşı oranı **%{consensus.get('unanimous_rate', 100)}** (**{non_unanimous}** ayrışan akış). "
                    f"En uyumlu: **{top_m.get('model_name', 'DeepFlowGuardNet')}** (%{top_m.get('consensus_agreement', 100)}, {top_m.get('latency_ms', 0)} ms/akış)."
                    + (f" Ayrışan örnekler: {disp_ids}." if disp_ids else "")
                )
            else:
                sections.append(
                    f"**Model agreement:** All 6 models agreed on **{consensus.get('unanimous_rate', 100)}%** of flows (**{non_unanimous}** non-unanimous flows). "
                    f"Top model: **{top_m.get('model_name', 'DeepFlowGuardNet')}** ({top_m.get('consensus_agreement', 100)}% match, {top_m.get('latency_ms', 0)} ms/flow)."
                    + (f" Non-unanimous examples: {disp_ids}." if disp_ids else "")
                )

        if any(w in q_lower for w in ["xai", "shap", "neden", "why", "counterfactual", "açıkla", "seçili", "flow", "akış"]):
            if selected_flow_context:
                sf_id = selected_flow_context.get("id", "?")
                sf_cls = selected_flow_context.get("pred_class", "N/A")
                sf_zd = selected_flow_context.get("zero_day_score", "N/A")
                if lang == "tr":
                    sections.append(
                        f"**Seçili akış (#{sf_id}):** Tahmin **{sf_cls}** (%{selected_flow_context.get('confidence', 0)} güven), "
                        f"anomali skoru **{sf_zd}/100**. Özellik etkileri için Akış Detayları (XAI) sekmesine bakabilirsiniz."
                    )
                else:
                    sections.append(
                        f"**Selected flow (#{sf_id}):** Predicted **{sf_cls}** ({selected_flow_context.get('confidence', 0)}% confidence), "
                        f"anomaly score **{sf_zd}/100**. Open the Flow Details tab to see feature attributions."
                    )

        if any(w in q_lower for w in ["kural", "savunma", "firewall", "nftables", "iptables", "waf", "mitigat", "defen", "block", "engelle"]):
            top_port = top_ports[0]["port"] if top_ports else 443
            if lang == "tr":
                sections.append(
                    f"**Port {top_port} için temel önlemler:**\n"
                    f"- `sysctl -w net.ipv4.tcp_syncookies=1`\n"
                    f"- `nft add rule inet filter input tcp dport {top_port} tcp flags syn meter syn_lim {{ ip saddr limit rate 25/second }} accept`\n"
                    f"- Nginx hız limiti: `limit_req_zone $binary_remote_addr zone=fg_lim:10m rate=15r/s;`"
                )
            else:
                sections.append(
                    f"**Basic protections for Port {top_port}:**\n"
                    f"- `sysctl -w net.ipv4.tcp_syncookies=1`\n"
                    f"- `nft add rule inet filter input tcp dport {top_port} tcp flags syn meter syn_lim {{ ip saddr limit rate 25/second }} accept`\n"
                    f"- Nginx rate limit: `limit_req_zone $binary_remote_addr zone=fg_lim:10m rate=15r/s;`"
                )

        if not sections:
            if lang == "tr":
                sections.append(
                    f"**Canlı özet ({ds.get('filename', 'Aktif veri')}):** **{total_flows}** akış, **{consensus.get('total_threats', 0)}** şüpheli, "
                    f"**%{consensus.get('unanimous_rate', 100)}** model uyumu, **{zd.get('zero_day_suspects', 0)}** Zero-Day adayı."
                )
            else:
                sections.append(
                    f"**Live summary ({ds.get('filename', 'Active capture')}):** **{total_flows}** flows, **{consensus.get('total_threats', 0)}** suspicious, "
                    f"**{consensus.get('unanimous_rate', 100)}%** model agreement, **{zd.get('zero_day_suspects', 0)}** Zero-Day suspects."
                )
            top_doc = rag_docs[0] if rag_docs else None
            if top_doc:
                sections.append(f"**{top_doc['title']}:** {top_doc['snippet']}")

        llm_text = "\n\n".join(sections)

    return {
        "answer": llm_text,
        "source": source_label,
        "is_live_llm": is_live,
        "selected_provider": selected_provider,
        "effective_provider": effective_provider,
        "warning": warn,
        "rag_sources": rag_docs,
    }
