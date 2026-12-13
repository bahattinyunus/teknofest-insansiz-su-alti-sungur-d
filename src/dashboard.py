"""SUNGUR D — TEKNOFEST 2027 Madde 7.2.3 Uyumlu Web/Leaflet Yer Kontrol İstasyonu (GCS)."""

import argparse
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
import os
import threading
import time
from typing import Any, Callable, Dict, List, Optional, Tuple, Union

PointLike = Union[Dict[str, Any], Tuple[float, float], List[float]]

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_GCS_INDEX_PATH = os.path.join(_THIS_DIR, "gcs_web", "index.html")


def calculate_distance_m(p1: PointLike, p2: PointLike) -> float:
    """
    İki nokta arasındaki mesafeyi metre cinsinden hesaplar.
    Her iki noktada 'lat' ve 'lon' varsa Haversine, aksi halde yerel Öklid mesafesi kullanır.
    """
    if (
        isinstance(p1, dict)
        and isinstance(p2, dict)
        and p1.get("lat") is not None
        and p1.get("lon") is not None
        and p2.get("lat") is not None
        and p2.get("lon") is not None
        and (p1.get("x") is None or p2.get("x") is None)
    ):
        earth_r = 6371000.0
        lat1 = math.radians(float(p1["lat"]))
        lon1 = math.radians(float(p1["lon"]))
        lat2 = math.radians(float(p2["lat"]))
        lon2 = math.radians(float(p2["lon"]))
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = (
            math.sin(dlat / 2.0) ** 2
            + math.cos(lat1) * math.cos(lat2) * (math.sin(dlon / 2.0) ** 2)
        )
        c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))
        return round(earth_r * c, 3)

    if isinstance(p1, dict):
        x1, y1 = float(p1.get("x", 0.0)), float(p1.get("y", 0.0))
    else:
        x1, y1 = float(p1[0]), float(p1[1])

    if isinstance(p2, dict):
        x2, y2 = float(p2.get("x", 0.0)), float(p2.get("y", 0.0))
    else:
        x2, y2 = float(p2[0]), float(p2[1])

    return round(math.hypot(x2 - x1, y2 - y1), 3)


class GCSState:
    """
    Thread-safe Yer Kontrol İstasyonu durum deposu.
    Anti-simülasyon kuralı: Varsayılan olarak connected=False ('BAĞLANTI YOK / VERİ YOK'),
    hiçbir sahte veya rastgele veri üretmez.
    """

    def __init__(self, demo_replay: bool = False) -> None:
        self._lock = threading.Lock()
        self.demo_replay: bool = bool(demo_replay)
        self.connected: bool = False
        self.connection_label: str = "BAĞLANTI YOK / VERİ YOK"
        self.last_telemetry_iso: Optional[str] = None
        self.mission_state: str = "BEKLEMEDE"
        self.trajectory_frozen: bool = False

        self.telemetry: Optional[Dict[str, Any]] = None
        self.trajectory: List[Dict[str, Any]] = []
        self.final_point: Optional[Dict[str, Any]] = None

        self.field_bounds: Dict[str, float] = {
            "x_min": 0.0,
            "x_max": 50.0,
            "y_min": 0.0,
            "y_max": 30.0,
            "separator_margin_m": 1.0,
        }
        self.start_point: Dict[str, float] = {
            "x": 2.0,
            "y": 15.0,
            "lat": 41.0082,
            "lon": 28.9784,
        }
        self.squares: List[Dict[str, Any]] = [
            {
                "name": "Kare 1",
                "center_x": 10.0,
                "center_y": 10.0,
                "size_m": 4.0,
                "lat": 41.0083,
                "lon": 28.9785,
            },
            {
                "name": "Kare 2",
                "center_x": 25.0,
                "center_y": 15.0,
                "size_m": 4.0,
                "lat": 41.0084,
                "lon": 28.9787,
            },
        ]
        self.waypoints: List[Dict[str, Any]] = []
        self.finish_point: Dict[str, float] = {
            "x": 35.0,
            "y": 5.0,
            "lat": 41.0085,
            "lon": 28.9788,
            "radius_m": 4.0,
        }
        self.detection: Optional[Dict[str, Any]] = None
        self.square_entry_notifications: List[Dict[str, Any]] = []
        self.event_log: List[Dict[str, Any]] = []
        self.camera: Dict[str, Any] = {
            "status": "BAĞLANTI YOK / VERİ YOK",
            "frame_b64": None,
            "fps": 0.0,
        }

    def _now_iso(self) -> str:
        return datetime.now(timezone.utc).strftime("%H:%M:%S")

    def add_event(self, event_type: str, message: str, data: Optional[Dict[str, Any]] = None) -> None:
        """Zaman damgalı olay kaydı ekler."""
        with self._lock:
            self._append_event_unlocked(event_type, message, data)

    def _append_event_unlocked(
        self, event_type: str, message: str, data: Optional[Dict[str, Any]] = None
    ) -> None:
        entry = {
            "time": self._now_iso(),
            "type": event_type,
            "message": message,
            "data": data or {},
        }
        self.event_log.append(entry)
        if len(self.event_log) > 200:
            self.event_log = self.event_log[-200:]

    def ingest_telemetry(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Araçtan gelen gerçek telemetri paketini işler."""
        with self._lock:
            self.connected = True
            self.connection_label = "BAĞLI (CANLI TELEMETRİ)"
            self.last_telemetry_iso = self._now_iso()
            self.telemetry = dict(payload)

            state = str(payload.get("state", self.mission_state))
            self.mission_state = state

            if isinstance(payload.get("squares"), list) and payload["squares"]:
                self.squares = list(payload["squares"])
            if isinstance(payload.get("finish_point"), dict):
                self.finish_point = dict(payload["finish_point"])
            if isinstance(payload.get("field_bounds"), dict):
                self.field_bounds.update(payload["field_bounds"])

            self._ingest_trajectory_unlocked(payload, state)
            self._ingest_square_entries_unlocked(payload.get("square_entry_events"))
            self._ingest_detection_unlocked(payload.get("target_record") or payload.get("detection"))

            if isinstance(payload.get("camera"), dict):
                self.camera.update(payload["camera"])
            else:
                self.camera["status"] = "BAĞLI (AKIŞ HAZIR)"

            return self._snapshot_unlocked()

    def _ingest_trajectory_unlocked(self, payload: Dict[str, Any], state: str) -> None:
        nav = payload.get("nav", payload)
        if not (isinstance(nav, dict) and ("x" in nav or "lat" in nav)):
            return

        pt = {
            "x": float(nav.get("x", 0.0)),
            "y": float(nav.get("y", 0.0)),
            "lat": float(nav.get("lat", self.start_point["lat"])),
            "lon": float(nav.get("lon", self.start_point["lon"])),
            "ts": self.last_telemetry_iso,
        }
        if not self.trajectory_frozen:
            traj = payload.get("trajectory")
            if isinstance(traj, list) and traj:
                normalized = [
                    item if isinstance(item, dict) else {"x": float(item[0]), "y": float(item[1])}
                    for item in traj
                    if isinstance(item, dict) or (isinstance(item, (list, tuple)) and len(item) >= 2)
                ]
                if normalized:
                    self.trajectory = normalized
            else:
                self.trajectory.append(pt)
            self.final_point = pt

        if state == "COMPLETED":
            self.trajectory_frozen = True

    def _ingest_square_entries_unlocked(self, sq_events: Any) -> None:
        if not isinstance(sq_events, list):
            return
        existing_keys = {(e.get("square"), e.get("entry_time_s")) for e in self.square_entry_notifications}
        for ev in sq_events:
            key = (ev.get("square"), ev.get("entry_time_s"))
            if key not in existing_keys:
                self.square_entry_notifications.append(ev)
                existing_keys.add(key)
                self._append_event_unlocked(
                    "KARE_GIRIS_BILDIRIMI",
                    f"Kare Giriş Bildirimi: {ev.get('square')} (t={ev.get('entry_time_s')}s)",
                    ev,
                )

    def _ingest_detection_unlocked(self, target_rec: Any) -> None:
        if not (isinstance(target_rec, dict) and target_rec):
            return
        is_new = self.detection is None
        self.detection = dict(target_rec)
        if is_new:
            self._append_event_unlocked(
                "TESPIT_KAYDI",
                (
                    f"Hedef Tespit Edildi: {target_rec.get('square', '?')} "
                    f"({target_rec.get('world_x', 0)}, {target_rec.get('world_y', 0)})"
                ),
                target_rec,
            )

    def update_waypoints(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Rota noktalarını (>=3 waypoint) ve/veya Hakem Varış Noktasını günceller."""
        with self._lock:
            if "waypoints" in payload and isinstance(payload["waypoints"], list):
                cleaned: List[Dict[str, Any]] = []
                for idx, wp in enumerate(payload["waypoints"], start=1):
                    if not isinstance(wp, dict):
                        continue
                    cleaned.append(
                        {
                            "id": int(wp.get("id", idx)),
                            "label": str(wp.get("label", f"WP-{idx}")),
                            "x": float(wp.get("x", 0.0)),
                            "y": float(wp.get("y", 0.0)),
                            "lat": wp.get("lat"),
                            "lon": wp.get("lon"),
                        }
                    )
                self.waypoints = cleaned
                self._append_event_unlocked(
                    "WAYPOINTS_UPDATED",
                    f"{len(self.waypoints)} rota noktası güncellendi.",
                    {"count": len(self.waypoints)},
                )

            if "finish_point" in payload and isinstance(payload["finish_point"], dict):
                fp = payload["finish_point"]
                self.finish_point = {
                    "x": float(fp.get("x", self.finish_point["x"])),
                    "y": float(fp.get("y", self.finish_point["y"])),
                    "lat": float(fp.get("lat", self.finish_point["lat"])),
                    "lon": float(fp.get("lon", self.finish_point["lon"])),
                    "radius_m": float(fp.get("radius_m", 4.0)),
                }
                self._append_event_unlocked(
                    "FINISH_POINT_UPDATED",
                    f"Hakem Varış Noktası güncellendi: ({self.finish_point['x']}, {self.finish_point['y']})",
                    self.finish_point,
                )

            return {
                "waypoints": list(self.waypoints),
                "finish_point": dict(self.finish_point),
                "waypoint_count": len(self.waypoints),
            }

    def get_snapshot(self) -> Dict[str, Any]:
        """Tüm GCS durumunu JSON-uyumlu sözlük olarak döner."""
        with self._lock:
            return self._snapshot_unlocked()

    def _snapshot_unlocked(self) -> Dict[str, Any]:
        finish_dist = None
        if self.final_point is not None and self.finish_point is not None:
            finish_dist = calculate_distance_m(self.final_point, self.finish_point)

        return {
            "vehicle_name": "SUNGUR D",
            "category": "TEKNOFEST 2027 İLERİ KATEGORİ",
            "connected": self.connected,
            "connection_label": self.connection_label,
            "demo_replay": self.demo_replay,
            "last_telemetry_iso": self.last_telemetry_iso,
            "mission_state": self.mission_state,
            "trajectory_frozen": self.trajectory_frozen,
            "telemetry": self.telemetry,
            "trajectory": list(self.trajectory),
            "final_point": self.final_point,
            "distance_final_to_finish_m": finish_dist,
            "field_bounds": dict(self.field_bounds),
            "start_point": dict(self.start_point),
            "squares": list(self.squares),
            "waypoints": list(self.waypoints),
            "finish_point": dict(self.finish_point),
            "detection": self.detection,
            "square_entry_notifications": list(self.square_entry_notifications),
            "event_log": list(self.event_log[-50:]),
            "camera": dict(self.camera),
        }


class GCSRequestHandler(BaseHTTPRequestHandler):
    """Madde 7.2.3 GCS REST API ve statik arayüz istek işleyicisi."""

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        """Sunucu erişim loglarını sessiz tutar (test ve terminal temizliği için)."""
        return

    def _state(self) -> GCSState:
        return self.server.gcs_state  # type: ignore[attr-defined]

    def _send_json(self, data: Dict[str, Any], status: int = 200) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> Dict[str, Any]:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        return json.loads(raw.decode("utf-8"))

    def do_GET(self) -> None:  # noqa: N802
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            if not os.path.exists(_GCS_INDEX_PATH):
                self.send_error(404, "GCS index.html bulunamadı")
                return
            with open(_GCS_INDEX_PATH, "rb") as fh:
                content = fh.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
            return

        if path == "/api/state":
            self._send_json(self._state().get_snapshot())
            return

        self.send_error(404, "Endpoint bulunamadı")

    def do_POST(self) -> None:  # noqa: N802
        path = self.path.split("?", 1)[0]
        try:
            payload = self._read_json_body()
        except Exception as exc:
            self._send_json({"ok": False, "error": f"Geçersiz JSON: {exc}"}, status=400)
            return

        routes = {
            "/api/telemetry": self._handle_telemetry,
            "/api/waypoints": self._handle_waypoints,
            "/api/mission/start": self._handle_mission_start,
            "/api/mission/cancel": self._handle_mission_cancel,
            "/api/distance": self._handle_distance,
        }
        handler = routes.get(path)
        if handler is None:
            self.send_error(404, "Endpoint bulunamadı")
            return
        handler(payload)

    def _handle_telemetry(self, payload: Dict[str, Any]) -> None:
        snapshot = self._state().ingest_telemetry(payload)
        self._send_json({"ok": True, "state": snapshot})

    def _handle_waypoints(self, payload: Dict[str, Any]) -> None:
        result = self._state().update_waypoints(payload)
        self._send_json({"ok": True, **result})

    def _handle_mission_start(self, _payload: Dict[str, Any]) -> None:
        self._state().add_event("MISSION_START_CMD", "Operatör 'Görevi Başlat' komutunu gönderdi.")
        on_start = getattr(self.server, "on_start", None)
        cb_result = on_start() if on_start is not None else True
        self._send_json({"ok": True, "action": "start", "result": cb_result})

    def _handle_mission_cancel(self, _payload: Dict[str, Any]) -> None:
        self._state().add_event("MISSION_CANCEL_CMD", "Operatör 'Görevi İptal Et' komutunu gönderdi.")
        on_cancel = getattr(self.server, "on_cancel", None)
        cb_result = on_cancel() if on_cancel is not None else True
        self._send_json({"ok": True, "action": "cancel", "result": cb_result})

    def _handle_distance(self, payload: Dict[str, Any]) -> None:
        p1 = payload.get("p1")
        p2 = payload.get("p2")
        if p1 is None or p2 is None:
            self._send_json({"ok": False, "error": "p1 ve p2 gerekli"}, status=400)
            return
        self._send_json({"ok": True, "distance_m": calculate_distance_m(p1, p2)})


def create_gcs_server(
    host: str = "127.0.0.1",
    port: int = 8080,
    demo_replay: bool = False,
    on_start: Optional[Callable[[], Any]] = None,
    on_cancel: Optional[Callable[[], Any]] = None,
) -> ThreadingHTTPServer:
    """Madde 7.2.3 uyumlu GCS HTTP sunucusunu oluşturur."""
    server = ThreadingHTTPServer((host, port), GCSRequestHandler)
    server.gcs_state = GCSState(demo_replay=demo_replay)  # type: ignore[attr-defined]
    server.on_start = on_start  # type: ignore[attr-defined]
    server.on_cancel = on_cancel  # type: ignore[attr-defined]
    return server


def _run_demo_replay_loop(gcs_state: GCSState, stop_event: threading.Event) -> None:
    """Yalnızca --demo-replay ile açılan deterministik (rastgeleliksiz) kayıt tekrar oynatıcı."""
    waypoints = [
        (2.0, 15.0, 1.5, "TRANSIT_TO_SQUARE"),
        (6.0, 12.5, 1.5, "TRANSIT_TO_SQUARE"),
        (10.0, 10.0, 1.5, "SQUARE_SEARCH"),
        (10.0, 10.0, 0.1, "SQUARE_SURFACE"),
        (18.0, 12.5, 1.5, "TRANSIT_TO_SQUARE"),
        (25.0, 15.0, 1.5, "SQUARE_SEARCH"),
        (25.0, 15.0, 0.1, "SQUARE_SURFACE"),
        (30.0, 10.0, 1.5, "TRANSIT_TO_FINISH"),
        (35.0, 5.0, 0.1, "COMPLETED"),
    ]
    sq_entries: List[Dict[str, Any]] = []
    target_rec: Optional[Dict[str, Any]] = None

    for idx, (x, y, depth, st) in enumerate(waypoints):
        if stop_event.is_set():
            return
        elapsed = idx * 12.0
        if st == "SQUARE_SEARCH" and x == 10.0:
            sq_entries.append({"square": "Kare 1", "entry_time_s": elapsed})
        if st == "SQUARE_SEARCH" and x == 25.0:
            sq_entries.append({"square": "Kare 2", "entry_time_s": elapsed})
            target_rec = {
                "timestamp_s": elapsed + 3.0,
                "world_x": 25.4,
                "world_y": 14.8,
                "square": "Kare 2",
                "confidence": 0.94,
                "bbox": [210, 140, 390, 310],
            }
        gcs_state.ingest_telemetry(
            {
                "state": st,
                "elapsed_s": elapsed,
                "remaining_s": max(0.0, 600.0 - elapsed),
                "nav": {
                    "x": x,
                    "y": y,
                    "lat": round(41.0082 + y * 1e-5, 6),
                    "lon": round(28.9784 + x * 1e-5, 6),
                    "depth_m": depth,
                    "altitude_m": max(0.2, 3.0 - depth),
                    "heading_deg": 45.0,
                    "vx": 0.8,
                    "vy": 0.0,
                },
                "battery_pct": max(50.0, 98.0 - idx * 2.0),
                "gps_surface": {"count": 0, "max_count": 5, "time_s": 0.0, "max_time_s": 60.0},
                "square_entry_events": list(sq_entries),
                "target_record": target_rec,
            }
        )
        time.sleep(1.5)


def main() -> None:
    """CLI giriş noktası."""
    parser = argparse.ArgumentParser(description="SUNGUR D — TEKNOFEST 2027 Madde 7.2.3 GCS Sunucusu")
    parser.add_argument("--host", default="127.0.0.1", help="Dinlenecek IP adresi")
    parser.add_argument("--port", type=int, default=8080, help="Dinlenecek port")
    parser.add_argument(
        "--demo-replay",
        action="store_true",
        help="Sadece test amaçlı deterministik kayıt tekrarı (TEST / SİMÜLASYON MODU uyarısı ile)",
    )
    args = parser.parse_args()

    server = create_gcs_server(host=args.host, port=args.port, demo_replay=args.demo_replay)
    stop_event = threading.Event()
    if args.demo_replay:
        t = threading.Thread(
            target=_run_demo_replay_loop,
            args=(server.gcs_state, stop_event),  # type: ignore[attr-defined]
            daemon=True,
        )
        t.start()

    print(f"[SUNGUR D GCS] http://{args.host}:{args.port} adresinde çalışıyor...")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        stop_event.set()
        server.shutdown()


if __name__ == "__main__":
    main()
