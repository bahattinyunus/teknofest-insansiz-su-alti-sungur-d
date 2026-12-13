"""SUNGUR D — Donanım Sürücüleri ve 6-DOF SIL Simülatör Doğrulama Testleri."""

import json

from src.modules.diagnostics import DiagnosticsSystem, MANDATORY_SUBSYSTEMS
from src.modules.hardware_drivers import (
    HardwareManager,
    HardwareSensorSnapshot,
    LumenLightDriver,
    MAVLinkVehicleBus,
)
from src.sim_runner import SungurDSILSimulator, main as sim_main


def test_hardware_manager_disconnected_never_fabricates_data():
    """Bağlı olmayan fiziksel sürücüler sahte sensör verisi üretmemelidir."""
    hw = HardwareManager()
    snap = hw.read_snapshot()

    assert isinstance(snap, HardwareSensorSnapshot)
    assert snap.connected is False
    assert snap.data_source == "REAL_HARDWARE"
    assert snap.altitude_m is None
    assert snap.altitude_confidence_pct is None
    assert snap.depth_m is None
    assert snap.heading_deg is None
    assert snap.vx is None
    assert snap.vy is None
    assert snap.voltage_v is None
    assert snap.leak_detected is None
    assert snap.estop_engaged is None
    assert snap.gps_fix is None


def test_lumen_light_clamping_and_mavlink_disconnected_safety():
    """LumenLightDriver [0, 100] sınırlandırması ve bağlantısız MAVLink güvenliği."""
    light = LumenLightDriver(pwm_channel=2)
    assert light.set_intensity(-25) == 0
    assert light.intensity_pct == 0
    assert light.set_intensity(140) == 100
    assert light.intensity_pct == 100
    assert light.set_intensity(65) == 65
    assert light.read()["valid"] is False

    bus = MAVLinkVehicleBus(connection_str="/nonexistent/mavlink/port")
    assert bus.connect() is False
    assert bus.send_thruster_pwms([1500, 1500, 1500, 1500]) is False
    assert bus.read_telemetry()["valid"] is False


def test_hardware_manager_preflight_status_matches_ileri_diagnostics():
    """get_preflight_status() 9 zorunlu İleri Kategori anahtarını temiz raporlamalıdır."""
    hw = HardwareManager()
    status = hw.get_preflight_status()

    expected_keys = set(MANDATORY_SUBSYSTEMS["ILERI"])
    assert set(status.keys()) == expected_keys
    assert all(val in ("DISCONNECTED", "MISSING") for val in status.values())

    diag = DiagnosticsSystem(category="ILERI")
    check = diag.run_preflight_check(status)
    assert check["go"] is False
    assert check["health_status"] == "CRITICAL"
    assert set(check["failed"]) == expected_keys


def test_sil_simulator_completes_full_ileri_mission(tmp_path):
    """6-DOF SIL simülatörü tam TEKNOFEST 2027 İleri Kategori görevini tamamlamalıdır."""
    sim = SungurDSILSimulator(
        config_path="config/mission_profile.yaml",
        log_dir=str(tmp_path / "logs"),
        target_square="Kare 2",
        gcs_url=None,
    )
    result = sim.run()

    assert result["completed"] is True
    assert result["data_source"] == "SIMULATION"
    assert result["trajectory_frozen"] is True
    assert result["trajectory_points"] > 10
    assert result["final_score"]["gp"] == 100
    assert 100 < result["final_score"]["total"] <= 220
    assert result["altitude_rmse_m"] < 0.5
    assert result["target_record"] is not None
    assert result["target_record"]["square"] == "Kare 2"


def test_sil_cli_writes_json_report(tmp_path):
    """sim_runner CLI --out-report ile geçerli doğrulama raporu yazmalıdır."""
    report_path = tmp_path / "sil_report.json"
    exit_code = sim_main(
        [
            "--log-dir",
            str(tmp_path / "cli_logs"),
            "--target-square",
            "Kare 2",
            "--out-report",
            str(report_path),
        ]
    )
    assert exit_code == 0
    assert report_path.exists()

    data = json.loads(report_path.read_text(encoding="utf-8"))
    assert data["completed"] is True
    assert data["final_score"]["gp"] == 100
    assert data["data_source"] == "SIMULATION"
