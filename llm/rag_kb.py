"""
Local Open-Source RAG (Retrieval-Augmented Generation) Knowledge Base
Indexes MITRE ATT&CK techniques, OWASP web exploitation patterns, Zero-Day encrypted flow
anomalies, XAI interpretation rules, and Linux/WAF defensive playbooks using TF-IDF
cosine similarity retrieval (zero external vector DB dependency).
"""

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


KNOWLEDGE_DOCS = [
    {
        "id": "RAG-MITRE-T1498",
        "title": "TCP SYN Flood (T1498.001)",
        "category": "DDoS / Transport",
        "mitre_id": "T1498.001",
        "tags": ["ddos", "syn", "flood", "half-open", "syncookies", "ebpf", "xdp", "iptables", "nftables"],
        "content": (
            "Floods a server with TCP SYN packets without finishing handshakes, filling the OS connection queue. "
            "Mitigate by enabling tcp_syncookies=1 and rate-limiting SYN packets per IP with nftables."
        ),
    },
    {
        "id": "RAG-MITRE-T1499",
        "title": "HTTP/HTTPS Request Flood (T1499.003)",
        "category": "DDoS / L7 Web",
        "mitre_id": "T1499.003",
        "tags": ["ddos", "http", "https", "l7", "nginx", "rate limit", "suricata", "worker", "psh"],
        "content": (
            "Overwhelms web workers and database pools with rapid, valid-looking HTTP/HTTPS requests. "
            "Mitigate with per-IP request throttling (e.g., Nginx limit_req) and concurrent connection caps."
        ),
    },
    {
        "id": "RAG-OWASP-A03",
        "title": "SQL Injection Traffic Patterns (OWASP A03)",
        "category": "Web Exploitation",
        "mitre_id": "T1190",
        "tags": ["sqli", "sql injection", "web attack", "waf", "modsecurity", "crs 942", "variance", "payload"],
        "content": (
            "Even inside HTTPS, SQL injection creates unusually large, variable request packets and uneven server responses. "
            "Prevent it with parameterized SQL queries, least-privilege DB accounts, and WAF filtering."
        ),
    },
    {
        "id": "RAG-MITRE-T1110",
        "title": "Automated Login Brute Force (T1110)",
        "category": "Credential Access",
        "mitre_id": "T1110",
        "tags": ["brute force", "bruteforce", "login", "credential", "iat", "fail2ban", "mfa", "auth"],
        "content": (
            "Password-guessing scripts send evenly timed login requests with nearly identical packet sizes. "
            "Block them with failed-login rate limits (e.g., 5 tries / 3 min), MFA, and exponential backoff."
        ),
    },
    {
        "id": "RAG-MITRE-T1046",
        "title": "Port Scanning & Service Discovery (T1046)",
        "category": "Reconnaissance",
        "mitre_id": "T1046",
        "tags": ["portscan", "port scan", "recon", "nmap", "rst", "syn", "probe", "discovery"],
        "content": (
            "Scanners send tiny, millisecond-long TCP probes across many ports to map open services. "
            "Drop traffic to unused ports by default and keep admin ports behind a VPN."
        ),
    },
    {
        "id": "RAG-ZERODAY-AE",
        "title": "Unknown-Pattern (Zero-Day) Anomaly Detection",
        "category": "Unsupervised AI / Zero-Day",
        "mitre_id": "Zero-Day",
        "tags": ["zero-day", "zeroday", "autoencoder", "isolation forest", "anomaly", "reconstruction", "unknown", "unsupervised"],
        "content": (
            "An Autoencoder trained only on normal traffic plus an Isolation Forest flag flows that deviate sharply from baseline (score >= 65). "
            "This catches novel attacks that supervised classifiers were never trained on."
        ),
    },
    {
        "id": "RAG-ZERODAY-SLOWLORIS",
        "title": "Slow-Drip Connection Exhaustion (Slowloris)",
        "category": "Zero-Day / Low-and-Slow",
        "mitre_id": "T1499.001",
        "tags": ["slowloris", "slow", "duration", "iat", "zero-day", "timeout", "keepalive", "tls"],
        "content": (
            "Holds many TLS sockets open for long durations by trickling tiny packets slowly, bypassing normal bandwidth alerts. "
            "Stop it with strict server header/body timeouts (e.g., 10s) and per-IP connection limits."
        ),
    },
    {
        "id": "RAG-ZERODAY-EXFIL",
        "title": "Unusual Data Upload / Exfiltration (T1048)",
        "category": "Zero-Day / Exfiltration",
        "mitre_id": "T1048",
        "tags": ["exfiltration", "tunnel", "c2", "beaconing", "upload", "asymmetry", "down_up_ratio", "zero-day"],
        "content": (
            "Hidden data uploads over HTTPS or non-standard ports show heavy upload-to-download asymmetry and near-MTU packet sizes. "
            "Monitor upload ratios and restrict outbound traffic to trusted destinations."
        ),
    },
    {
        "id": "RAG-XAI-METHODS",
        "title": "Explainable AI (Integrated Gradients, TreeSHAP & Counterfactuals)",
        "category": "Explainable AI",
        "mitre_id": "XAI-NDR",
        "tags": ["xai", "shap", "treeshap", "integrated gradients", "counterfactual", "attention", "explain", "neden"],
        "content": (
            "Integrated Gradients and TreeSHAP rank which traffic features drove a model's prediction. "
            "Counterfactuals compute the smallest feature changes needed to flip a threat label back to normal."
        ),
    },
    {
        "id": "RAG-ENSEMBLE-TRIAGE",
        "title": "6-Model Consensus & Split-Vote Review",
        "category": "SOC Operations",
        "mitre_id": "SOC-OPS-01",
        "tags": ["consensus", "disagreement", "split vote", "models", "çelişki", "uzlaşı", "ensemble", "deepflowguardnet"],
        "content": (
            "Six models vote in parallel: 6/6 agreement signals high confidence, while split votes highlight borderline flows. "
            "Review split decisions using the anomaly score and feature attributions."
        ),
    },
    {
        "id": "RAG-PRIVACY-TLS13",
        "title": "Privacy-Safe Metadata Analysis (No Decryption)",
        "category": "Privacy & Governance",
        "mitre_id": "PRIV-TLS13",
        "tags": ["privacy", "gdpr", "kvkk", "hipaa", "tls 1.3", "encrypted", "zero-payload", "gizlilik", "şifreli"],
        "content": (
            "FlowGuard classifies HTTPS/TLS 1.3 traffic using only timing, packet size, and TCP flag stats—never reading packet contents. "
            "This preserves end-to-end encryption and supports GDPR/KVKK data minimization."
        ),
    },
    {
        "id": "RAG-DEFENSE-NFTABLES",
        "title": "Quick Linux & Web Rate-Limiting Commands",
        "category": "Defensive Playbook",
        "mitre_id": "DEF-LINUX",
        "tags": ["iptables", "nftables", "sysctl", "firewall", "kural", "savunma", "engelleme", "hardening"],
        "content": (
            "Quick containment steps: enable SYN cookies (sysctl -w net.ipv4.tcp_syncookies=1), cap per-IP SYN/connection rates with nftables, "
            "and throttle HTTP requests with Nginx limit_req_zone."
        ),
    },
]


class LocalRAGRetriever:
    """
    TF-IDF bi-gram vector retriever over the curated cybersecurity & XAI knowledge base.
    """
    def __init__(self, docs=None):
        self.docs = docs or KNOWLEDGE_DOCS
        self.corpus = [
            f"{d['title']} {d['category']} {d['mitre_id']} {' '.join(d['tags'])} {d['content']}"
            for d in self.docs
        ]
        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            ngram_range=(1, 2),
            sublinear_tf=True,
            stop_words="english",
        )
        self.doc_matrix = self.vectorizer.fit_transform(self.corpus)

    def retrieve(self, query, top_k=3, min_score=0.02):
        if not query or not query.strip():
            return []
        q_vec = self.vectorizer.transform([query])
        sims = cosine_similarity(q_vec, self.doc_matrix).flatten()
        order = np.argsort(sims)[::-1]

        results = []
        for idx in order[:top_k]:
            score = float(sims[idx])
            if score < min_score and len(results) >= 1:
                continue
            doc = self.docs[idx]
            results.append({
                "id": doc["id"],
                "title": doc["title"],
                "category": doc["category"],
                "mitre_id": doc["mitre_id"],
                "similarity": round(score, 4),
                "snippet": doc["content"],
            })
        # Always return at least top-1 fallback if query had non-English terms
        if not results and len(order) > 0:
            doc = self.docs[order[0]]
            results.append({
                "id": doc["id"],
                "title": doc["title"],
                "category": doc["category"],
                "mitre_id": doc["mitre_id"],
                "similarity": round(float(sims[order[0]]), 4),
                "snippet": doc["content"],
            })
        return results


# Singleton instance for fast in-memory retrieval
_RAG_INSTANCE = None


def get_rag_retriever():
    global _RAG_INSTANCE
    if _RAG_INSTANCE is None:
        _RAG_INSTANCE = LocalRAGRetriever()
    return _RAG_INSTANCE
