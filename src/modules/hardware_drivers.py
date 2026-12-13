"""SUNGUR D — TEKNOFEST 2027 İleri Kategori Donanım Sürücü Soyutlama Katmanı.

Fiziksel sensör ve aktüatör portları bağlı olmadığında hiçbir zaman sahte veri
üretmez; `REAL_HARDWARE` modunda deterministik olarak `valid=False` / `None`
döner.
"""

from dataclasses import dataclass
import os
import time
from typing import Any, Dict, List, Optional, Sequence, Tuple


@dataclass
class HardwareSensorSnapshot:
    """Tüm donanım sürücülerinden toplanan anlık sensör fotoğrafı."""

    timestamp: float
    altitude_m: Optional[float]
    altitude_confidence_pct: Optional[float]
    depth_m: Optional[float]
    heading_deg: Optional[float]
    vx: Optional[float]
    vy: Optional[float]
    voltage_v: Optional[float]
    leak_detected: Optional[bool]
    estop_engaged: Optional[bool]
    gps_fix: Optional[Tuple[float, float]]
    connected: bool
    data_source: str = "REAL_HARDWARE"


class BaseSensorDriver:
    """Tüm fiziksel sensör ve veri yolu sürücüleri için soyut temel sınıf."""

    def __init__(self, name: str, port: str) -> None:
        self.name: str = str(name)
        self.port: str = str(port)
        self._connected: bool = False
        self.data_source: str = "REAL_HARDWARE"

    def connect(self) -> bool:
        """Fiziksel porta bağlanmayı dener; port yoksa güvenli biçimde False döner."""
        if not self.port or not os.path.exists(self.port):
            self._connected = False
            return False
        self._connected = True
        return True

    def disconnect(self) -> None:
        """Bağlantıyı kapatır."""
        self._connected = False

    def is_connected(self) -> bool:
        """Sürücünün fiziksel donanıma bağlı olup olmadığını döner."""
        return self._connected

    def read(self) -> Dict[str, Any]:
        """Sensörden okuma yapar; bağlı değilse valid=False döner."""
        return {
            "valid": False,
            "connected": self._connected,
            "data_source": self.data_source,
        }


class MAVLinkVehicleBus(BaseSensorDriver):
    """Pixhawk / ArduSub MAVLink seri/UDP haberleşme veri yolu sürücüsü."""

    PWM_MIN = 1100
    PWM_MAX = 1900

    def __init__(self, connection_str: str = "/dev/ttyACM0", baud: int = 115200) -> None:
        super().__init__(name="mavlink_bus", port=connection_str)
        self.connection_str: str = str(connection_str)
        self.baud: int = int(baud)
        self.last_pwms: List[int] = []

    def send_thruster_pwms(self, pwms: Sequence[int]) -> bool:
        """İtici PWM değerlerini [1100, 1900] aralığına sınırlayarak iletir."""
        clamped = [max(self.PWM_MIN, min(self.PWM_MAX, int(p))) for p in pwms]
        if not self._connected:
            return False
        self.last_pwms = clamped
        return True

    def read_telemetry(self) -> Dict[str, Any]:
        """Araç gövde hızı, batarya voltajı, sızıntı ve acil stop bilgisini okur."""
        if not self._connected:
            return {
                "valid": False,
                "vx": None,
                "vy": None,
                "voltage_v": None,
                "leak_detected": None,
                "estop_engaged": None,
                "data_source": self.data_source,
            }
        # Gerçek MAVLink bağlantısı eklendiğinde burada HEARTBEAT/SYS_STATUS/VFR_HUD okunur.
        return {
            "valid": False,
            "vx": None,
            "vy": None,
            "voltage_v": None,
            "leak_detected": None,
            "estop_engaged": None,
            "data_source": self.data_source,
        }

    def read(self) -> Dict[str, Any]:
        """Temel sürücü arayüzü için read_telemetry delegasyonu."""
        return self.read_telemetry()


class Ping2AltimeterDriver(BaseSensorDriver):
    """Blue Robotics Ping2 aşağı bakan akustik altimetre (Oto İrtifa)."""

    def __init__(self, port: str = "/dev/ttyUSB0", baud: int = 115200) -> None:
        super().__init__(name="ping2_altimeter", port=port)
        self.baud: int = int(baud)

    def read(self) -> Dict[str, Any]:
        """Taban irtifası (m) ve güven yüzdesini okur; bağlı değilse None döner."""
        if not self._connected:
            return {
                "valid": False,
                "altitude_m": None,
                "altitude_confidence_pct": None,
                "data_source": self.data_source,
            }
        return {
            "valid": False,
            "altitude_m": None,
            "altitude_confidence_pct": None,
            "data_source": self.data_source,
        }


class Bar30DepthDriver(BaseSensorDriver):
    """MS5837-30BA (Bar30) yüksek çözünürlüklü I2C basınç/derinlik sensörü."""

    def __init__(self, bus_id: int = 1, i2c_address: int = 0x76) -> None:
        super().__init__(name="bar30_depth", port=f"/dev/i2c-{int(bus_id)}")
        self.bus_id: int = int(bus_id)
        self.i2c_address: int = int(i2c_address)

    def read(self) -> Dict[str, Any]:
        """Derinlik (m), basınç (mbar) ve su sıcaklığını okur; bağlı değilse None döner."""
        if not self._connected:
            return {
                "valid": False,
                "depth_m": None,
                "pressure_mbar": None,
                "temperature_c": None,
                "data_source": self.data_source,
            }
        return {
            "valid": False,
            "depth_m": None,
            "pressure_mbar": None,
            "temperature_c": None,
            "data_source": self.data_source,
        }


class BNO055IMUDriver(BaseSensorDriver):
    """Bosch BNO055 9-DOF IMU + Manyetometre (Oto Kerteriz)."""

    def __init__(self, bus_id: int = 1, i2c_address: int = 0x28) -> None:
        super().__init__(name="bno055_imu", port=f"/dev/i2c-{int(bus_id)}")
        self.bus_id: int = int(bus_id)
        self.i2c_address: int = int(i2c_address)

    def read(self) -> Dict[str, Any]:
        """Kerteriz (deg) ve yönelim açılarını okur; bağlı değilse None döner."""
        if not self._connected:
            return {
                "valid": False,
                "heading_deg": None,
                "roll_deg": None,
                "pitch_deg": None,
                "data_source": self.data_source,
            }
        return {
            "valid": False,
            "heading_deg": None,
            "roll_deg": None,
            "pitch_deg": None,
            "data_source": self.data_source,
        }


class UBloxGNSSDriver(BaseSensorDriver):
    """u-blox yüzey / şamandıra GNSS alıcısı."""

    def __init__(self, port: str = "/dev/ttyUSB1", baud: int = 9600) -> None:
        super().__init__(name="ublox_gnss", port=port)
        self.baud: int = int(baud)

    def read(self) -> Dict[str, Any]:
        """WGS-84 (lat, lon) konum kilidini okur; bağlı değilse None döner."""
        if not self._connected:
            return {
                "valid": False,
                "gps_fix": None,
                "satellites": None,
                "data_source": self.data_source,
            }
        return {
            "valid": False,
            "gps_fix": None,
            "satellites": None,
            "data_source": self.data_source,
        }


class LumenLightDriver(BaseSensorDriver):
    """Su altı kamera aydınlatma PWM sürücüsü ([0..100]%)."""

    def __init__(self, pwm_channel: int = 0) -> None:
        super().__init__(name="lumen_light", port=f"pwm:{int(pwm_channel)}")
        self.pwm_channel: int = int(pwm_channel)
        self.intensity_pct: int = 0

    def connect(self) -> bool:
        """PWM kanalına fiziksel donanım olmadan bağlanmaz."""
        self._connected = False
        return False

    def set_intensity(self, pct: int) -> int:
        """Aydınlatma parlaklığını [0, 100] aralığına sınırlar."""
        clamped = max(0, min(100, int(pct)))
        self.intensity_pct = clamped
        return clamped

    def read(self) -> Dict[str, Any]:
        """Mevcut parlaklık ayarını ve bağlantı durumunu döner."""
        return {
            "valid": self._connected,
            "intensity_pct": self.intensity_pct,
            "pwm_channel": self.pwm_channel,
            "data_source": self.data_source,
        }


class HardwareManager:
    """SUNGUR D üzerindeki tüm fiziksel sensör ve aktüatör sürücülerini yönetir."""

    def __init__(self, config: Optional[Dict[str, Any]] = None) -> None:
        cfg = config if isinstance(config, dict) else {}
        self.mavlink = MAVLinkVehicleBus(
            connection_str=str(cfg.get("mavlink_port", "/dev/ttyACM0")),
            baud=int(cfg.get("mavlink_baud", 115200)),
        )
        self.altimeter = Ping2AltimeterDriver(
            port=str(cfg.get("altimeter_port", "/dev/ttyUSB0")),
        )
        self.depth_sensor = Bar30DepthDriver(
            bus_id=int(cfg.get("depth_bus_id", 1)),
        )
        self.imu = BNO055IMUDriver(
            bus_id=int(cfg.get("imu_bus_id", 1)),
        )
        self.gnss = UBloxGNSSDriver(
            port=str(cfg.get("gnss_port", "/dev/ttyUSB1")),
        )
        self.light = LumenLightDriver(
            pwm_channel=int(cfg.get("light_pwm_channel", 0)),
        )
        self.camera_connected: bool = False

    def connect_all(self) -> Dict[str, bool]:
        """Tüm sürücüler için bağlantı girişiminde bulunur."""
        return {
            "mavlink": self.mavlink.connect(),
            "altimeter": self.altimeter.connect(),
            "depth_sensor": self.depth_sensor.connect(),
            "imu": self.imu.connect(),
            "gnss": self.gnss.connect(),
            "light": self.light.connect(),
        }

    def disconnect_all(self) -> None:
        """Tüm sürücü bağlantılarını güvenli biçimde kapatır."""
        for drv in (
            self.mavlink,
            self.altimeter,
            self.depth_sensor,
            self.imu,
            self.gnss,
            self.light,
        ):
            drv.disconnect()
        self.camera_connected = False

    def get_preflight_status(self) -> Dict[str, str]:
        """DiagnosticsSystem İleri Kategori 9 zorunlu alt sistem durumunu döner."""
        bus_ok = self.mavlink.is_connected()
        return {
            "altimeter": "OK" if self.altimeter.is_connected() else "DISCONNECTED",
            "imu_magnetometer": "OK" if self.imu.is_connected() else "DISCONNECTED",
            "gnss": "OK" if self.gnss.is_connected() else "DISCONNECTED",
            "camera": "OK" if self.camera_connected else "MISSING",
            "light": "OK" if self.light.is_connected() else "DISCONNECTED",
            "battery": "OK" if bus_ok else "DISCONNECTED",
            "leak_sensor": "OK" if bus_ok else "DISCONNECTED",
            "estop": "OK" if bus_ok else "DISCONNECTED",
            "tether": "OK" if bus_ok else "DISCONNECTED",
        }

    def read_snapshot(self) -> HardwareSensorSnapshot:
        """Tüm sensörlerden tekil donanım fotoğrafı toplar; sahte veri üretmez."""
        alt_data = self.altimeter.read()
        depth_data = self.depth_sensor.read()
        imu_data = self.imu.read()
        gnss_data = self.gnss.read()
        bus_data = self.mavlink.read_telemetry()

        any_connected = any(
            drv.is_connected()
            for drv in (
                self.mavlink,
                self.altimeter,
                self.depth_sensor,
                self.imu,
                self.gnss,
                self.light,
            )
        )

        return HardwareSensorSnapshot(
            timestamp=time.time(),
            altitude_m=alt_data.get("altitude_m") if alt_data.get("valid") else None,
            altitude_confidence_pct=(
                alt_data.get("altitude_confidence_pct") if alt_data.get("valid") else None
            ),
            depth_m=depth_data.get("depth_m") if depth_data.get("valid") else None,
            heading_deg=imu_data.get("heading_deg") if imu_data.get("valid") else None,
            vx=bus_data.get("vx") if bus_data.get("valid") else None,
            vy=bus_data.get("vy") if bus_data.get("valid") else None,
            voltage_v=bus_data.get("voltage_v") if bus_data.get("valid") else None,
            leak_detected=bus_data.get("leak_detected") if bus_data.get("valid") else None,
            estop_engaged=bus_data.get("estop_engaged") if bus_data.get("valid") else None,
            gps_fix=gnss_data.get("gps_fix") if gnss_data.get("valid") else None,
            connected=any_connected,
            data_source="REAL_HARDWARE",
        )
