"""Core unit tests for SUNGUR D - TEKNOFEST 2027 Ileri Kategori modules."""

import inspect
import json
from pathlib import Path

from src.modules.communication import CommunicationSystem
from src.modules.diagnostics import DiagnosticsSystem
from src.modules.failsafe import FailsafeSystem
from src.modules.kalman_filter import KalmanFilter
from src.modules.logger import DataLogger
from src.modules.mission_planner import (
    FinishPoint,
    MissionPlanner,
    ScoreTracker,
    SquareArea,
)
from src.modules.navigation import NavigationSystem
from src.modules.path_planner import FieldBounds, PathPlanner
from src.modules.pid_tuner import PIDController, PIDTuner
from src.modules.sonar import AltitudeReading, SonarSystem
from src.modules.tracker import ObjectTracker
from src.modules.vision import DetectionResult, VisionSystem


def _extract(obj, *keys, default=None):
    """Read an attribute or dictionary key from a structured return value."""
    for key in keys:
        if isinstance(obj, dict) and key in obj:
            return obj[key]
        if hasattr(obj, key):
            return getattr(obj, key)
    return default


def test_failsafe_integrity_nominal():
    failsafe = FailsafeSystem(
        watchdog_timeout_s=3.0,
        max_surfacings=5,
        max_surface_time_s=60.0,
    )
    res = failsafe.check_integrity(
        voltage_v=14.8,
        depth_m=1.2,
        leak_detected=False,
        estop_engaged=False,
    )
    assert res["safe"] is True
    assert res["faults"] == []


def test_failsafe_critical_faults():
    failsafe = FailsafeSystem()
    bounds = FieldBounds(
        x_min=0.0, x_max=30.0, y_min=0.0, y_max=30.0, separator_margin_m=1.0
    )

    assert failsafe.check_integrity(leak_detected=True)["safe"] is False
    assert failsafe.check_integrity(estop_engaged=True)["safe"] is False
    assert failsafe.check_integrity(voltage_v=10.5)["safe"] is False
    assert failsafe.check_integrity(
        position=(0.2, 15.0),
        field_bounds=bounds,
    )["safe"] is False

    assert failsafe.kill_switch() is True
    assert failsafe.trigger_drop_weight() is True


def test_failsafe_watchdog_reset():
    failsafe = FailsafeSystem(watchdog_timeout_s=3.0)
    failsafe.watchdog_reset()
    assert failsafe.check_watchdog() is True


def test_navigation_sensor_update_and_distance():
    nav = NavigationSystem(origin_lat=37.0123, origin_lon=27.4210)
    nav.update_sensors(
        heading_deg=90.0,
        altitude_m=1.5,
        depth_m=1.0,
        vx=1.0,
        vy=0.0,
        gps_fix=None,
        dt=1.0,
    )
    state = nav.get_state()
    assert state is not None
    assert nav.distance_to(0.0, 0.0) >= 0.0
    assert nav.is_within_radius(0.0, 0.0, radius_m=4.0) is True
    assert nav.is_within_radius(100.0, 100.0, radius_m=4.0) is False


def test_communication_ileri_mode_and_telemetry():
    comms = CommunicationSystem(category="ILERI", vehicle_name="SUNGUR D")
    comms.set_mode("AUTONOMOUS")
    sent = comms.send_telemetry(
        {"state": "SEARCHING", "depth_m": 1.2, "altitude_m": 1.5}
    )
    assert isinstance(sent, dict)
    assert sent["vehicle_name"] == "SUNGUR D"
    assert sent["mode"] == "AUTONOMOUS"

    cmd_result = comms.receive_command({"command": "MOVE", "vx": 0.5})
    if isinstance(cmd_result, tuple):
        assert cmd_result[0] is False
    elif isinstance(cmd_result, dict):
        accepted = cmd_result.get("accepted", cmd_result.get("allowed", False))
        assert accepted is False
    else:
        assert not cmd_result


def test_sonar_altitude_reading_real_mode():
    sonar = SonarSystem(max_range=50.0, sim_mode=False)
    reading = sonar.read_altitude(raw_altitude_m=1.5, confidence_pct=96.0)
    assert isinstance(reading, AltitudeReading)
    alt = _extract(reading, "altitude_m", "altitude", "distance_m")
    assert alt is not None
    assert abs(alt - 1.5) < 1e-3

    dist = sonar.get_distance(raw_altitude_m=2.25)
    assert dist is not None
    assert 1.5 <= dist <= 2.25


def test_sonar_no_fake_data_when_sim_disabled():
    sonar = SonarSystem(max_range=50.0, sim_mode=False)
    reading = sonar.read_altitude(raw_altitude_m=None, confidence_pct=0.0)
    valid = _extract(reading, "valid", "is_valid", default=None)
    alt = _extract(reading, "altitude_m", "altitude", "distance_m", default=None)
    assert valid is False or alt is None


def test_vision_projection_and_light_control():
    vision = VisionSystem(sim_mode=False)
    vision.set_light_intensity(75)
    pose = {"x": 10.0, "y": 12.0, "heading_deg": 0.0, "depth_m": 1.0}
    world_xy = vision.project_pixel_to_world(320, 240, pose, altitude_m=1.5)
    assert isinstance(world_xy, (tuple, list))
    assert len(world_xy) == 2
    assert abs(world_xy[0] - 10.0) < 0.5
    assert abs(world_xy[1] - 12.0) < 0.5
    assert DetectionResult is not None


def test_logger_writes_under_tmp_path(tmp_path: Path):
    logger = DataLogger(
        log_dir=str(tmp_path),
        mode="REAL_HARDWARE",
        vehicle_name="SUNGUR D",
    )
    logger.log_state(
        state="SEARCHING",
        telemetry={"depth_m": 1.2, "altitude_m": 1.5, "heading_deg": 45.0},
    )
    logger.log_fault("TEST_FAULT", "sonar", "WARNING", "Nominal unit test fault record")
    logger.write_summary()

    files = list(tmp_path.rglob("*"))
    jsonl_files = [f for f in files if f.is_file() and f.suffix == ".jsonl"]
    assert len(jsonl_files) >= 1

    lines = [
        line.strip()
        for line in jsonl_files[0].read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    assert len(lines) >= 2
    parsed = [json.loads(line) for line in lines]
    assert all(isinstance(item, dict) for item in parsed)


def test_diagnostics_preflight_and_report():
    diag = DiagnosticsSystem(category="ILERI")
    sensor_status = {
        "imu": True,
        "sonar": True,
        "depth_sensor": True,
        "camera": True,
        "gps": True,
        "leak_sensor_ok": True,
        "battery_v": 15.2,
    }
    result = diag.run_preflight_check(sensor_status)
    assert result is not None
    report = diag.get_report()
    assert report is not None


def test_pid_tuner_and_controller_basic():
    ctrl = PIDController(kp=1.0, ki=0.0, kd=0.0, output_min=-1.0, output_max=1.0)
    out = ctrl.compute(setpoint=2.0, measurement=1.5, dt=0.1)
    assert abs(out - 0.5) < 1e-6
    ctrl.reset()

    tuner = PIDTuner()
    params = tuner.get_params()
    assert isinstance(params, dict)
    assert tuner.set_profile("PRECISION") is True
    assert isinstance(tuner.compute_auto_altitude(1.5, 1.0, dt=0.1), float)
    assert isinstance(tuner.compute_auto_heading(90.0, 45.0, dt=0.1), float)
    assert isinstance(tuner.compute_auto_depth(2.0, 1.0, dt=0.1), float)


def test_path_planner_smooth_path():
    bounds = FieldBounds(
        x_min=0.0, x_max=30.0, y_min=0.0, y_max=30.0, separator_margin_m=1.0
    )
    planner = PathPlanner(bounds=bounds)
    path = planner.generate_smooth_path((2.0, 2.0), (10.0, 10.0), steps=10)
    assert len(path) == 11
    assert abs(path[0][0] - 2.0) < 1e-3 and abs(path[0][1] - 2.0) < 1e-3
    assert abs(path[-1][0] - 10.0) < 1e-3 and abs(path[-1][1] - 10.0) < 1e-3


def test_object_tracker_error_and_reset():
    tracker = ObjectTracker(frame_size=(640, 480), min_confirmations=3)
    ex, ey = tracker.calculate_tracking_error((330, 250))
    assert ex == 10
    assert ey == 10
    tracker.reset()


def test_kalman_filter_convergence():
    kf = KalmanFilter(
        process_variance=1e-4,
        measurement_variance=1e-1,
        initial_value=0.0,
    )
    measurements = [5.1, 4.9, 5.2, 4.8, 5.0, 5.05, 4.95, 5.0]
    estimate = 0.0
    for m in measurements:
        estimate = kf.update(m, dt=0.1)
    assert abs(estimate - 5.0) < 0.2


def test_mission_planner_2027_exports():
    assert inspect.isclass(SquareArea)
    assert inspect.isclass(FinishPoint)
    assert inspect.isclass(ScoreTracker)
    assert inspect.isclass(MissionPlanner)
