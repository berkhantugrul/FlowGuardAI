import argparse
import csv
import json
import sys
from collections import defaultdict, deque
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable


@dataclass(frozen=True)
class FlowRecord:
    timestamp: datetime
    src_ip: str
    dst_ip: str
    dst_port: int
    protocol: str

    @classmethod
    def from_mapping(cls, row: dict[str, Any]) -> "FlowRecord":
        try:
            timestamp_text = str(row["timestamp"])
            timestamp = datetime.fromisoformat(
                timestamp_text.replace("Z", "+00:00")
            )
            if timestamp.tzinfo is None:
                timestamp = timestamp.replace(tzinfo=timezone.utc)
            timestamp = timestamp.astimezone(timezone.utc)
            src_ip = str(row["src_ip"]).strip()
            dst_ip = str(row["dst_ip"]).strip()
            dst_port = int(row["dst_port"])
            protocol = str(row.get("protocol", "unknown")).strip().upper()
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f"invalid flow record: {error}") from error

        if not src_ip or not dst_ip:
            raise ValueError("src_ip and dst_ip must not be empty")
        if not 1 <= dst_port <= 65535:
            raise ValueError("dst_port must be between 1 and 65535")
        return cls(timestamp, src_ip, dst_ip, dst_port, protocol or "UNKNOWN")


@dataclass(frozen=True)
class Alert:
    rule: str
    severity: str
    src_ip: str
    dst_ip: str
    timestamp: datetime
    details: str


def load_flows(path: Path) -> list[FlowRecord]:
    try:
        with path.open(encoding="utf-8", newline="") as source:
            if path.suffix.lower() == ".json":
                data = json.load(source)
                rows = data if isinstance(data, list) else [data]
            else:
                rows = csv.DictReader(source)
            return [FlowRecord.from_mapping(row) for row in rows]
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"could not read {path}: {error}") from error


def detect_attacks(
    flows: Iterable[FlowRecord],
    *,
    window_seconds: float = 60,
    port_scan_threshold: int = 10,
    flow_flood_threshold: int = 100,
) -> list[Alert]:
    if window_seconds <= 0:
        raise ValueError("window_seconds must be greater than zero")
    if port_scan_threshold < 2:
        raise ValueError("port_scan_threshold must be at least 2")
    if flow_flood_threshold < 2:
        raise ValueError("flow_flood_threshold must be at least 2")

    window = window_seconds
    port_events: dict[tuple[str, str], deque[tuple[datetime, int]]] = defaultdict(deque)
    flow_events: dict[tuple[str, str], deque[datetime]] = defaultdict(deque)
    port_alerted: set[tuple[str, str]] = set()
    flood_alerted: set[tuple[str, str]] = set()
    alerts: list[Alert] = []

    for flow in sorted(flows, key=lambda item: item.timestamp):
        key = (flow.src_ip, flow.dst_ip)
        scan_window = port_events[key]
        scan_window.append((flow.timestamp, flow.dst_port))
        while (flow.timestamp - scan_window[0][0]).total_seconds() > window:
            scan_window.popleft()
        scanned_ports = {port for _, port in scan_window}
        if len(scanned_ports) < port_scan_threshold:
            port_alerted.discard(key)
        elif key not in port_alerted:
            port_alerted.add(key)
            alerts.append(
                Alert(
                    rule="port_scan",
                    severity="medium",
                    src_ip=flow.src_ip,
                    dst_ip=flow.dst_ip,
                    timestamp=flow.timestamp,
                    details=(
                        f"{len(scanned_ports)} distinct destination ports "
                        f"within {window:g} seconds"
                    ),
                )
            )

        flood_window = flow_events[key]
        flood_window.append(flow.timestamp)
        while (flow.timestamp - flood_window[0]).total_seconds() > window:
            flood_window.popleft()
        if len(flood_window) < flow_flood_threshold:
            flood_alerted.discard(key)
        elif key not in flood_alerted:
            flood_alerted.add(key)
            alerts.append(
                Alert(
                    rule="connection_flood",
                    severity="high",
                    src_ip=flow.src_ip,
                    dst_ip=flow.dst_ip,
                    timestamp=flow.timestamp,
                    details=(
                        f"{len(flood_window)} flows within {window:g} seconds"
                    ),
                )
            )
    return alerts


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Detect suspicious activity from encrypted-flow metadata."
    )
    parser.add_argument("input", type=Path, help="CSV or JSON flow records")
    parser.add_argument("--window-seconds", type=float, default=60)
    parser.add_argument("--port-scan-threshold", type=int, default=10)
    parser.add_argument("--flow-flood-threshold", type=int, default=100)
    args = parser.parse_args(argv)

    try:
        flows = load_flows(args.input)
        alerts = detect_attacks(
            flows,
            window_seconds=args.window_seconds,
            port_scan_threshold=args.port_scan_threshold,
            flow_flood_threshold=args.flow_flood_threshold,
        )
    except (ValueError, TypeError) as error:
        print(f"flowguard: {error}", file=sys.stderr)
        return 2

    print(
        json.dumps(
            [
                {**asdict(alert), "timestamp": alert.timestamp.isoformat()}
                for alert in alerts
            ],
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
