"""Geofenced path planning, square search patterns, and velocity smoothing."""

from dataclasses import dataclass
import math
from typing import Dict, List, Optional, Tuple


@dataclass
class FieldBounds:
    """Competition field geofence with inward separator safety buffer."""

    x_min: float = 0.0
    x_max: float = 30.0
    y_min: float = 0.0
    y_max: float = 30.0
    separator_margin_m: float = 1.0

    def _safe_limits(self) -> Tuple[float, float, float, float]:
        margin = max(0.0, float(self.separator_margin_m))
        safe_x_min = self.x_min + margin
        safe_x_max = self.x_max - margin
        if safe_x_min > safe_x_max:
            mid_x = (self.x_min + self.x_max) / 2.0
            safe_x_min = mid_x
            safe_x_max = mid_x

        safe_y_min = self.y_min + margin
        safe_y_max = self.y_max - margin
        if safe_y_min > safe_y_max:
            mid_y = (self.y_min + self.y_max) / 2.0
            safe_y_min = mid_y
            safe_y_max = mid_y

        return (safe_x_min, safe_x_max, safe_y_min, safe_y_max)

    def is_inside(self, x: float, y: float) -> bool:
        """Return True if ``(x, y)`` is strictly inside the safe buffered bounds."""
        safe_x_min, safe_x_max, safe_y_min, safe_y_max = self._safe_limits()
        px = float(x)
        py = float(y)
        return safe_x_min <= px <= safe_x_max and safe_y_min <= py <= safe_y_max

    def clamp(self, x: float, y: float) -> Tuple[float, float]:
        """Clamp ``(x, y)`` strictly inside the safe buffered field bounds."""
        safe_x_min, safe_x_max, safe_y_min, safe_y_max = self._safe_limits()
        clamped_x = min(max(float(x), safe_x_min), safe_x_max)
        clamped_y = min(max(float(y), safe_y_min), safe_y_max)
        return (clamped_x, clamped_y)


class PathPlanner:
    """Geofenced trajectory generator for smooth transits and seabed search."""

    def __init__(self, bounds: Optional[FieldBounds] = None) -> None:
        self.bounds = bounds if bounds is not None else FieldBounds()

    def generate_smooth_path(
        self,
        start_point: Tuple[float, float],
        end_point: Tuple[float, float],
        control_point: Optional[Tuple[float, float]] = None,
        steps: int = 10,
    ) -> List[Tuple[float, float]]:
        """Generate a quadratic Bezier path clamped inside ``self.bounds``.

        When ``control_point`` is omitted, uses the exact midpoint between
        ``start_point`` and ``end_point``.
        """
        num_steps = max(1, int(steps))
        p0 = (float(start_point[0]), float(start_point[1]))
        p2 = (float(end_point[0]), float(end_point[1]))
        if control_point is None:
            p1 = ((p0[0] + p2[0]) / 2.0, (p0[1] + p2[1]) / 2.0)
        else:
            p1 = (float(control_point[0]), float(control_point[1]))

        path: List[Tuple[float, float]] = []
        for i in range(num_steps + 1):
            t = i / num_steps
            one_minus_t = 1.0 - t
            x = (
                (one_minus_t ** 2) * p0[0]
                + 2.0 * one_minus_t * t * p1[0]
                + (t ** 2) * p2[0]
            )
            y = (
                (one_minus_t ** 2) * p0[1]
                + 2.0 * one_minus_t * t * p1[1]
                + (t ** 2) * p2[1]
            )
            path.append(self.bounds.clamp(x, y))

        return path

    def generate_square_search_pattern(
        self,
        center: Tuple[float, float],
        size_m: float = 4.0,
        swath_m: float = 1.2,
        altitude_m: float = 1.5,
    ) -> List[Dict[str, float]]:
        """Generate a boustrophedon (lawnmower) coverage pattern in a square area."""
        cx = float(center[0])
        cy = float(center[1])
        half = max(0.0, float(size_m)) / 2.0
        swath = max(0.1, float(swath_m))
        alt = float(altitude_m)

        x_min = cx - half
        x_max = cx + half
        y_min = cy - half
        y_max = cy + half

        y_lanes: List[float] = []
        current_y = y_min
        while current_y < y_max - 1e-9:
            y_lanes.append(current_y)
            current_y += swath
        y_lanes.append(y_max)

        waypoints: List[Dict[str, float]] = []
        for idx, lane_y in enumerate(y_lanes):
            if idx % 2 == 0:
                raw_points = [(x_min, lane_y), (x_max, lane_y)]
            else:
                raw_points = [(x_max, lane_y), (x_min, lane_y)]

            for raw_x, raw_y in raw_points:
                clamped_x, clamped_y = self.bounds.clamp(raw_x, raw_y)
                if waypoints:
                    last = waypoints[-1]
                    if (
                        abs(last["x"] - clamped_x) <= 1e-9
                        and abs(last["y"] - clamped_y) <= 1e-9
                    ):
                        continue
                waypoints.append(
                    {
                        "x": clamped_x,
                        "y": clamped_y,
                        "altitude_m": alt,
                    }
                )

        return waypoints

    def get_hydrodynamic_velocity(
        self,
        current_v: float,
        target_v: float,
        dt: float = 0.1,
        max_accel: float = 1.0,
    ) -> float:
        """Compute dt-aware acceleration-limited velocity transition."""
        cur = float(current_v)
        tgt = float(target_v)
        max_delta = max(0.0, float(max_accel)) * max(0.0, float(dt))
        delta = tgt - cur
        if abs(delta) <= max_delta:
            return tgt
        return cur + math.copysign(max_delta, delta)
