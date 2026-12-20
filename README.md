# FlowGuardAI
FlowGuard AI: Şifreli Ağ Trafiğinde Saldırı Tespiti

FlowGuard analyzes network-flow metadata; it does not decrypt or inspect packet
payloads. It currently flags repeated connections from one source to one
destination as a possible connection flood, and connections to many distinct
destination ports as a possible port scan. These are configurable heuristics,
not a substitute for a trained classifier or incident investigation.

## Run

Use Python 3.10 or later. Provide a CSV file with a header row or a JSON object
(or array of objects). Each record requires `timestamp`, `src_ip`, `dst_ip`, and
`dst_port`; `protocol` is optional. Timestamps should be ISO 8601. For example:

```csv
timestamp,src_ip,dst_ip,dst_port,protocol
2026-01-01T00:00:00Z,192.0.2.10,198.51.100.20,443,TCP
```

Run the detector:

```sh
python flowguard.py flows.csv
python flowguard.py flows.json --window-seconds 30 --port-scan-threshold 8
```

Alerts are written as JSON to standard output. The default rules flag at least
10 distinct destination ports or 100 flows from the same source to the same
destination within 60 seconds. Thresholds can be changed with command-line
options. Run the tests with `python -m unittest discover -s tests`.
