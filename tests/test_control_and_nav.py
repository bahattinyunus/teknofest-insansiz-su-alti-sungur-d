"""Control, estimation, navigation, and path-planning tests for SUNGUR D (2027)."""

import math

import pytest

from src.modules.kalman_filter import KalmanFilter
from src.modules.navigation import NavigationSystem
from src.modules.path_planner import FieldBounds, PathPlanner
from src.modules.pid_tuner import PIDController, PIDTuner


def _extract(obj, *keys):
    """Extract an attribute or dict key from a state object."""
    for key in keys:
        if isinstance(obj, dict) and key in obj:
            return obj[key]
        if hasattr(obj, key):
            return getattr(obj, key)
    raise AssertionError(f"Expected one of {keys} in {obj!r}")


# ---------------------------------------------------------------------------
# PID Control: Oto Irtifa, Oto Kerteriz, Angle Wrap-Around (+/-180 deg)
# ---------------------------------------------------------------------------


def test_pid_closed_loop_auto_altitude_convergence():
    """Closed-loop Oto Irtifa should converge smoothly to target 1.5 m altitude."""
    tuner = PIDTuner()
    target_altitude = 1.5
    current_altitude = 3.2
    dt = 0.1

    for _ in range(150):
        cmd = tuner.compute_auto_altitude(target_altitude, current_altitude, dt=dt)
        assert -1.0 <= cmd <= 1.0
        # Simple first-order vertical plant: positive cmd increases altitude
        current_altitude += cmd * 0.4 * dt

    assert abs(current_altitude - target_altitude) < 0.15


def test_pid_closed_loop_auto_heading_convergence():
    """Closed-loop Oto Kerteriz should converge to target heading."""
    tuner = PIDTuner()
    target_heading = 90.0
    current_heading = 15.0
    dt = 0.1

    for _ in range(200):
        yaw_cmd = tuner.compute_auto_heading(target_heading, current_heading, dt=dt)
        assert -1.0 <= yaw_cmd <= 1.0
        current_heading = (current_heading + yaw_cmd * 45.0 * dt) % 360.0

    err = ((target_heading - current_heading + 180.0) % 360.0) - 180.0
    assert abs(err) < 3.0


def test_pid_angle_wrap_around_shortest_path():
    """Angle wrap-around must take the shortest +/-180 deg path across 0/360."""
    yaw_pid = PIDController(
        kp=0.05, ki=0.0, kd=0.0, output_min=-1.0, output_max=1.0, angle_wrap=True
    )

    # 350 deg -> 10 deg should turn +20 deg (positive output), not -340 deg
    cmd_cw = yaw_pid.compute(setpoint=10.0, measurement=350.0, dt=0.1)
    assert cmd_cw > 0.0
    assert abs(cmd_cw - 1.0) < 1e-6 or cmd_cw <= 1.0

    yaw_pid.reset()
    # 10 deg -> 350 deg should turn -20 deg (negative output)
    cmd_ccw = yaw_pid.compute(setpoint=350.0, measurement=10.0, dt=0.1)
    assert cmd_ccw < 0.0
    assert abs(cmd_cw + cmd_ccw) < 1e-6

    yaw_pid.reset()
    # +175 deg -> -175 deg is +10 deg shortest turn
    cmd_pm = yaw_pid.compute(setpoint=-175.0, measurement=175.0, dt=0.1)
    assert cmd_pm > 0.0
    assert abs(cmd_pm - 0.5) < 1e-6


def test_pid_closed_loop_heading_crosses_north_seam():
    """Closed-loop heading controller crosses 350 -> 10 deg without spinning 340 deg."""
    tuner = PIDTuner()
    heading = 350.0
    target = 10.0
    dt = 0.1
    total_yaw_travel = 0.0

    for _ in range(120):
        cmd = tuner.compute_auto_heading(target, heading, dt=dt)
        delta = cmd * 30.0 * dt
        total_yaw_travel += abs(delta)
        heading = (heading + delta) % 360.0

    err = ((target - heading + 180.0) % 360.0) - 180.0
    assert abs(err) < 3.0
    # Must not have spun around the long way (~340 deg)
    assert total_yaw_travel < 60.0


def test_pid_saturation_and_reset():
    ctrl = PIDController(kp=2.0, ki=1.0, kd=0.0, output_min=-0.5, output_max=0.5)
    assert ctrl.compute(10.0, 0.0, dt=0.1) == pytest.approx(0.5)
    assert ctrl.compute(-10.0, 0.0, dt=0.1) == pytest.approx(-0.5)

    # Accumulate integral then reset
    for _ in range(10):
        ctrl.compute(1.0, 0.0, dt=0.1)
    ctrl.reset()
    # With zero error after reset, output should be 0.0
    assert ctrl.compute(1.0, 1.0, dt=0.1) == pytest.approx(0.0)


def test_pid_tuner_profiles_and_auto_depth():
    tuner = PIDTuner()
    assert tuner.set_profile("STABLE") is True
    assert tuner.set_profile("PRECISION") is True
    assert tuner.set_profile("NON_EXISTENT_PROFILE") is False
    params = tuner.get_params("PRECISION")
    assert all(k in params for k in ("kp", "ki", "kd"))

    depth_cmd = tuner.compute_auto_depth(2.0, 1.0, dt=0.1)
    assert -1.0 <= depth_cmd <= 1.0
    assert depth_cmd != 0.0


# ---------------------------------------------------------------------------
# Kalman Filter: Outlier Gating, dt Scaling, Reset
# ---------------------------------------------------------------------------


def test_kalman_filter_outlier_gating():
    """A sudden acoustic/sonar spike exceeding max_innovation must be gated."""
    kf = KalmanFilter(
        process_variance=1e-4,
        measurement_variance=1e-2,
        initial_value=1.5,
        max_innovation=0.5,
    )
    # Settle around 1.5 m
    for _ in range(10):
        est = kf.update(1.5, dt=0.1)
    assert abs(est - 1.5) < 0.05

    # Inject a 15.0 m sonar multipath spike
    after_spike = kf.update(15.0, dt=0.1)
    assert abs(after_spike - 1.5) < 0.5


def test_kalman_filter_predict_dt_and_reset():
    """Larger dt in predict() should increase uncertainty / responsiveness."""
    kf_small_dt = KalmanFilter(
        process_variance=1e-2, measurement_variance=1e-1, initial_value=0.0
    )
    kf_large_dt = KalmanFilter(
        process_variance=1e-2, measurement_variance=1e-1, initial_value=0.0
    )

    # Converge both to 1.0 first
    for _ in range(15):
        kf_small_dt.update(1.0, dt=0.1)
        kf_large_dt.update(1.0, dt=0.1)

    kf_small_dt.predict(dt=0.05)
    kf_large_dt.predict(dt=5.0)

    est_small = kf_small_dt.update(2.0, dt=0.05)
    est_large = kf_large_dt.update(2.0, dt=5.0)
    # With larger dt, predicted covariance is higher so estimate shifts closer to 2.0
    assert est_large >= est_small

    kf_large_dt.reset(value=3.5)
    after_reset = kf_large_dt.update(3.5, dt=0.1)
    assert abs(after_reset - 3.5) < 1e-3


# ---------------------------------------------------------------------------
# NavigationSystem: Dead-Reckoning, GPS Fix, Trajectory Freeze
# ---------------------------------------------------------------------------


def test_navigation_dead_reckoning_integration():
    """Dead-reckoning integrates velocity over dt without GPS."""
    nav = NavigationSystem(origin_lat=37.0123, origin_lon=27.4210)
    for _ in range(10):
        nav.update_sensors(
            heading_deg=0.0,
            altitude_m=1.5,
            depth_m=1.2,
            vx=1.0,
            vy=0.0,
            gps_fix=None,
            dt=0.5,
        )

    state = nav.get_state()
    x = _extract(state, "x", "pos_x")
    y = _extract(state, "y", "pos_y")
    dist_moved = math.hypot(x, y)
    assert dist_moved == pytest.approx(5.0, abs=0.5)


def test_navigation_gps_fix_and_origin_alignment():
    """Providing a GPS fix at the origin snaps/corrects position near (0, 0)."""
    nav = NavigationSystem(origin_lat=37.0123, origin_lon=27.4210)
    # Drift away via dead-reckoning
    for _ in range(10):
        nav.update_sensors(
            heading_deg=90.0,
            altitude_m=1.5,
            depth_m=1.0,
            vx=1.0,
            vy=0.0,
            gps_fix=None,
            dt=1.0,
        )
    assert nav.distance_to(0.0, 0.0) > 5.0

    # Surface and receive exact origin GPS fix
    nav.update_sensors(
        heading_deg=90.0,
        altitude_m=3.0,
        depth_m=0.0,
        vx=0.0,
        vy=0.0,
        gps_fix=(37.0123, 27.4210),
        dt=0.1,
    )
    assert nav.distance_to(0.0, 0.0) < 1.0
    assert nav.is_within_radius(0.0, 0.0, radius_m=4.0) is True


def test_navigation_trajectory_recording_and_freeze():
    """freeze_trajectory() locks recorded trajectory against further sensor updates."""
    nav = NavigationSystem(origin_lat=37.0123, origin_lon=27.4210)
    for step in range(5):
        nav.update_sensors(
            heading_deg=0.0,
            altitude_m=1.5,
            depth_m=1.0,
            vx=1.0,
            vy=0.0,
            gps_fix=None,
            dt=0.2,
        )

    traj_before = list(nav.get_trajectory())
    assert len(traj_before) >= 5

    nav.freeze_trajectory()
    frozen_len = len(nav.get_trajectory())

    # Additional updates after mission end must not alter the frozen trajectory
    for _ in range(5):
        nav.update_sensors(
            heading_deg=90.0,
            altitude_m=1.5,
            depth_m=0.0,
            vx=2.0,
            vy=0.0,
            gps_fix=None,
            dt=0.5,
        )

    traj_after = list(nav.get_trajectory())
    assert len(traj_after) == frozen_len


# ---------------------------------------------------------------------------
# PathPlanner & FieldBounds: Geofence Clamping, 4x4m Lawnmower Search
# ---------------------------------------------------------------------------


def test_field_bounds_geofence_and_clamping():
    bounds = FieldBounds(
        x_min=0.0, x_max=30.0, y_min=0.0, y_max=30.0, separator_margin_m=1.0
    )

    assert bounds.is_inside(15.0, 15.0) is True
    assert bounds.is_inside(1.0, 1.0) is True
    assert bounds.is_inside(29.0, 29.0) is True

    # Within separator margin or outside field
    assert bounds.is_inside(0.5, 15.0) is False
    assert bounds.is_inside(29.5, 15.0) is False
    assert bounds.is_inside(-2.0, 10.0) is False
    assert bounds.is_inside(10.0, 31.0) is False

    cx, cy = bounds.clamp(-5.0, 35.0)
    assert cx == pytest.approx(1.0)
    assert cy == pytest.approx(29.0)
    assert bounds.is_inside(cx, cy) is True


def test_path_planner_smooth_path_respects_geofence():
    bounds = FieldBounds(
        x_min=0.0, x_max=30.0, y_min=0.0, y_max=30.0, separator_margin_m=1.0
    )
    planner = PathPlanner(bounds=bounds)
    # Control point intentionally outside field to verify geofence clamping
    path = planner.generate_smooth_path(
        (2.0, 2.0),
        (28.0, 2.0),
        control_point=(15.0, -10.0),
        steps=10,
    )
    assert len(path) == 11
    for pt in path:
        assert bounds.is_inside(pt[0], pt[1]) is True


def test_path_planner_4x4m_lawnmower_search_pattern():
    bounds = FieldBounds(
        x_min=0.0, x_max=30.0, y_min=0.0, y_max=30.0, separator_margin_m=1.0
    )
    planner = PathPlanner(bounds=bounds)
    center = (10.0, 12.0)
    waypoints = planner.generate_square_search_pattern(
        center=center,
        size_m=4.0,
        swath_m=1.2,
        altitude_m=1.5,
    )

    assert len(waypoints) >= 6
    xs = []
    ys = []
    for wp in waypoints:
        if isinstance(wp, dict):
            x, y = wp["x"], wp["y"]
        else:
            x, y = wp[0], wp[1]
        xs.append(x)
        ys.append(y)
        assert 8.0 - 1e-6 <= x <= 12.0 + 1e-6
        assert 10.0 - 1e-6 <= y <= 14.0 + 1e-6
        assert bounds.is_inside(x, y) is True

    # Lawnmower pattern must span meaningfully across both X and Y of the 4x4m square
    assert (max(xs) - min(xs)) >= 2.0
    assert (max(ys) - min(ys)) >= 2.0


def test_path_planner_hydrodynamic_velocity_smoothing():
    planner = PathPlanner()
    v = 0.0
    target = 1.5
    for _ in range(50):
        v_next = planner.get_hydrodynamic_velocity(v, target, dt=0.1)
        assert v <= v_next <= target + 1e-6
        v = v_next
    assert v > 0.8
