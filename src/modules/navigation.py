"""AUV kinematics, dead reckoning, WGS84 conversion, and sensor fusion."""

import math
import time
from typing import Dict, List, Optional, Tuple

try:
    from .kalman_filter import KalmanFilter
except ImportError:
    from kalman_filter import KalmanFilter

METERS_PER_DEGREE_LAT = 111320.0


class NavigationSystem:
    """Underwater navigation system with NED dead reckoning and GPS fusion.

    Maintains local NED coordinates ``(x, y)`` in meters (North, East),
    WGS84 coordinates ``(lat, lon)``, Kalman-smoothed ``depth_m`` and
    ``altitude_m``, heading in ``[0, 360)``, velocity, and a freezable
    mission trajectory log.
    """

    def __init__(
        self,
        origin_lat: float = 37.0123,
        origin_lon: float = 27.4210,
    ) -> None:
        self.origin_lat = float(origin_lat)
        self.origin_lon = float(origin_lon)

        self.x = 0.0
        self.y = 0.0
        self.lat = self.origin_lat
        self.lon = self.origin_lon
        self.depth_m = 0.0
        self.altitude_m = 0.0
        self.heading_deg = 0.0
        self.vx = 0.0
        self.vy = 0.0
        self.speed_m_s = 0.0

        self.trajectory: List[Dict[str, object]] = []
        self.trajectory_frozen = False

        self._altitude_kf = KalmanFilter(
            process_variance=1e-3,
            measurement_variance=5e-2,
            initial_value=0.0,
            max_innovation=3.0,
        )
        self._depth_kf = KalmanFilter(
            process_variance=1e-3,
            measurement_variance=5e-2,
            initial_value=0.0,
            max_innovation=3.0,
        )
        self._filters_initialized = False

    def _meters_per_degree_lon(self) -> float:
        cos_lat = max(abs(math.cos(math.radians(self.origin_lat))), 1e-6)
        return METERS_PER_DEGREE_LAT * cos_lat

    def local_to_wgs84(self, x: float, y: float) -> Tuple[float, float]:
        """Convert local NED meters ``(x=North, y=East)`` to ``(lat, lon)``."""
        lat = self.origin_lat + float(x) / METERS_PER_DEGREE_LAT
        lon = self.origin_lon + float(y) / self._meters_per_degree_lon()
        return (lat, lon)

    def wgs84_to_local(self, lat: float, lon: float) -> Tuple[float, float]:
        """Convert WGS84 ``(lat, lon)`` to local NED meters ``(x=North, y=East)``."""
        x = (float(lat) - self.origin_lat) * METERS_PER_DEGREE_LAT
        y = (float(lon) - self.origin_lon) * self._meters_per_degree_lon()
        return (x, y)

    def update_sensors(
        self,
        heading_deg: float,
        altitude_m: float,
        depth_m: float,
        vx: float = 0.0,
        vy: float = 0.0,
        gps_fix: Optional[Tuple[float, float]] = None,
        dt: float = 0.1,
        timestamp: Optional[float] = None,
    ) -> Dict[str, object]:
        """Update navigation state from IMU/DVL/altimeter/depth and optional GPS.

        When submerged (``gps_fix is None``), dead-reckons local NED position
        by rotating body-frame velocities ``(vx=surge, vy=sway)`` by
        ``heading_deg``. When ``gps_fix=(lat, lon)`` is provided, fuses the
        fix into both local and WGS84 coordinates.
        """
        step_dt = max(0.0, float(dt))
        self.heading_deg = float(heading_deg) % 360.0
        self.vx = float(vx)
        self.vy = float(vy)
        self.speed_m_s = math.hypot(self.vx, self.vy)

        heading_rad = math.radians(self.heading_deg)
        v_north = self.vx * math.cos(heading_rad) - self.vy * math.sin(heading_rad)
        v_east = self.vx * math.sin(heading_rad) + self.vy * math.cos(heading_rad)
        self.x += v_north * step_dt
        self.y += v_east * step_dt

        if gps_fix is not None:
            gps_lat = float(gps_fix[0])
            gps_lon = float(gps_fix[1])
            self.x, self.y = self.wgs84_to_local(gps_lat, gps_lon)
            self.lat = gps_lat
            self.lon = gps_lon
        else:
            self.lat, self.lon = self.local_to_wgs84(self.x, self.y)

        raw_alt = float(altitude_m)
        raw_depth = float(depth_m)
        if not self._filters_initialized:
            self._altitude_kf.reset(raw_alt)
            self._depth_kf.reset(raw_depth)
            self.altitude_m = raw_alt
            self.depth_m = raw_depth
            self._filters_initialized = True
        else:
            self.altitude_m = self._altitude_kf.update(raw_alt, dt=step_dt)
            self.depth_m = self._depth_kf.update(raw_depth, dt=step_dt)

        ts = time.time() if timestamp is None else float(timestamp)
        if not self.trajectory_frozen:
            self.trajectory.append(
                {
                    "timestamp": ts,
                    "x": self.x,
                    "y": self.y,
                    "lat": self.lat,
                    "lon": self.lon,
                    "altitude_m": self.altitude_m,
                    "depth_m": self.depth_m,
                    "heading_deg": self.heading_deg,
                    "is_final": False,
                }
            )

        return self.get_state()

    def freeze_trajectory(self, timestamp: Optional[float] = None) -> Dict[str, object]:
        """Freeze trajectory logging and mark the final recorded point."""
        if self.trajectory:
            final_point = self.trajectory[-1]
            final_point["is_final"] = True
            if timestamp is not None:
                final_point["timestamp"] = float(timestamp)
        else:
            ts = time.time() if timestamp is None else float(timestamp)
            final_point = {
                "timestamp": ts,
                "x": self.x,
                "y": self.y,
                "lat": self.lat,
                "lon": self.lon,
                "altitude_m": self.altitude_m,
                "depth_m": self.depth_m,
                "heading_deg": self.heading_deg,
                "is_final": True,
            }
            self.trajectory.append(final_point)

        self.trajectory_frozen = True
        return dict(final_point)

    def get_state(self) -> Dict[str, object]:
        """Return a snapshot dictionary of the current navigation state."""
        return {
            "x": self.x,
            "y": self.y,
            "lat": self.lat,
            "lon": self.lon,
            "depth_m": self.depth_m,
            "altitude_m": self.altitude_m,
            "heading_deg": self.heading_deg,
            "vx": self.vx,
            "vy": self.vy,
            "speed_m_s": self.speed_m_s,
            "trajectory_frozen": self.trajectory_frozen,
        }

    def get_trajectory(self) -> List[Dict[str, object]]:
        """Return a copy of the recorded trajectory points."""
        return [dict(point) for point in self.trajectory]

    def distance_to(self, target_x: float, target_y: float) -> float:
        """Compute Euclidean distance in meters from current position to target."""
        return math.hypot(float(target_x) - self.x, float(target_y) - self.y)

    def is_within_radius(
        self,
        target_x: float,
        target_y: float,
        radius_m: float = 4.0,
    ) -> bool:
        """Return True if the vehicle is within ``radius_m`` meters of target."""
        return self.distance_to(target_x, target_y) <= float(radius_m)
