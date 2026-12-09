"""Automated tests for Vehicle Watcher GPS/GSM theft alert and tracking server."""

import json
from pathlib import Path
import tempfile
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from tracker.nmea import evaluate_remote_command, format_theft_sms, parse_gprmc
from tracker.server import create_server


class VehicleWatcherTests(unittest.TestCase):
    def test_nmea_parse_and_sms_format(self) -> None:
        sentence = "$GPRMC,123519,A,1530.3420,N,08002.9940,E,022.4,084.4,230394,003.1,W*6A"
        fix = parse_gprmc(sentence)
        self.assertTrue(fix.valid)
        self.assertAlmostEqual(fix.latitude, 15.5057, places=4)
        self.assertAlmostEqual(fix.longitude, 80.0499, places=4)
        self.assertAlmostEqual(fix.speed_kmph, 41.48, places=1)

        sms = format_theft_sms("VW-UNIT-01", "UNAUTHORIZED_ACCESS", fix)
        self.assertIn("ALERT [VW-UNIT-01]: UNAUTHORIZED_ACCESS", sms)
        self.assertIn("https://maps.google.com/?q=15.505700,80.049900", sms)

    def test_remote_command_passkey_auth(self) -> None:
        ok, action = evaluate_remote_command("LOCK 4829", "4829")
        self.assertTrue(ok)
        self.assertEqual(action, "LOCK")

        ok_bad, reason = evaluate_remote_command("LOCK 0000", "4829")
        self.assertFalse(ok_bad)
        self.assertEqual(reason, "AUTH_FAILED")

    def test_tracking_server_and_immobilization_flow(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            server, store = create_server(
                host="127.0.0.1", port=0, db_path=Path(tmpdir) / "vw.db", seed=False
            )
            port = server.server_address[1]
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                base = f"http://127.0.0.1:{port}"
                req = Request(
                    f"{base}/api/simulate-theft",
                    data=json.dumps({"latitude": 15.51, "longitude": 80.05}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urlopen(req) as resp:
                    self.assertEqual(resp.status, 201)
                    body = json.loads(resp.read().decode("utf-8"))
                self.assertIn("ALERT [VW-UNIT-01]", body["record"]["sms_payload"])

                lock_req = Request(
                    f"{base}/api/command",
                    data=json.dumps({"command": "LOCK 4829"}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with urlopen(lock_req) as resp:
                    cmd_res = json.loads(resp.read().decode("utf-8"))
                self.assertTrue(cmd_res["immobilized"])

                bad_req = Request(
                    f"{base}/api/command",
                    data=json.dumps({"command": "UNLOCK 9999"}).encode("utf-8"),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                with self.assertRaises(HTTPError) as ctx:
                    urlopen(bad_req)
                self.assertEqual(ctx.exception.code, 403)
            finally:
                server.shutdown()
                server.server_close()
                store.close()


if __name__ == "__main__":
    unittest.main()
