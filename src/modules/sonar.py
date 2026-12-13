"""SUNGUR D — TEKNOFEST 2027 Ileri Kategori: Downward Altimeter / Sonar Module."""

from collections import deque
from dataclasses import dataclass
import statistics
import time


@dataclass
class AltitudeReading:
    """Single altitude measurement from the downward-facing acoustic altimeter."""

    altitude_m: float
    confidence_pct: float
    timestamp: float
    valid: bool
    sensor_id: str = "ping2_altimeter"
    orientation: str = "DOWNWARD"
    data_source: str = "REAL_HARDWARE"


class SonarSystem:
    """
    Downward acoustic altimeter interface with median-filter spike rejection.

    Rejects multipath and bubble spikes using a sliding median window and never
    fabricates readings when operating in REAL_HARDWARE mode.
    """

    NOMINAL_SIM_ALTITUDE_M = 1.5

    def __init__(
        self,
        max_range: float = 50.0,
        min_confidence: float = 50.0,
        window_size: int = 5,
        sim_mode: bool = False,
    ):
        self.max_range = float(max_range)
        self.min_confidence = float(min_confidence)
        self.window_size = max(1, int(window_size))
        self.sim_mode = bool(sim_mode)
        self._window = deque(maxlen=self.window_size)
        self.last_reading = None

    @property
    def data_source(self) -> str:
        return "SIMULATION" if self.sim_mode else "REAL_HARDWARE"

    def reset(self) -> None:
        """Clear median filter history."""
        self._window.clear()
        self.last_reading = None

    def read_altitude(
        self,
        raw_altitude_m=None,
        confidence_pct: float = 100.0,
    ) -> AltitudeReading:
        """
        Validate and median-filter an altitude sample.

        In REAL_HARDWARE mode, passing ``raw_altitude_m=None`` returns an
        invalid reading instead of fabricating sensor output.
        """
        now = time.time()
        source = self.data_source

        if raw_altitude_m is None:
            if not self.sim_mode:
                reading = AltitudeReading(
                    altitude_m=0.0,
                    confidence_pct=0.0,
                    timestamp=now,
                    valid=False,
                    data_source=source,
                )
                self.last_reading = reading
                return reading
            raw_altitude_m = self.NOMINAL_SIM_ALTITUDE_M

        raw_val = float(raw_altitude_m)
        conf_val = float(confidence_pct)

        if not (0.0 < raw_val <= self.max_range) or conf_val < self.min_confidence:
            reading = AltitudeReading(
                altitude_m=0.0,
                confidence_pct=conf_val,
                timestamp=now,
                valid=False,
                data_source=source,
            )
            self.last_reading = reading
            return reading

        self._window.append(raw_val)
        smoothed = float(statistics.median(self._window))

        reading = AltitudeReading(
            altitude_m=round(smoothed, 4),
            confidence_pct=conf_val,
            timestamp=now,
            valid=True,
            data_source=source,
        )
        self.last_reading = reading
        return reading

    def get_distance(self, raw_altitude_m=None) -> float:
        """Return smoothed altitude in meters, or 0.0 if the reading is invalid."""
        reading = self.read_altitude(raw_altitude_m=raw_altitude_m)
        return reading.altitude_m if reading.valid else 0.0
