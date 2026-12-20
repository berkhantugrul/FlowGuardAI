import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from flowguard import FlowRecord, detect_attacks, load_flows


class FlowGuardTests(unittest.TestCase):
    def make_flow(self, seconds: int, port: int = 443) -> FlowRecord:
        return FlowRecord(
            timestamp=datetime(2026, 1, 1, tzinfo=timezone.utc)
            + timedelta(seconds=seconds),
            src_ip="192.0.2.10",
            dst_ip="198.51.100.20",
            dst_port=port,
            protocol="TCP",
        )

    def test_detects_port_scan_when_unique_port_threshold_is_reached(self):
        alerts = detect_attacks(
            [self.make_flow(second, 1000 + second) for second in range(3)],
            port_scan_threshold=3,
            flow_flood_threshold=10,
        )

        self.assertEqual([alert.rule for alert in alerts], ["port_scan"])
        self.assertIn("3 distinct destination ports", alerts[0].details)

    def test_repeated_same_port_does_not_trigger_port_scan(self):
        alerts = detect_attacks(
            [self.make_flow(second) for second in range(4)],
            port_scan_threshold=3,
            flow_flood_threshold=10,
        )

        self.assertEqual(alerts, [])

    def test_detects_connection_flood_in_sliding_window(self):
        alerts = detect_attacks(
            [self.make_flow(second) for second in range(3)],
            port_scan_threshold=10,
            flow_flood_threshold=3,
        )

        self.assertEqual([alert.rule for alert in alerts], ["connection_flood"])

    def test_expired_flows_do_not_count_toward_threshold(self):
        alerts = detect_attacks(
            [self.make_flow(0, 1000), self.make_flow(61, 1001)],
            window_seconds=60,
            port_scan_threshold=2,
            flow_flood_threshold=10,
        )

        self.assertEqual(alerts, [])

    def test_loads_csv_flow_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "flows.csv"
            path.write_text(
                "timestamp,src_ip,dst_ip,dst_port,protocol\n"
                "2026-01-01T00:00:00Z,192.0.2.10,198.51.100.20,443,tcp\n",
                encoding="utf-8",
            )

            flows = load_flows(path)

        self.assertEqual(len(flows), 1)
        self.assertEqual(flows[0].protocol, "TCP")

    def test_loads_json_and_rejects_invalid_port(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "flows.json"
            path.write_text(
                json.dumps(
                    {
                        "timestamp": "2026-01-01T00:00:00Z",
                        "src_ip": "192.0.2.10",
                        "dst_ip": "198.51.100.20",
                        "dst_port": 70000,
                    }
                ),
                encoding="utf-8",
            )

            with self.assertRaisesRegex(ValueError, "dst_port"):
                load_flows(path)


if __name__ == "__main__":
    unittest.main()
