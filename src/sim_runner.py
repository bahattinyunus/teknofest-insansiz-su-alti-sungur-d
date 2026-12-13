"""SUNGUR D — TEKNOFEST 2027 İleri Kategori 6-DOF SIL Görev Simülatörü.

Madde 8.2.4 Test ve Doğrulama Altyapısı Ödülü kapsamında kapalı döngü kinematik
bitki (plant) ile tam görev doğrulaması ve doğrulama metrikleri üretir.
"""

import argparse
import json
import math
import os
import sys
from typing import Any, Dict, List, Optional, Tuple
from urllib import error as url_error
from urllib import request as url_request

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.dirname(_THIS_DIR)
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

from src.main import SungurDAUV  # noqa: E402


def _angle_error_deg(target_deg: float, current_deg: float) -> float:
    """İki kerteriz açısı arasındaki en kısa işaretli farkı [-180, 180] döner."""
    return ((target_deg - current_deg + 180.0) % 360.0) - 180.0


def _bearing_deg(x1: float, y1: float, x2: float, y2: float) -> float:
    """NED (x=North, y=East) düzleminde iki nokta arası kerteriz açısı [0, 360)."""
    dx = x2 - x1
    dy = y2 - y1
    if abs(dx) < 1e-9 and abs(dy) < 1e-9:
        return 0.0
    return math.degrees(math.atan2(dy, dx)) % 360.0


class SungurDSILSimulator:
    """SUNGUR D için kapalı döngü Software-in-the-Loop (SIL) görev simülatörü."""

    def __init__(
        self,
        config_path: str = "config/mission_profile.yaml",
        log_dir: str = "logs",
        target_square: str = "Kare 2",
        gcs_url: Optional[str] = None,
    ) -> None:
        self.config_path = config_path
        self.log_dir = log_dir
        self.target_square = target_square
        self.gcs_url = gcs_url.rstrip("/") if gcs_url else None

        self.auv = SungurDAUV(
            config_path=config_path,
            sim_mode=True,
            log_dir=log_dir,
        )

        # Fiziksel ortam ve kinematik parametreler
        self.seabed_depth_m: float = 3.5
        self.cruise_speed_m_s: float = 1.2
        self.search_speed_m_s: float = 0.8
        self.vertical_speed_m_s: float = 0.6
        self.max_yaw_rate_dps: float = 90.0

    def _resolve_sim_target(self) -> Tuple[float, float, float]:
        """AUV mevcut durumuna göre simülasyon hedef (x, y, irtifa) bilgisini alır."""
        nav = self.auv.nav
        return self.auv._resolve_active_target(nav.x, nav.y)

    def _post_telemetry(self, snapshot: Dict[str, Any]) -> None:
        """Opsiyonel GCS telemetri uç noktasına JSON gönderir; hataları yutar."""
        if not self.gcs_url:
            return
        url = f"{self.gcs_url}/api/telemetry"
        payload = json.dumps(snapshot).encode("utf-8")
        req = url_request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with url_request.urlopen(req, timeout=0.5):
                pass
        except (url_error.URLError, TimeoutError, OSError):
            pass

    def _build_frame_detections(self) -> List[Dict[str, Any]]:
        """Hedef karede arama yapılırken ardışık CV tespitleri üretir."""
        if self.auv.state != "SQUARE_SEARCH":
            return []
        if self.auv.target_record is not None:
            return []
        active_sq = self.auv.active_square
        if active_sq is None or active_sq.name != self.target_square:
            return []
        if not active_sq.contains(self.auv.nav.x, self.auv.nav.y):
            return []
        return [
            {
                "label": "target_object",
                "confidence": 0.93,
                "bbox": (290, 210, 350, 270),
            }
        ]

    def run(self, dt: float = 0.5, max_time_s: float = 600.0) -> Dict[str, Any]:
        """Tam görev simülasyonunu koşturur ve doğrulama metriklerini döner."""
        self.auv.set_finish_waypoint(5.0, 5.0)
        self.auv.start_mission()

        target_alt = self.auv.planner.target_altitude_m
        depth_m = max(0.5, self.seabed_depth_m - target_alt)
        altitude_m = max(0.1, self.seabed_depth_m - depth_m)
        heading_deg = 0.0

        alt_sq_errors: List[float] = []
        hdg_sq_errors: List[float] = []

        max_steps = int(math.ceil(max_time_s / dt)) + 2
        for _ in range(max_steps):
            if self.auv.state in ("COMPLETED", "ABORTED"):
                break

            state = self.auv.state
            tx, ty, desired_alt = self._resolve_sim_target()
            dist_to_target = math.hypot(tx - self.auv.nav.x, ty - self.auv.nav.y)
            desired_heading = _bearing_deg(self.auv.nav.x, self.auv.nav.y, tx, ty)

            if state == "SQUARE_SURFACE":
                active_sq = self.auv.active_square
                need_center = active_sq is not None and not active_sq.contains(
                    self.auv.nav.x, self.auv.nav.y
                )
                if need_center and active_sq is not None:
                    desired_heading = _bearing_deg(
                        self.auv.nav.x, self.auv.nav.y, active_sq.center_x, active_sq.center_y
                    )
                    hdg_err = _angle_error_deg(desired_heading, heading_deg)
                    max_delta = self.max_yaw_rate_dps * dt
                    heading_deg = (heading_deg + max(-max_delta, min(max_delta, hdg_err))) % 360.0
                    dist_c = math.hypot(
                        active_sq.center_x - self.auv.nav.x,
                        active_sq.center_y - self.auv.nav.y,
                    )
                    vx = min(self.search_speed_m_s, max(0.2, dist_c / dt))
                    vy = 0.0
                else:
                    # Kare içinde yatayda sabit kal, yüzeye çık
                    vx = 0.0
                    vy = 0.0
                    depth_m = max(0.1, depth_m - self.vertical_speed_m_s * dt)
                    altitude_m = max(0.1, self.seabed_depth_m - depth_m)
            elif state == "FINISH_SURFACE":
                # Varış dairesi içinde yatayda sabit kal, yüzeye çık
                vx = 0.0
                vy = 0.0
                depth_m = max(0.1, depth_m - self.vertical_speed_m_s * dt)
                altitude_m = max(0.1, self.seabed_depth_m - depth_m)
            else:
                # Önce güvenli dalış derinliğine in (ekstra yüzey çıkışı olmasın)
                desired_depth = max(0.5, self.seabed_depth_m - desired_alt)
                if depth_m < 1.0:
                    vx = 0.0
                    vy = 0.0
                    depth_m = min(desired_depth, depth_m + self.vertical_speed_m_s * dt)
                    altitude_m = max(0.1, self.seabed_depth_m - depth_m)
                else:
                    # Kapalı döngü kerteriz takibi
                    hdg_err = _angle_error_deg(desired_heading, heading_deg)
                    max_delta = self.max_yaw_rate_dps * dt
                    delta_hdg = max(-max_delta, min(max_delta, hdg_err))
                    heading_deg = (heading_deg + delta_hdg) % 360.0

                    # İleri hız (hedefe yaklaşırken yavaşla)
                    base_speed = (
                        self.search_speed_m_s
                        if state == "SQUARE_SEARCH"
                        else self.cruise_speed_m_s
                    )
                    if abs(hdg_err) > 45.0:
                        vx = base_speed * 0.35
                    else:
                        vx = min(base_speed, max(0.2, dist_to_target / dt))
                    vy = 0.0

                    # Kapalı döngü irtifa takibi (PID çıktısı + bitki sönümlemesi)
                    alt_cmd = float(self.auv.last_controls.get("auto_altitude_cmd", 0.0))
                    alt_err = desired_alt - altitude_m
                    dz = max(-0.25, min(0.25, -0.45 * alt_err - 0.05 * alt_cmd))
                    depth_m = max(0.5, min(self.seabed_depth_m - 0.3, depth_m + dz * dt))
                    altitude_m = max(0.1, self.seabed_depth_m - depth_m)

                    alt_sq_errors.append((desired_alt - altitude_m) ** 2)
                    if dist_to_target > 0.5:
                        hdg_sq_errors.append(_angle_error_deg(desired_heading, heading_deg) ** 2)

            is_surfaced = depth_m <= 0.25
            sensor_inputs: Dict[str, Any] = {
                "altitude_m": altitude_m,
                "altitude_confidence_pct": 98.0,
                "depth_m": depth_m,
                "heading_deg": heading_deg,
                "vx": vx,
                "vy": vy,
                "is_surfaced": is_surfaced,
                "battery_pct": 92.0,
                "battery_voltage": 15.8,
                "leak_detected": False,
                "temp_c": 34.0,
                "frame_detections": self._build_frame_detections(),
                "light_intensity_pct": 85,
            }

            snapshot = self.auv.step(sensor_inputs=sensor_inputs, dt=dt)
            self._post_telemetry(snapshot)

        alt_rmse = math.sqrt(sum(alt_sq_errors) / len(alt_sq_errors)) if alt_sq_errors else 0.0
        hdg_rmse = math.sqrt(sum(hdg_sq_errors) / len(hdg_sq_errors)) if hdg_sq_errors else 0.0

        remaining_s = max(0.0, self.auv.planner.mission_time_s - self.auv.mission_elapsed_s)
        final_score = self.auv.final_score or self.auv.score_tracker.compute_score(
            remaining_s, self.auv.planner.mission_time_s
        )

        return {
            "vehicle_name": "SUNGUR D",
            "category": "ILERI",
            "data_source": "SIMULATION",
            "target_square": self.target_square,
            "completed": self.auv.state == "COMPLETED",
            "final_state": self.auv.state,
            "elapsed_s": round(self.auv.mission_elapsed_s, 2),
            "trajectory_points": len(self.auv.nav.get_trajectory()),
            "trajectory_frozen": bool(self.auv.nav.trajectory_frozen),
            "altitude_rmse_m": round(alt_rmse, 4),
            "heading_rmse_deg": round(hdg_rmse, 4),
            "final_score": dict(final_score),
            "target_record": self.auv.target_record,
            "square_entry_events": list(self.auv.square_entry_events),
            "extra_surfacings": self.auv.extra_surfacings,
        }


def main(argv: Optional[List[str]] = None) -> int:
    """Komut satırından SUNGUR D SIL görev simülasyonunu çalıştırır."""
    parser = argparse.ArgumentParser(
        description="SUNGUR D — TEKNOFEST 2027 İleri Kategori 6-DOF SIL Görev Simülatörü"
    )
    parser.add_argument(
        "--config",
        default="config/mission_profile.yaml",
        help="Görev profili YAML dosya yolu.",
    )
    parser.add_argument(
        "--log-dir",
        default="logs",
        help="Simülasyon kara kutu log klasörü.",
    )
    parser.add_argument(
        "--target-square",
        default="Kare 2",
        help="Simüle edilen hedefin yerleştirileceği kare adı.",
    )
    parser.add_argument(
        "--gcs-url",
        default=None,
        help="Opsiyonel GCS sunucu URL'si (örn. http://127.0.0.1:8080).",
    )
    parser.add_argument(
        "--out-report",
        default=None,
        help="Doğrulama raporunun yazılacağı JSON dosya yolu.",
    )
    args = parser.parse_args(argv)

    sim = SungurDSILSimulator(
        config_path=args.config,
        log_dir=args.log_dir,
        target_square=args.target_square,
        gcs_url=args.gcs_url,
    )
    report = sim.run()

    if args.out_report:
        out_dir = os.path.dirname(os.path.abspath(args.out_report))
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)
        with open(args.out_report, "w", encoding="utf-8") as fh:
            json.dump(report, fh, indent=2, ensure_ascii=False)

    print(
        f"[SIL] completed={report['completed']} | state={report['final_state']} | "
        f"elapsed={report['elapsed_s']}s | GP={report['final_score']['gp']} | "
        f"total={report['final_score']['total']} | alt_rmse={report['altitude_rmse_m']}m"
    )
    return 0 if report["completed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
