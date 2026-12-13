"""SUNGUR D — TEKNOFEST 2027 İleri Kategori Non-Blocking Görev Ana Döngüsü."""

import inspect
import math
import os
import sys
from typing import Any, Dict, List, Optional, Set, Tuple

# Hem `python src/main.py` hem `from src.main import SungurDAUV` için güvenli yol ekleme
_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.dirname(_THIS_DIR)
if _REPO_ROOT not in sys.path:
    sys.path.insert(0, _REPO_ROOT)

try:
    from src.modules.communication import CommunicationSystem
    from src.modules.diagnostics import DiagnosticsSystem
    from src.modules.failsafe import FailsafeSystem
    from src.modules.logger import DataLogger
    from src.modules.mission_planner import MissionPlanner, ScoreTracker, SquareArea
    from src.modules.navigation import NavigationSystem
    from src.modules.path_planner import FieldBounds, PathPlanner
    from src.modules.pid_tuner import PIDTuner
    from src.modules.sonar import SonarSystem
    from src.modules.tracker import ObjectTracker
    from src.modules.vision import VisionSystem
except ImportError:  # pragma: no cover
    from modules.communication import CommunicationSystem
    from modules.diagnostics import DiagnosticsSystem
    from modules.failsafe import FailsafeSystem
    from modules.logger import DataLogger
    from modules.mission_planner import MissionPlanner, ScoreTracker, SquareArea
    from modules.navigation import NavigationSystem
    from modules.path_planner import FieldBounds, PathPlanner
    from modules.pid_tuner import PIDTuner
    from modules.sonar import SonarSystem
    from modules.tracker import ObjectTracker
    from modules.vision import VisionSystem


VALID_STATES = (
    "PREP",
    "TRANSIT_TO_SQUARE",
    "SQUARE_SEARCH",
    "SQUARE_SURFACE",
    "GPS_FIX_SURFACE",
    "TRANSIT_TO_FINISH",
    "FINISH_SURFACE",
    "COMPLETED",
    "ABORTED",
)


def _get_field(obj: Any, key: str, default: Any = None) -> Any:
    """Sözlük veya nesneden güvenli alan okuma yardımcısı."""
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


def _compute_bearing_deg(x1: float, y1: float, x2: float, y2: float) -> float:
    """İki yerel (x, y) noktası arasındaki kerteriz açısını (0-360 derece) döner."""
    dx = x2 - x1
    dy = y2 - y1
    if abs(dx) < 1e-9 and abs(dy) < 1e-9:
        return 0.0
    angle = math.degrees(math.atan2(dy, dx))
    return angle % 360.0


class SungurDAUV:
    """
    SUNGUR D — TEKNOFEST 2027 İleri Kategori Otonom Sualtı Aracı Ana Kontrolcüsü.
    Tamamen non-blocking, tick tabanlı sonlu durum makinesi (FSM) mimarisi.
    """

    def __init__(
        self,
        config_path: str = "config/mission_profile.yaml",
        sim_mode: bool = False,
        log_dir: str = "logs",
    ) -> None:
        self.config_path = config_path
        self.sim_mode = sim_mode
        self.log_dir = log_dir

        self.planner = MissionPlanner(config_path=config_path)
        self.score_tracker = ScoreTracker()

        self.nav = NavigationSystem(
            origin_lat=self.planner.origin_lat,
            origin_lon=self.planner.origin_lon,
        )
        self.pid = PIDTuner()
        bounds = FieldBounds(
            x_min=self.planner.field_bounds.get("x_min", 0.0),
            x_max=self.planner.field_bounds.get("x_max", 50.0),
            y_min=self.planner.field_bounds.get("y_min", 0.0),
            y_max=self.planner.field_bounds.get("y_max", 30.0),
            separator_margin_m=self.planner.field_bounds.get("separator_margin_m", 1.0),
        )
        self.path_planner = PathPlanner(bounds)
        self.sonar = SonarSystem(sim_mode=sim_mode)
        self.vision = VisionSystem(sim_mode=sim_mode)
        self.tracker = ObjectTracker(min_confirmations=3)
        self.comms = CommunicationSystem(category="ILERI", vehicle_name="SUNGUR D")
        self.failsafe = FailsafeSystem()
        self.diagnostics = DiagnosticsSystem(category="ILERI")
        self.logger = DataLogger(
            log_dir=log_dir,
            mode="SIM" if sim_mode else "REAL",
            vehicle_name="SUNGUR D",
            category="ILERI",
        )

        # FSM ve zamanlayıcı durumu
        self.state: str = "PREP"
        self.mission_active: bool = False
        self.prep_elapsed_s: float = 0.0
        self.mission_elapsed_s: float = 0.0
        self.tick_count: int = 0

        # Arama & hedef takibi
        self.active_square: Optional[SquareArea] = None
        self.current_search_waypoints: List[Tuple[float, float]] = []
        self.search_wp_index: int = 0
        self.entered_squares: Set[str] = set()
        self.square_entry_events: List[Dict[str, Any]] = []
        self.target_record: Optional[Dict[str, Any]] = None
        self.events: List[Dict[str, Any]] = []

        # GPS yüzey çıkış istatistikleri
        self.extra_surfacings: int = 0
        self.extra_surface_time_s: float = 0.0
        self.final_score: Optional[Dict[str, Any]] = None
        self.last_controls: Dict[str, float] = {"auto_altitude_cmd": 0.0, "auto_heading_cmd": 0.0}

    def run_preflight(self, sensor_status: Optional[Dict[str, Any]] = None) -> Any:
        """Görev öncesi sensör ve sistem sağlık kontrolünü çalıştırır."""
        status = sensor_status if sensor_status is not None else {}
        return self.diagnostics.run_preflight_check(status)

    def set_finish_waypoint(
        self,
        x: float,
        y: float,
        lat: Optional[float] = None,
        lon: Optional[float] = None,
    ) -> bool:
        """
        Hakem tarafından verilen Varış Noktasını PREP aşamasında comms üzerinden enjekte eder.
        Otonom görev başladıktan sonra (AUTONOMOUS) komut reddedilir.
        """
        if self.state != "PREP":
            return False

        cmd = {
            "type": "SET_FINISH_POINT",
            "x": float(x),
            "y": float(y),
            "lat": lat,
            "lon": lon,
        }
        accepted = self.comms.receive_command(cmd)
        if isinstance(accepted, dict):
            is_ok = bool(accepted.get("accepted", accepted.get("ok", True)))
        elif isinstance(accepted, tuple):
            is_ok = bool(accepted[0])
        elif accepted is False:
            is_ok = False
        else:
            is_ok = True

        if not is_ok:
            return False

        self.planner.set_finish_point(x=x, y=y, lat=lat, lon=lon, radius_m=4.0)
        self._emit_event("FINISH_POINT_SET", {"x": float(x), "y": float(y), "lat": lat, "lon": lon})
        return True

    def start_mission(self) -> bool:
        """
        PREP -> TRANSIT_TO_SQUARE geçişini yapar.
        Haberleşmeyi AUTONOMOUS (yalnızca telemetri) moduna kilitler ve 600s sayacını başlatır.
        """
        if self.state != "PREP":
            return False

        self.comms.set_mode("AUTONOMOUS")
        self.mission_elapsed_s = 0.0
        self.mission_active = True
        self.final_score = None
        next_sq = self.planner.get_next_square()
        self.state = "TRANSIT_TO_SQUARE" if next_sq is not None else "TRANSIT_TO_FINISH"
        self._emit_event("MISSION_STARTED", {"state": self.state})
        return True

    def abort_mission(self, reason: str = "OPERATOR_ABORT") -> Dict[str, Any]:
        """Görevi derhal iptal eder, kill-switch tetikler, haberleşmeyi açar ve özet log yazar."""
        self.state = "ABORTED"
        self.mission_active = False
        self.failsafe.kill_switch()
        self.comms.set_mode("PREP")
        self._emit_event("MISSION_ABORTED", {"reason": reason})
        self._safe_log_fault(reason)
        self._safe_write_summary()
        return {
            "state": self.state,
            "reason": reason,
            "elapsed_s": round(self.mission_elapsed_s, 2),
        }

    def step(self, sensor_inputs: Optional[Dict[str, Any]] = None, dt: float = 0.1) -> Dict[str, Any]:
        """Tek bir non-blocking kontrol döngüsü adımı (tick) icra eder."""
        inputs = sensor_inputs or {}
        self.tick_count += 1
        self.failsafe.watchdog_reset()

        if self.state in ("COMPLETED", "ABORTED"):
            return self._build_snapshot(nav_state=self._read_nav_state())

        if self.state == "PREP":
            self.prep_elapsed_s += dt
            nav_state = self._update_navigation_from_inputs(inputs, dt)
            snapshot = self._build_snapshot(nav_state=nav_state)
            self._publish_and_log(snapshot, nav_state)
            return snapshot

        # Görev aktif: 600 saniye sayacını ilerlet
        self.mission_elapsed_s += dt
        remaining_s = max(0.0, self.planner.mission_time_s - self.mission_elapsed_s)

        if self.mission_elapsed_s >= self.planner.mission_time_s:
            self.nav.freeze_trajectory()
            self.state = "COMPLETED"
            self.mission_active = False
            self.final_score = self.score_tracker.compute_score(0.0, self.planner.mission_time_s)
            self._emit_event("MISSION_TIMEOUT", {"elapsed_s": round(self.mission_elapsed_s, 2)})
            self._safe_write_summary()
            nav_state = self._read_nav_state()
            snapshot = self._build_snapshot(nav_state=nav_state)
            self._publish_and_log(snapshot, nav_state)
            return snapshot

        # Sensör ve navigasyon güncellemesi
        nav_state = self._update_navigation_from_inputs(inputs, dt)
        x = float(nav_state["x"])
        y = float(nav_state["y"])
        depth_m = float(nav_state["depth_m"])
        altitude_m = float(nav_state["altitude_m"])
        heading_deg = float(nav_state["heading_deg"])

        # Failsafe sistem bütünlüğü kontrolü
        integrity_ok, integrity_msg = self._check_failsafe_integrity(inputs)
        if not integrity_ok:
            self.abort_mission(reason=f"FAILSAFE_INTEGRITY: {integrity_msg}")
            return self._build_snapshot(nav_state=nav_state)

        # Kare giriş kontrolü ve otomatik Kare Giriş Bildirimi (+5 bonus)
        inside_square = self._check_square_entry(x, y)

        # Yüzeye çıkış ve GPS limiti kontrolü
        is_surfaced = bool(inputs.get("is_surfaced", depth_m <= 0.25))
        fp = self.planner.finish_point
        inside_finish = bool(self.nav.is_within_radius(fp.x, fp.y, radius_m=fp.radius_m))
        inside_mission_zone = (inside_square is not None) or inside_finish

        surface_status = self.failsafe.update_surface_state(
            is_surfaced=is_surfaced,
            dt=dt,
            inside_mission_zone=inside_mission_zone,
        )
        limit_exceeded = self._parse_surface_status(surface_status)
        if limit_exceeded:
            self._handle_parkour_reset()
            snapshot = self._build_snapshot(nav_state=nav_state)
            self._publish_and_log(snapshot, nav_state)
            return snapshot

        # Hedef nokta ve Oto İrtifa / Oto Kerteriz PID hesaplamaları
        target_x, target_y, target_alt = self._resolve_active_target(x, y)
        target_heading = _compute_bearing_deg(x, y, target_x, target_y)
        alt_cmd = float(self.pid.compute_auto_altitude(target_alt, altitude_m, dt))
        hdg_cmd = float(self.pid.compute_auto_heading(target_heading, heading_deg, dt))
        self.last_controls = {
            "auto_altitude_cmd": round(alt_cmd, 4),
            "auto_heading_cmd": round(hdg_cmd, 4),
            "target_altitude_m": target_alt,
            "target_heading_deg": round(target_heading, 2),
        }

        # Non-blocking FSM durum geçişleri
        self._step_fsm(
            x=x,
            y=y,
            depth_m=depth_m,
            heading_deg=heading_deg,
            is_surfaced=is_surfaced,
            inside_square=inside_square,
            inputs=inputs,
            remaining_s=remaining_s,
        )

        snapshot = self._build_snapshot(nav_state=nav_state)
        self._publish_and_log(snapshot, nav_state)
        return snapshot

    def _update_navigation_from_inputs(self, inputs: Dict[str, Any], dt: float) -> Dict[str, Any]:
        """Sonar irtifa filtresi ve NavigationSystem sensör güncellemesini çalıştırır."""
        raw_alt = float(inputs.get("altitude_m", self.planner.target_altitude_m))
        alt_conf = float(inputs.get("altitude_confidence_pct", 100.0))
        sonar_res = self.sonar.read_altitude(raw_alt, alt_conf)
        if hasattr(sonar_res, "altitude_m"):
            filtered_alt = float(sonar_res.altitude_m) if getattr(sonar_res, "valid", True) else raw_alt
        elif isinstance(sonar_res, dict):
            filtered_alt = float(sonar_res.get("altitude_m", raw_alt))
        elif sonar_res is None:
            filtered_alt = raw_alt
        else:
            filtered_alt = float(sonar_res)

        heading_deg = float(inputs.get("heading_deg", 0.0))
        depth_m = float(inputs.get("depth_m", 1.5))
        vx = float(inputs.get("vx", 0.0))
        vy = float(inputs.get("vy", 0.0))
        gps_fix = inputs.get("gps_fix")

        self.nav.update_sensors(
            heading_deg=heading_deg,
            altitude_m=filtered_alt,
            depth_m=depth_m,
            vx=vx,
            vy=vy,
            gps_fix=gps_fix,
            dt=dt,
        )
        return self._read_nav_state()

    def _read_nav_state(self) -> Dict[str, Any]:
        """NavigationSystem durumunu standart sözlük formatına dönüştürür."""
        raw = self.nav.get_state()
        return {
            "x": float(_get_field(raw, "x", 0.0)),
            "y": float(_get_field(raw, "y", 0.0)),
            "lat": float(_get_field(raw, "lat", self.planner.origin_lat)),
            "lon": float(_get_field(raw, "lon", self.planner.origin_lon)),
            "depth_m": float(_get_field(raw, "depth_m", _get_field(raw, "depth", 0.0))),
            "altitude_m": float(_get_field(raw, "altitude_m", _get_field(raw, "altitude", 0.0))),
            "heading_deg": float(_get_field(raw, "heading_deg", _get_field(raw, "heading", 0.0))),
            "vx": float(_get_field(raw, "vx", 0.0)),
            "vy": float(_get_field(raw, "vy", 0.0)),
        }

    def _check_failsafe_integrity(self, inputs: Dict[str, Any]) -> Tuple[bool, str]:
        """FailsafeSystem.check_integrity metodunu imzasına uyumlu şekilde çağırır."""
        sig = inspect.signature(self.failsafe.check_integrity)
        kwargs: Dict[str, Any] = {}
        mapping = {
            "leak_detected": bool(inputs.get("leak_detected", False)),
            "battery_pct": float(inputs.get("battery_pct", 100.0)),
            "battery_voltage": float(inputs.get("battery_voltage", 16.0)),
            "depth_m": float(inputs.get("depth_m", 1.5)),
            "temp_c": float(inputs.get("temp_c", 35.0)),
            "temperature_c": float(inputs.get("temp_c", 35.0)),
        }
        for param_name in sig.parameters:
            if param_name in mapping:
                kwargs[param_name] = mapping[param_name]

        result = self.failsafe.check_integrity(**kwargs)
        if isinstance(result, tuple):
            return bool(result[0]), str(result[1]) if len(result) > 1 else ""
        if isinstance(result, dict):
            ok = bool(result.get("ok", result.get("healthy", True)))
            return ok, str(result.get("message", result.get("reason", "")))
        return bool(result), ""

    def _parse_surface_status(self, status: Any) -> bool:
        """Failsafe yüzey çıkış durumunu ayrıştırır ve limit aşımı olup olmadığını döner."""
        if isinstance(status, dict):
            self.extra_surfacings = int(
                status.get("extra_surfacings", status.get("surface_count", self.extra_surfacings))
            )
            self.extra_surface_time_s = float(
                status.get("extra_surface_time_s", status.get("surface_time_s", self.extra_surface_time_s))
            )
            return bool(
                status.get("limit_exceeded", status.get("reset_required", status.get("parkour_reset", False)))
            )
        if isinstance(status, tuple):
            return bool(status[0])
        return bool(status)

    def _check_square_entry(self, x: float, y: float) -> Optional[SquareArea]:
        """Aracın kare alanlarından birine girdiğini tespit eder ve Kare Giriş Bildirimi üretir."""
        for sq in self.planner.get_squares():
            if sq.contains(x, y):
                if sq.name not in self.entered_squares:
                    self.entered_squares.add(sq.name)
                    event = {
                        "square": sq.name,
                        "entry_time_s": round(self.mission_elapsed_s, 2),
                    }
                    self.square_entry_events.append(event)
                    self.score_tracker.record_square_entry(sq.name)
                    self._emit_event("KARE_GIRIS_BILDIRIMI", event)
                return sq
        return None

    def _handle_parkour_reset(self) -> None:
        """GPS yüzeye çıkış limiti aşıldığında 600s sayacı durdurmadan parkuru sıfırlar."""
        reset_info = self.planner.reset_parkour(keep_timer=True)
        self.score_tracker.reset_parkour_scores()
        self.entered_squares.clear()
        self.active_square = None
        self.current_search_waypoints = []
        self.search_wp_index = 0
        self.tracker.reset()
        self.state = "TRANSIT_TO_SQUARE"
        self._emit_event(
            "PARKOUR_RESET",
            {
                "reason": "GPS_SURFACE_LIMIT_EXCEEDED",
                "elapsed_s": round(self.mission_elapsed_s, 2),
                "reset_count": reset_info["reset_count"],
                "keep_timer": True,
            },
        )

    def _resolve_active_target(self, x: float, y: float) -> Tuple[float, float, float]:
        """Mevcut FSM durumuna göre aktif (hedef_x, hedef_y, hedef_irtifa) değerlerini döner."""
        if self.state == "SQUARE_SEARCH" and self.current_search_waypoints:
            idx = min(self.search_wp_index, len(self.current_search_waypoints) - 1)
            wp = self.current_search_waypoints[idx]
            if isinstance(wp, dict):
                return (
                    float(wp.get("x", x)),
                    float(wp.get("y", y)),
                    float(wp.get("altitude_m", self.planner.target_altitude_m)),
                )
            return float(wp[0]), float(wp[1]), self.planner.target_altitude_m

        if self.state == "TRANSIT_TO_SQUARE":
            sq = self.planner.get_next_square()
            if sq is not None:
                return sq.center_x, sq.center_y, self.planner.target_altitude_m

        if self.state in ("TRANSIT_TO_FINISH", "FINISH_SURFACE"):
            fp = self.planner.finish_point
            return fp.x, fp.y, self.planner.target_altitude_m

        return x, y, self.planner.target_altitude_m

    def _step_fsm(
        self,
        x: float,
        y: float,
        depth_m: float,
        heading_deg: float,
        is_surfaced: bool,
        inside_square: Optional[SquareArea],
        inputs: Dict[str, Any],
        remaining_s: float,
    ) -> None:
        """Tek adımda FSM durum geçişlerini ilgili durum işleyicisine yönlendirir."""
        if self.state == "TRANSIT_TO_SQUARE":
            self._handle_transit_to_square(x, y, inputs)
        elif self.state == "SQUARE_SEARCH":
            self._handle_square_search(x, y, depth_m, heading_deg, inputs)
        elif self.state == "SQUARE_SURFACE":
            self._handle_square_surface(x, y, is_surfaced, inside_square)
        elif self.state == "GPS_FIX_SURFACE":
            self._handle_gps_fix_surface(is_surfaced, inputs)
        elif self.state == "TRANSIT_TO_FINISH":
            self._handle_transit_to_finish(inputs)
        elif self.state == "FINISH_SURFACE":
            self._handle_finish_surface(is_surfaced, remaining_s)

    def _handle_transit_to_square(self, x: float, y: float, inputs: Dict[str, Any]) -> None:
        if inputs.get("request_gps_fix"):
            self.state = "GPS_FIX_SURFACE"
            return

        next_sq = self.planner.get_next_square()
        if next_sq is None:
            self.state = "TRANSIT_TO_FINISH"
            return

        if next_sq.contains(x, y):
            self.active_square = next_sq
            pattern = self.path_planner.generate_square_search_pattern(
                center=(next_sq.center_x, next_sq.center_y),
                size_m=next_sq.size_m,
                swath_m=self.planner.swath_m,
                altitude_m=self.planner.target_altitude_m,
            )
            self.current_search_waypoints = (
                list(pattern) if pattern else [(next_sq.center_x, next_sq.center_y)]
            )
            self.search_wp_index = 0
            self.tracker.reset()
            self.vision.set_light_intensity(int(inputs.get("light_intensity_pct", 80)))
            self.state = "SQUARE_SEARCH"
            self._emit_event("SQUARE_SEARCH_STARTED", {"square": next_sq.name})

    def _handle_square_search(
        self, x: float, y: float, depth_m: float, heading_deg: float, inputs: Dict[str, Any]
    ) -> None:
        self._process_vision_in_square(x, y, depth_m, heading_deg, inputs)

        if self.current_search_waypoints and self.search_wp_index < len(self.current_search_waypoints):
            wp = self.current_search_waypoints[self.search_wp_index]
            wx = float(wp["x"]) if isinstance(wp, dict) else float(wp[0])
            wy = float(wp["y"]) if isinstance(wp, dict) else float(wp[1])
            if math.hypot(x - wx, y - wy) <= 0.8:
                self.search_wp_index += 1

        search_done = (
            bool(inputs.get("search_complete", False))
            or self.search_wp_index >= len(self.current_search_waypoints)
        )
        if search_done:
            self.state = "SQUARE_SURFACE"

    def _handle_square_surface(
        self, x: float, y: float, is_surfaced: bool, inside_square: Optional[SquareArea]
    ) -> None:
        target_sq = self.active_square or inside_square
        if is_surfaced and target_sq is not None and target_sq.contains(x, y):
            self.planner.mark_square_visited(target_sq.name)
            self.score_tracker.record_square_surfaced(target_sq.name)
            self._emit_event(
                "SQUARE_SURFACED",
                {"square": target_sq.name, "time_s": round(self.mission_elapsed_s, 2)},
            )
            self.active_square = None
            self.current_search_waypoints = []
            self.search_wp_index = 0
            self.state = (
                "TRANSIT_TO_SQUARE"
                if self.planner.get_next_square() is not None
                else "TRANSIT_TO_FINISH"
            )

    def _handle_gps_fix_surface(self, is_surfaced: bool, inputs: Dict[str, Any]) -> None:
        if is_surfaced and inputs.get("gps_fix") is not None:
            self._emit_event("GPS_FIX_ACQUIRED", {"time_s": round(self.mission_elapsed_s, 2)})
            self.state = (
                "TRANSIT_TO_SQUARE"
                if self.planner.get_next_square() is not None
                else "TRANSIT_TO_FINISH"
            )

    def _handle_transit_to_finish(self, inputs: Dict[str, Any]) -> None:
        if inputs.get("request_gps_fix"):
            self.state = "GPS_FIX_SURFACE"
            return

        fp = self.planner.finish_point
        if self.nav.is_within_radius(fp.x, fp.y, radius_m=fp.radius_m):
            self.state = "FINISH_SURFACE"

    def _handle_finish_surface(self, is_surfaced: bool, remaining_s: float) -> None:
        fp = self.planner.finish_point
        if is_surfaced and self.nav.is_within_radius(fp.x, fp.y, radius_m=fp.radius_m):
            self.nav.freeze_trajectory()
            self.score_tracker.record_finish_surfaced(
                extra_surfacings=self.extra_surfacings,
                gps_mode=self.planner.gps_mode,
            )
            self.state = "COMPLETED"
            self.mission_active = False
            self.final_score = self.score_tracker.compute_score(
                remaining_s, self.planner.mission_time_s
            )
            self._emit_event(
                "MISSION_COMPLETED",
                {"elapsed_s": round(self.mission_elapsed_s, 2), "score": self.final_score},
            )
            self._safe_write_summary()

    def _process_vision_in_square(
        self,
        x: float,
        y: float,
        depth_m: float,
        heading_deg: float,
        inputs: Dict[str, Any],
    ) -> None:
        """Kare araması sırasında görüntü işleme ve ardışık onaylı hedef takibi yapar."""
        frame_detections = inputs.get("frame_detections", [])
        vehicle_pose = {"x": x, "y": y, "depth_m": depth_m, "heading_deg": heading_deg}
        squares_payload = [sq.to_dict() for sq in self.planner.get_squares()]

        vision_out = self.vision.process_frame(frame_detections, vehicle_pose, squares_payload)
        if not vision_out:
            self.tracker.update(None)
            return

        detection = vision_out[0] if isinstance(vision_out, list) else vision_out
        if isinstance(detection, dict) and not detection.get("detected", True):
            self.tracker.update(None)
            return

        track_out = self.tracker.update(detection)
        confirmed = bool(
            _get_field(track_out, "confirmed", False)
            or _get_field(track_out, "locked", False)
            or _get_field(track_out, "is_locked", False)
        )
        if confirmed and self.target_record is None:
            world_x = float(_get_field(detection, "world_x", x))
            world_y = float(_get_field(detection, "world_y", y))
            sq_name = _get_field(detection, "square", None)
            if not sq_name:
                sq_name = self.active_square.name if self.active_square else "Bilinmiyor"
            confidence = float(_get_field(detection, "confidence", 0.9))
            bbox = _get_field(detection, "bbox", None)

            self.target_record = {
                "timestamp_s": round(self.mission_elapsed_s, 2),
                "world_x": round(world_x, 3),
                "world_y": round(world_y, 3),
                "square": sq_name,
                "confidence": round(confidence, 3),
                "bbox": bbox,
            }
            self.score_tracker.record_target_detection(correct_square=True, logged=True)
            self._emit_event("TESPIT_KAYDI", self.target_record)

    def _emit_event(self, event_type: str, data: Dict[str, Any]) -> None:
        """Zaman damgalı olay kaydı ekler."""
        self.events.append(
            {
                "type": event_type,
                "time_s": round(self.mission_elapsed_s, 2),
                "data": data,
            }
        )

    def _build_snapshot(self, nav_state: Dict[str, Any]) -> Dict[str, Any]:
        """Telemetri, puan, olay ve kontrol çıktılarını içeren tekil durum paketi döner."""
        remaining_s = max(0.0, self.planner.mission_time_s - self.mission_elapsed_s)
        score = self.final_score or self.score_tracker.compute_score(
            remaining_s, self.planner.mission_time_s
        )
        trajectory = self.nav.get_trajectory()
        return {
            "vehicle_name": "SUNGUR D",
            "category": "ILERI",
            "state": self.state,
            "mission_active": self.mission_active,
            "elapsed_s": round(self.mission_elapsed_s, 2),
            "remaining_s": round(remaining_s, 2),
            "nav": nav_state,
            "controls": dict(self.last_controls),
            "trajectory": trajectory,
            "squares": [sq.to_dict() for sq in self.planner.get_squares()],
            "finish_point": self.planner.finish_point.to_dict(),
            "gps_surface": {
                "count": self.extra_surfacings,
                "max_count": 5,
                "time_s": round(self.extra_surface_time_s, 2),
                "max_time_s": 60.0,
            },
            "square_entry_events": list(self.square_entry_events),
            "target_record": self.target_record,
            "score": score,
            "events": list(self.events[-20:]),
        }

    def _publish_and_log(self, snapshot: Dict[str, Any], nav_state: Dict[str, Any]) -> None:
        """Telemetri paketini comms üzerinden yollar ve kara kutuya kaydeder."""
        self.comms.send_telemetry(snapshot)
        try:
            sig = inspect.signature(self.logger.log_state)
            params = list(sig.parameters.keys())
            if len(params) == 1:
                self.logger.log_state(snapshot)
            else:
                kwargs: Dict[str, Any] = {}
                mapping = {
                    "state": self.state,
                    "depth": nav_state["depth_m"],
                    "depth_m": nav_state["depth_m"],
                    "altitude_m": nav_state["altitude_m"],
                    "heading": nav_state["heading_deg"],
                    "heading_deg": nav_state["heading_deg"],
                    "x": nav_state["x"],
                    "y": nav_state["y"],
                    "mission_active": self.mission_active,
                    "payload": snapshot,
                    "telemetry": snapshot,
                }
                for p in params:
                    if p in mapping:
                        kwargs[p] = mapping[p]
                self.logger.log_state(**kwargs)
        except Exception:
            pass

    def _safe_log_fault(self, reason: str) -> None:
        """Arıza kaydını DataLogger.log_fault üzerinden güvenli şekilde yazar."""
        try:
            self.logger.log_fault(reason)
        except TypeError:
            try:
                self.logger.log_fault("ABORT", reason)
            except Exception:
                pass
        except Exception:
            pass

    def _safe_write_summary(self) -> None:
        """Görev özetini DataLogger.write_summary üzerinden güvenli şekilde yazar."""
        try:
            self.logger.write_summary()
        except Exception:
            pass


if __name__ == "__main__":
    auv = SungurDAUV(sim_mode=False)
    print(f"[SUNGUR D] Hazır | Durum: {auv.state} | Kategori: TEKNOFEST 2027 İleri Kategori")
