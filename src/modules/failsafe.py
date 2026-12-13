"""SUNGUR D — TEKNOFEST 2027 Ileri Kategori: Safety, Watchdog & GPS Surfacing Failsafe."""

import time


class FailsafeSystem:
    """
    Safety supervisor enforcing hardware/software watchdogs, electrical/depth
    envelope limits, field boundary compliance, and TEKNOFEST 2027 Ileri
    Kategori GPS surfacing quotas (max 5 surfacings, max 60s cumulative).
    """

    LOW_BATTERY_VOLTAGE_V = 13.2

    def __init__(
        self,
        watchdog_timeout_s: float = 3.0,
        max_surfacings: int = 5,
        max_surface_time_s: float = 60.0,
        max_voltage_v: float = 50.0,
        max_depth_m: float = 20.0,
    ):
        self.watchdog_timeout_s = float(watchdog_timeout_s)
        self.max_surfacings = int(max_surfacings)
        self.max_surface_time_s = float(max_surface_time_s)
        self.max_voltage_v = float(max_voltage_v)
        self.max_depth_m = float(max_depth_m)

        self.last_heartbeat = time.monotonic()
        self.leak_detected = False
        self.battery_critical = False
        self.estop_engaged = False
        self.drop_weight_deployed = False

        self.gps_surface_count = 0
        self.gps_surface_time_s = 0.0
        self._was_gps_surfaced = False

    def watchdog_reset(self) -> float:
        """Refresh monotonic heartbeat timestamp."""
        self.last_heartbeat = time.monotonic()
        return self.last_heartbeat

    def check_watchdog(self) -> bool:
        """Return True if heartbeat is within timeout, False if timed out."""
        return (time.monotonic() - self.last_heartbeat) <= self.watchdog_timeout_s

    def update_surface_state(
        self,
        is_surfaced: bool,
        dt: float = 0.1,
        inside_mission_zone: bool = False,
    ) -> dict:
        """
        Track non-mission-zone GPS fix surfacings (rising-edge count & total time).
        """
        gps_fix_active = bool(is_surfaced) and not bool(inside_mission_zone)
        step_dt = max(0.0, float(dt))

        if gps_fix_active and not self._was_gps_surfaced:
            self.gps_surface_count += 1

        if gps_fix_active:
            self.gps_surface_time_s += step_dt

        self._was_gps_surfaced = gps_fix_active

        remaining_surfacings = max(0, self.max_surfacings - self.gps_surface_count)
        remaining_s = max(0.0, round(self.max_surface_time_s - self.gps_surface_time_s, 4))
        limit_exceeded = (
            self.gps_surface_count > self.max_surfacings
            or self.gps_surface_time_s > self.max_surface_time_s
        )

        return {
            "surface_count": self.gps_surface_count,
            "total_surface_s": round(self.gps_surface_time_s, 4),
            "remaining_surfacings": remaining_surfacings,
            "remaining_s": remaining_s,
            "limit_exceeded": limit_exceeded,
        }

    def check_integrity(
        self,
        voltage_v: float = 14.8,
        depth_m: float = 1.0,
        leak_detected: bool = False,
        estop_engaged: bool = False,
        position=None,
        field_bounds=None,
    ) -> dict:
        """Evaluate all safety interlocks and return structured fault status."""
        faults = []

        if leak_detected or self.leak_detected:
            self.leak_detected = True
            faults.append("LEAK_DETECTED")

        if float(voltage_v) < self.LOW_BATTERY_VOLTAGE_V:
            self.battery_critical = True
            faults.append("BATTERY_CRITICAL")
        else:
            self.battery_critical = False

        if float(voltage_v) > self.max_voltage_v:
            faults.append("OVERVOLTAGE")

        if float(depth_m) > self.max_depth_m:
            faults.append("OVERDEPTH")

        if estop_engaged or self.estop_engaged:
            self.estop_engaged = True
            faults.append("ESTOP_ENGAGED")

        if not self.check_watchdog():
            faults.append("WATCHDOG_TIMEOUT")

        if position is not None and field_bounds is not None:
            if isinstance(position, dict):
                px, py = float(position["x"]), float(position["y"])
            elif hasattr(position, "x") and hasattr(position, "y"):
                px, py = float(position.x), float(position.y)
            else:
                px, py = float(position[0]), float(position[1])

            if not field_bounds.is_inside(px, py):
                faults.append("OUT_OF_FIELD_BOUNDS")

        return {"safe": len(faults) == 0, "faults": faults}

    def kill_switch(self) -> bool:
        """Latch hardware/software emergency stop."""
        self.estop_engaged = True
        return True

    def trigger_drop_weight(self) -> bool:
        """Deploy mechanical drop weight for passive buoyancy surfacing."""
        self.drop_weight_deployed = True
        return True
