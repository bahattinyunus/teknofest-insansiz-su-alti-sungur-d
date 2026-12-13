"""SUNGUR D — TEKNOFEST 2027 Ileri Kategori: Deterministic Pre-Flight Diagnostics."""

MANDATORY_SUBSYSTEMS = {
    "ILERI": [
        "altimeter",
        "imu_magnetometer",
        "gnss",
        "camera",
        "light",
        "battery",
        "leak_sensor",
        "estop",
        "tether",
    ],
    "TEMEL": [
        "altimeter",
        "imu_magnetometer",
        "camera",
        "light",
        "battery",
        "leak_sensor",
        "estop",
    ],
}


class DiagnosticsSystem:
    """
    Deterministic GO/NO-GO pre-match diagnostics for the 3-minute prep window.

    Evaluates all mandatory subsystems cleanly on every check without random
    fault injection or sticky fault state.
    """

    def __init__(self, category: str = "ILERI"):
        self.category = str(category).upper()
        self.mandatory_subsystems = list(
            MANDATORY_SUBSYSTEMS.get(self.category, MANDATORY_SUBSYSTEMS["ILERI"])
        )
        self.health_status = "UNKNOWN"
        self.subsystems = {name: "UNCHECKED" for name in self.mandatory_subsystems}
        self.failed = []

    @staticmethod
    def _is_ok(value) -> bool:
        if isinstance(value, bool):
            return value
        if isinstance(value, str):
            return value.strip().upper() == "OK"
        return False

    def run_preflight_check(self, sensor_status: dict) -> dict:
        """
        Execute deterministic GO/NO-GO pre-flight check against mandatory sensors.
        """
        status_map = sensor_status if isinstance(sensor_status, dict) else {}
        evaluated = {}
        failed = []

        for subsystem in self.mandatory_subsystems:
            if subsystem not in status_map:
                evaluated[subsystem] = "MISSING"
                failed.append(subsystem)
            else:
                raw_val = status_map[subsystem]
                if self._is_ok(raw_val):
                    evaluated[subsystem] = "OK"
                else:
                    evaluated[subsystem] = "FAULT" if raw_val is False else str(raw_val)
                    failed.append(subsystem)

        go = len(failed) == 0
        self.health_status = "HEALTHY" if go else "CRITICAL"
        self.subsystems = evaluated
        self.failed = failed

        return {
            "go": go,
            "health_status": self.health_status,
            "subsystems": dict(evaluated),
            "failed": list(failed),
        }

    def get_report(self) -> str:
        """Return a formatted single-line summary of subsystem health."""
        items = " | ".join(f"{name}: {state}" for name, state in self.subsystems.items())
        return f"[DIAG:{self.category}] Status: {self.health_status} | {items}"
