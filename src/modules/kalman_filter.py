"""1D dt-aware Kalman filter with innovation gating for underwater sensors."""

from typing import Optional


class KalmanFilter:
    """1D dt-aware Kalman filter for smoothing noisy underwater sensor data.

    Supports separate ``predict(dt)`` and ``update(measurement, dt)`` steps,
    or single-step ``update(measurement)`` calls. Includes optional innovation
    gating to reject sensor spikes/outliers and protects against division by
    zero.
    """

    def __init__(
        self,
        process_variance: float = 1e-4,
        measurement_variance: float = 1e-1,
        initial_value: float = 0.0,
        max_innovation: Optional[float] = None,
    ) -> None:
        self.process_variance = max(0.0, float(process_variance))
        self.measurement_variance = max(0.0, float(measurement_variance))
        self.estimated_value = float(initial_value)
        self.error_covariance = 1.0
        self.max_innovation = (
            None if max_innovation is None else max(0.0, float(max_innovation))
        )
        self._predicted = False

    def predict(self, dt: float = 0.1) -> float:
        """Advance state covariance forward by ``dt`` seconds."""
        step_dt = max(0.0, float(dt))
        self.error_covariance += self.process_variance * step_dt
        self._predicted = True
        return self.estimated_value

    def update(self, measurement: float, dt: float = 0.1) -> float:
        """Incorporate a new sensor measurement and return the filtered estimate.

        If ``predict()`` was not called prior to ``update()``, performs the
        prediction step automatically using ``dt``. Rejects outliers whose
        absolute innovation exceeds ``max_innovation``.
        """
        if not self._predicted:
            self.predict(dt=dt)
        self._predicted = False

        meas = float(measurement)
        innovation = meas - self.estimated_value

        if self.max_innovation is not None and abs(innovation) > self.max_innovation:
            return self.estimated_value

        denominator = self.error_covariance + self.measurement_variance
        if denominator <= 1e-12:
            return self.estimated_value

        kalman_gain = self.error_covariance / denominator
        self.estimated_value += kalman_gain * innovation
        self.error_covariance *= 1.0 - kalman_gain
        return self.estimated_value

    def reset(self, value: float = 0.0) -> None:
        """Reset estimated state and error covariance."""
        self.estimated_value = float(value)
        self.error_covariance = 1.0
        self._predicted = False
