"""PID control primitives and multi-axis AUV PID profile tuner."""

from typing import Dict, Optional


def normalize_angle_deg(angle_deg: float) -> float:
    """Wrap an angle in degrees into the interval ``[-180.0, 180.0]``."""
    angle = float(angle_deg)
    wrapped = (angle + 180.0) % 360.0 - 180.0
    if wrapped == -180.0 and angle > 0.0:
        return 180.0
    return wrapped


class PIDController:
    """Discrete-time PID controller with anti-windup and optional angle wrap."""

    def __init__(
        self,
        kp: float,
        ki: float,
        kd: float,
        output_min: float = -1.0,
        output_max: float = 1.0,
        integral_limit: float = 10.0,
        angle_wrap: bool = False,
    ) -> None:
        self.kp = float(kp)
        self.ki = float(ki)
        self.kd = float(kd)
        self.output_min = float(output_min)
        self.output_max = float(output_max)
        self.integral_limit = max(0.0, float(integral_limit))
        self.angle_wrap = bool(angle_wrap)
        self.integral = 0.0
        self.prev_error: Optional[float] = None

    def set_gains(self, kp: float, ki: float, kd: float) -> None:
        """Update proportional, integral, and derivative gains."""
        self.kp = float(kp)
        self.ki = float(ki)
        self.kd = float(kd)

    def compute(
        self,
        setpoint: float,
        measurement: float,
        dt: float = 0.1,
    ) -> float:
        """Compute bounded PID control output for the current step."""
        error = float(setpoint) - float(measurement)
        if self.angle_wrap:
            error = normalize_angle_deg(error)

        step_dt = float(dt)
        p_term = self.kp * error

        if step_dt > 0.0:
            self.integral += error * step_dt
            if self.integral > self.integral_limit:
                self.integral = self.integral_limit
            elif self.integral < -self.integral_limit:
                self.integral = -self.integral_limit

            if self.prev_error is None:
                derivative = 0.0
            else:
                derivative = (error - self.prev_error) / step_dt
        else:
            derivative = 0.0

        i_term = self.ki * self.integral
        d_term = self.kd * derivative
        self.prev_error = error

        output = p_term + i_term + d_term
        if output > self.output_max:
            return self.output_max
        if output < self.output_min:
            return self.output_min
        return output

    def reset(self) -> None:
        """Clear accumulated integral term and previous error."""
        self.integral = 0.0
        self.prev_error = None


class PIDTuner:
    """Dynamic PID profile manager with dedicated altitude, heading, and depth loops."""

    _ALIASES = {"AGRESSIVE": "AGGRESSIVE"}

    def __init__(self) -> None:
        self.profiles: Dict[str, Dict[str, float]] = {
            "STABLE": {"kp": 0.8, "ki": 0.05, "kd": 0.15},
            "AGGRESSIVE": {"kp": 1.2, "ki": 0.1, "kd": 0.2},
            "PRECISION": {"kp": 0.5, "ki": 0.03, "kd": 0.1},
        }
        self.current_profile = "STABLE"
        self._heading_scale = 1.0 / 30.0

        default = self.profiles[self.current_profile]
        self.altitude_pid = PIDController(
            kp=default["kp"],
            ki=default["ki"],
            kd=default["kd"],
            integral_limit=1.0,
            angle_wrap=False,
        )
        self.heading_pid = PIDController(
            kp=default["kp"] * self._heading_scale,
            ki=default["ki"] * self._heading_scale,
            kd=default["kd"] * self._heading_scale,
            integral_limit=10.0,
            angle_wrap=True,
        )
        self.depth_pid = PIDController(
            kp=default["kp"],
            ki=default["ki"],
            kd=default["kd"],
            integral_limit=1.0,
            angle_wrap=False,
        )

    def _resolve_profile(self, profile: Optional[str]) -> str:
        if profile is None:
            return self.current_profile
        key = str(profile).upper()
        return self._ALIASES.get(key, key)

    def get_params(self, profile: Optional[str] = None) -> Dict[str, float]:
        """Return PID gain dictionary for the requested or active profile."""
        key = self._resolve_profile(profile)
        return dict(self.profiles.get(key, self.profiles["STABLE"]))

    def set_profile(self, profile: str) -> bool:
        """Switch active PID profile and update all axis controllers."""
        key = self._resolve_profile(profile)
        if key not in self.profiles:
            return False

        self.current_profile = key
        params = self.profiles[key]
        self.altitude_pid.set_gains(params["kp"], params["ki"], params["kd"])
        self.depth_pid.set_gains(params["kp"], params["ki"], params["kd"])
        self.heading_pid.set_gains(
            params["kp"] * self._heading_scale,
            params["ki"] * self._heading_scale,
            params["kd"] * self._heading_scale,
        )
        return True

    def compute_auto_altitude(
        self,
        target_altitude_m: float,
        current_altitude_m: float,
        dt: float = 0.1,
    ) -> float:
        """Compute vertical control output for Oto Irtifa (seabed altitude hold)."""
        return self.altitude_pid.compute(target_altitude_m, current_altitude_m, dt=dt)

    def compute_auto_heading(
        self,
        target_heading_deg: float,
        current_heading_deg: float,
        dt: float = 0.1,
    ) -> float:
        """Compute yaw control output for Oto Kerteriz (heading hold)."""
        return self.heading_pid.compute(target_heading_deg, current_heading_deg, dt=dt)

    def compute_auto_depth(
        self,
        target_depth_m: float,
        current_depth_m: float,
        dt: float = 0.1,
    ) -> float:
        """Compute vertical control output for Oto Derinlik (depth hold)."""
        return self.depth_pid.compute(target_depth_m, current_depth_m, dt=dt)

    def reset_controllers(self) -> None:
        """Reset internal state of all axis PID controllers."""
        self.altitude_pid.reset()
        self.heading_pid.reset()
        self.depth_pid.reset()
