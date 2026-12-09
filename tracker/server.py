"""Vehicle Watcher HTTP + SQLite tracking & remote immobilization server."""

import argparse
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import sqlite3
import threading
from urllib.parse import urlparse

from .nmea import GpsFix, evaluate_remote_command, format_theft_sms

STATIC_DIR = Path(__file__).resolve().parent / "static"
DEFAULT_DB_PATH = Path(__file__).resolve().parent / "data" / "vehicle_watcher.db"


class VehicleStore:
    """Thread-safe SQLite store for vehicle GPS fixes, theft alerts, and immobilizer state."""

    def __init__(self, db_path: Path | str = DEFAULT_DB_PATH, passkey: str = "4829") -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.passkey = passkey
        self._lock = threading.Lock()
        self._conn = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        with self._lock:
            self._conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS telemetry (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    recorded_at TEXT NOT NULL,
                    vehicle_id TEXT NOT NULL,
                    latitude REAL NOT NULL,
                    longitude REAL NOT NULL,
                    speed_kmph REAL NOT NULL,
                    vibration_triggered INTEGER NOT NULL,
                    tamper_triggered INTEGER NOT NULL,
                    immobilized INTEGER NOT NULL,
                    alert_type TEXT NOT NULL,
                    sms_payload TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS vehicle_state (
                    vehicle_id TEXT PRIMARY KEY,
                    immobilized INTEGER NOT NULL DEFAULT 0,
                    armed INTEGER NOT NULL DEFAULT 1
                );
                """
            )
            self._conn.execute(
                "INSERT OR IGNORE INTO vehicle_state (vehicle_id, immobilized, armed) VALUES ('VW-UNIT-01', 0, 1)"
            )
            self._conn.commit()

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    def get_immobilized(self, vehicle_id: str = "VW-UNIT-01") -> bool:
        with self._lock:
            row = self._conn.execute(
                "SELECT immobilized FROM vehicle_state WHERE vehicle_id = ?", (vehicle_id,)
            ).fetchone()
            return bool(row["immobilized"]) if row else False

    def set_immobilized(self, immobilized: bool, vehicle_id: str = "VW-UNIT-01") -> bool:
        with self._lock:
            self._conn.execute(
                "INSERT OR REPLACE INTO vehicle_state (vehicle_id, immobilized, armed) VALUES (?, ?, 1)",
                (vehicle_id, 1 if immobilized else 0),
            )
            self._conn.commit()
        return immobilized

    def record_telemetry(self, payload: dict) -> dict:
        vehicle_id = str(payload.get("vehicle_id", "VW-UNIT-01"))
        lat = float(payload.get("latitude", 0.0))
        lon = float(payload.get("longitude", 0.0))
        speed = float(payload.get("speed_kmph", 0.0))
        vibration = bool(payload.get("vibration_triggered", False))
        tamper = bool(payload.get("tamper_triggered", False))
        alert_type = str(payload.get("alert_type", "HEARTBEAT"))
        if alert_type == "HEARTBEAT" and (tamper or vibration):
            alert_type = "UNAUTHORIZED_ACCESS" if tamper else "VIBRATION_TAMPER"

        immobilized = self.get_immobilized(vehicle_id)
        fix = GpsFix(valid=(lat != 0.0 or lon != 0.0), latitude=lat, longitude=lon, speed_kmph=speed)
        sms_payload = (
            format_theft_sms(vehicle_id, alert_type, fix)
            if alert_type != "HEARTBEAT"
            else "HEARTBEAT_OK"
        )
        now = datetime.now(timezone.utc).isoformat()

        with self._lock:
            cur = self._conn.execute(
                """
                INSERT INTO telemetry (
                    recorded_at, vehicle_id, latitude, longitude, speed_kmph,
                    vibration_triggered, tamper_triggered, immobilized, alert_type, sms_payload
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    now,
                    vehicle_id,
                    lat,
                    lon,
                    speed,
                    1 if vibration else 0,
                    1 if tamper else 0,
                    1 if immobilized else 0,
                    alert_type,
                    sms_payload,
                ),
            )
            self._conn.commit()
            row = self._conn.execute("SELECT * FROM telemetry WHERE id = ?", (cur.lastrowid,)).fetchone()
            return dict(row)

    def latest(self) -> dict | None:
        with self._lock:
            row = self._conn.execute("SELECT * FROM telemetry ORDER BY id DESC LIMIT 1").fetchone()
            return dict(row) if row else None

    def history(self, limit: int = 30) -> list[dict]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM telemetry ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
            return [dict(r) for r in rows]

    def seed_if_empty(self) -> None:
        if self.latest() is not None:
            return
        self.record_telemetry(
            {
                "vehicle_id": "VW-UNIT-01",
                "latitude": 15.5057,
                "longitude": 80.0499,
                "speed_kmph": 0.0,
                "vibration_triggered": False,
                "tamper_triggered": False,
                "alert_type": "HEARTBEAT",
            }
        )


def make_handler(store: VehicleStore):
    class VehicleWatcherHandler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args) -> None:  # noqa: A002
            return

        def _send_json(self, data: dict | list, status: int = HTTPStatus.OK) -> None:
            body = json.dumps(data).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _read_json(self) -> dict:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            return json.loads(raw.decode("utf-8"))

        def _serve_static(self, filename: str, content_type: str) -> None:
            path = STATIC_DIR / filename
            if not path.is_file():
                self.send_error(HTTPStatus.NOT_FOUND)
                return
            data = path.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_GET(self) -> None:  # noqa: N802
            path = urlparse(self.path).path
            if path in ("/", "/index.html"):
                self._serve_static("index.html", "text/html; charset=utf-8")
                return
            if path == "/styles.css":
                self._serve_static("styles.css", "text/css; charset=utf-8")
                return
            if path == "/app.js":
                self._serve_static("app.js", "application/javascript; charset=utf-8")
                return
            if path == "/api/status":
                latest = store.latest()
                self._send_json(
                    {
                        "latest": latest,
                        "immobilized": store.get_immobilized(),
                        "history": store.history(20),
                    }
                )
                return
            self.send_error(HTTPStatus.NOT_FOUND)

        def do_POST(self) -> None:  # noqa: N802
            path = urlparse(self.path).path
            try:
                body = self._read_json()
            except json.JSONDecodeError:
                self._send_json({"error": "Invalid JSON"}, HTTPStatus.BAD_REQUEST)
                return

            if path == "/api/telemetry":
                saved = store.record_telemetry(body)
                self._send_json({"record": saved, "immobilized": store.get_immobilized()}, HTTPStatus.CREATED)
                return

            if path == "/api/command":
                cmd_text = str(body.get("command", ""))
                ok, result = evaluate_remote_command(cmd_text, store.passkey)
                if not ok:
                    self._send_json({"error": result}, HTTPStatus.FORBIDDEN)
                    return
                if result == "LOCK":
                    store.set_immobilized(True)
                elif result == "UNLOCK":
                    store.set_immobilized(False)
                self._send_json({"action": result, "immobilized": store.get_immobilized()})
                return

            if path == "/api/simulate-theft":
                saved = store.record_telemetry(
                    {
                        "vehicle_id": "VW-UNIT-01",
                        "latitude": float(body.get("latitude", 15.5082)),
                        "longitude": float(body.get("longitude", 80.0531)),
                        "speed_kmph": float(body.get("speed_kmph", 42.5)),
                        "vibration_triggered": True,
                        "tamper_triggered": True,
                        "alert_type": "UNAUTHORIZED_ACCESS",
                    }
                )
                self._send_json({"record": saved}, HTTPStatus.CREATED)
                return

            self.send_error(HTTPStatus.NOT_FOUND)

    return VehicleWatcherHandler


def create_server(
    host: str = "127.0.0.1",
    port: int = 8081,
    db_path: Path | str = DEFAULT_DB_PATH,
    seed: bool = True,
) -> tuple[ThreadingHTTPServer, VehicleStore]:
    store = VehicleStore(db_path=db_path)
    if seed:
        store.seed_if_empty()
    server = ThreadingHTTPServer((host, port), make_handler(store))
    return server, store


def main() -> None:
    parser = argparse.ArgumentParser(description="Vehicle Watcher GPS/GSM Server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8081)
    parser.add_argument("--db", default=str(DEFAULT_DB_PATH))
    args = parser.parse_args()

    server, store = create_server(host=args.host, port=args.port, db_path=args.db, seed=True)
    print(f"Vehicle Watcher console running at http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        store.close()


if __name__ == "__main__":
    main()
