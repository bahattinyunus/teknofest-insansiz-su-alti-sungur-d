"""TEKNOFEST 2027 İleri Kategori — SUNGUR D Görev Planlayıcı ve Puanlama Modülü."""

from dataclasses import dataclass, field
import math
import os
from typing import Any, Dict, List, Optional, Set

try:
    import yaml  # type: ignore
except ImportError:  # pragma: no cover
    yaml = None


@dataclass
class SquareArea:
    """Arama görevi tanımlı 4x4m (veya üzeri) su altı kare alanı."""

    name: str
    center_x: float
    center_y: float
    size_m: float = 4.0
    lat: float = 0.0
    lon: float = 0.0

    def contains(self, x: float, y: float) -> bool:
        """Verilen (x, y) noktasının kare içinde olup olmadığını döner (sınırlar dahil)."""
        half = self.size_m / 2.0
        return (
            (self.center_x - half) <= x <= (self.center_x + half)
            and (self.center_y - half) <= y <= (self.center_y + half)
        )

    def to_dict(self) -> Dict[str, Any]:
        """Kare alanını sözlük formatında döner."""
        return {
            "name": self.name,
            "center_x": self.center_x,
            "center_y": self.center_y,
            "size_m": self.size_m,
            "lat": self.lat,
            "lon": self.lon,
        }


@dataclass
class FinishPoint:
    """Hakem tarafından belirlenen Varış Noktası (4m kabul yarıçapı)."""

    x: float
    y: float
    lat: float = 0.0
    lon: float = 0.0
    radius_m: float = 4.0

    def is_within(self, x: float, y: float) -> bool:
        """Verilen noktanın kabul yarıçapı içinde olup olmadığını döner (sınır dahil)."""
        return math.hypot(x - self.x, y - self.y) <= self.radius_m

    def to_dict(self) -> Dict[str, Any]:
        """Varış noktasını sözlük formatında döner."""
        return {
            "x": self.x,
            "y": self.y,
            "lat": self.lat,
            "lon": self.lon,
            "radius_m": self.radius_m,
        }


@dataclass
class ScoreTracker:
    """TEKNOFEST 2027 İleri Kategori Puanlama Hesaplayıcısı (Maksimum 220 puan)."""

    kare1_surfaced: bool = False
    kare2_surfaced: bool = False
    target_detected_cv: bool = False
    target_marked_correct_square: bool = False
    finish_surfaced: bool = False

    # Bonus kriterleri
    kusursuz_seyir: bool = False
    tespit_kaydi: bool = False
    kare_giris_bildirimi: bool = False

    # Yardımcı takip alanları
    entry_notified_squares: Set[str] = field(default_factory=set)

    def record_square_entry(self, square_name: str) -> None:
        """Kare giriş bildirimini kaydeder."""
        self.entry_notified_squares.add(square_name)
        self._refresh_kare_giris_bonus()

    def record_square_surfaced(self, square_name: str) -> None:
        """Kare içi yüzeye çıkışı kaydeder (+20 GP)."""
        normalized = square_name.strip().lower().replace(" ", "")
        if normalized in ("kare1", "square1", "k1"):
            self.kare1_surfaced = True
        elif normalized in ("kare2", "square2", "k2"):
            self.kare2_surfaced = True
        self._refresh_kare_giris_bonus()

    def record_target_detection(self, correct_square: bool = True, logged: bool = True) -> None:
        """Görüntü işleme hedef tespitini ve tespit kaydını işler."""
        self.target_detected_cv = True
        if correct_square:
            self.target_marked_correct_square = True
        if logged:
            self.tespit_kaydi = True

    def record_finish_surfaced(self, extra_surfacings: int = 0, gps_mode: str = "vehicle") -> None:
        """Varış noktasında yüzeye çıkışı ve kusursuz seyir bonusunu değerlendirir."""
        self.finish_surfaced = True
        if gps_mode == "vehicle" and extra_surfacings == 0:
            self.kusursuz_seyir = True

    def _refresh_kare_giris_bonus(self) -> None:
        """Her iki kare için giriş bildirimi ve yüzeye çıkış tamamlandıysa +5 bonus açar."""
        notified_norm = {s.strip().lower().replace(" ", "") for s in self.entry_notified_squares}
        has_k1 = any(n in notified_norm for n in ("kare1", "square1", "k1"))
        has_k2 = any(n in notified_norm for n in ("kare2", "square2", "k2"))
        if has_k1 and has_k2 and self.kare1_surfaced and self.kare2_surfaced:
            self.kare_giris_bildirimi = True

    def reset_parkour_scores(self) -> None:
        """Parkur sıfırlandığında GP ve parkura bağlı bonusları sıfırlar."""
        self.kare1_surfaced = False
        self.kare2_surfaced = False
        self.target_detected_cv = False
        self.target_marked_correct_square = False
        self.finish_surfaced = False
        self.kusursuz_seyir = False
        self.tespit_kaydi = False
        self.kare_giris_bildirimi = False
        self.entry_notified_squares.clear()

    def compute_score(self, remaining_s: float, total_s: float = 600.0) -> Dict[str, Any]:
        """
        Güncel görev puanını (GP), süre puanını, bonusu ve toplam puanı hesaplar.
        Süre puanı YALNIZCA GP == 100 olduğunda eklenir. Toplam puan 220 ile sınırlıdır.
        """
        gp = 0
        if self.kare1_surfaced:
            gp += 20
        if self.kare2_surfaced:
            gp += 20
        if self.target_detected_cv:
            gp += 15
        if self.target_marked_correct_square:
            gp += 15
        if self.finish_surfaced:
            gp += 30

        clamped_remaining = max(0.0, min(float(remaining_s), float(total_s))) if total_s > 0 else 0.0
        time_score = (gp * (clamped_remaining / float(total_s))) if (gp == 100 and total_s > 0) else 0.0

        bonus = 0
        kusursuz_awarded = bool(self.kusursuz_seyir and gp == 100)
        if kusursuz_awarded:
            bonus += 10
        if self.tespit_kaydi:
            bonus += 5
        if self.kare_giris_bildirimi:
            bonus += 5

        total = min(220.0, gp + time_score + bonus)
        return {
            "gp": gp,
            "time_score": round(time_score, 2),
            "bonus": bonus,
            "total": round(total, 2),
            "breakdown": {
                "kare1_surfaced": 20 if self.kare1_surfaced else 0,
                "kare2_surfaced": 20 if self.kare2_surfaced else 0,
                "target_detected_cv": 15 if self.target_detected_cv else 0,
                "target_marked_correct_square": 15 if self.target_marked_correct_square else 0,
                "finish_surfaced": 30 if self.finish_surfaced else 0,
                "kusursuz_seyir": 10 if kusursuz_awarded else 0,
                "tespit_kaydi": 5 if self.tespit_kaydi else 0,
                "kare_giris_bildirimi": 5 if self.kare_giris_bildirimi else 0,
            },
        }


class MissionPlanner:
    """
    SUNGUR D — TEKNOFEST 2027 İleri Kategori Görev Planlayıcısı.
    Kare 1, Kare 2, Varış Noktası (hakem çalışma zamanı enjeksiyonu),
    ziyaret sırası ve parkur sıfırlama mantığını yönetir.
    """

    DEFAULT_FIELD_BOUNDS: Dict[str, float] = {
        "x_min": 0.0,
        "x_max": 50.0,
        "y_min": 0.0,
        "y_max": 30.0,
        "separator_margin_m": 1.0,
    }

    def __init__(self, config_path: str = "config/mission_profile.yaml") -> None:
        self.config_path = config_path
        self.prep_time_s: float = 180.0
        self.mission_time_s: float = 600.0
        self.gps_mode: str = "vehicle"
        self.origin_lat: float = 41.0082
        self.origin_lon: float = 28.9784
        self.target_altitude_m: float = 1.5
        self.swath_m: float = 1.2
        self.field_bounds: Dict[str, float] = dict(self.DEFAULT_FIELD_BOUNDS)

        self._squares: Dict[str, SquareArea] = {}
        self.visit_order: List[str] = []
        self.visited_squares: Set[str] = set()
        self.finish_point: FinishPoint = FinishPoint(
            x=35.0, y=5.0, lat=41.0085, lon=28.9788, radius_m=4.0
        )
        self.parkour_reset_count: int = 0
        self.waypoints: List[Dict[str, Any]] = []

        self._load_config()

    def _load_default_2027_profile(self) -> None:
        """Varsayılan TEKNOFEST 2027 İleri Kategori parkur parametrelerini yükler."""
        k1 = SquareArea(name="Kare 1", center_x=10.0, center_y=10.0, size_m=4.0, lat=41.0083, lon=28.9785)
        k2 = SquareArea(name="Kare 2", center_x=25.0, center_y=15.0, size_m=4.0, lat=41.0084, lon=28.9787)
        self._squares = {k1.name: k1, k2.name: k2}
        self.visit_order = ["Kare 1", "Kare 2"]
        self.finish_point = FinishPoint(x=35.0, y=5.0, lat=41.0085, lon=28.9788, radius_m=4.0)
        self.prep_time_s = 180.0
        self.mission_time_s = 600.0
        self.field_bounds = dict(self.DEFAULT_FIELD_BOUNDS)
        self.gps_mode = "vehicle"

    def _load_config(self) -> None:
        """YAML görev profilini okur; yoksa veya PyYAML kurulu değilse varsayılanı yükler."""
        self._load_default_2027_profile()

        if yaml is None or not self.config_path or not os.path.exists(self.config_path):
            return

        try:
            with open(self.config_path, "r", encoding="utf-8") as fh:
                raw = yaml.safe_load(fh) or {}
        except Exception:
            return

        if not isinstance(raw, dict):
            return

        mission_cfg = raw.get("mission", raw)
        if not isinstance(mission_cfg, dict):
            mission_cfg = {}

        self._apply_scalar_settings(raw, mission_cfg)
        self._apply_squares_and_finish(raw, mission_cfg)

    def _apply_scalar_settings(self, raw: Dict[str, Any], mission_cfg: Dict[str, Any]) -> None:
        """Zamanlayıcı, origin ve saha sınırlarını config sözlüğünden yükler."""
        self.prep_time_s = float(
            mission_cfg.get("prep_time_s", raw.get("prep_time_s", self.prep_time_s))
        )
        self.mission_time_s = float(
            mission_cfg.get("mission_time_s", raw.get("mission_time_s", self.mission_time_s))
        )
        self.gps_mode = str(mission_cfg.get("gps_mode", raw.get("gps_mode", self.gps_mode)))
        self.target_altitude_m = float(
            mission_cfg.get("target_altitude_m", raw.get("target_altitude_m", self.target_altitude_m))
        )
        self.swath_m = float(mission_cfg.get("swath_m", raw.get("swath_m", self.swath_m)))

        origin = raw.get("origin", mission_cfg.get("origin", {}))
        if isinstance(origin, dict):
            self.origin_lat = float(origin.get("lat", self.origin_lat))
            self.origin_lon = float(origin.get("lon", self.origin_lon))

        bounds = raw.get("field_bounds", mission_cfg.get("field_bounds"))
        if isinstance(bounds, dict):
            for key in ("x_min", "x_max", "y_min", "y_max", "separator_margin_m"):
                if key in bounds:
                    self.field_bounds[key] = float(bounds[key])

    def _parse_squares(self, squares_cfg: Any) -> Dict[str, SquareArea]:
        """Liste veya sözlük biçimindeki kare tanımlarını SquareArea nesnelerine dönüştürür."""
        parsed: Dict[str, SquareArea] = {}
        items: List[Any] = []
        if isinstance(squares_cfg, list):
            items = [(None, item) for item in squares_cfg]
        elif isinstance(squares_cfg, dict):
            items = list(squares_cfg.items())

        for key_name, item in items:
            if not isinstance(item, dict):
                continue
            default_name = str(key_name) if key_name is not None else f"Kare {len(parsed) + 1}"
            sq = SquareArea(
                name=str(item.get("name", default_name)),
                center_x=float(item.get("center_x", item.get("x", 0.0))),
                center_y=float(item.get("center_y", item.get("y", 0.0))),
                size_m=float(item.get("size_m", 4.0)),
                lat=float(item.get("lat", 0.0)),
                lon=float(item.get("lon", 0.0)),
            )
            parsed[sq.name] = sq
        return parsed

    def _apply_squares_and_finish(self, raw: Dict[str, Any], mission_cfg: Dict[str, Any]) -> None:
        """Kare alanlarını, ziyaret sırasını ve varış noktasını yükler."""
        parsed_squares = self._parse_squares(raw.get("squares", mission_cfg.get("squares")))
        if parsed_squares:
            self._squares = parsed_squares
            self.visit_order = list(parsed_squares.keys())

        order_cfg = raw.get("visit_order", mission_cfg.get("visit_order"))
        if isinstance(order_cfg, list) and order_cfg:
            valid_order = [str(n) for n in order_cfg if str(n) in self._squares]
            if valid_order:
                self.visit_order = valid_order

        fp_cfg = raw.get("finish_point", mission_cfg.get("finish_point"))
        if isinstance(fp_cfg, dict):
            self.finish_point = FinishPoint(
                x=float(fp_cfg.get("x", self.finish_point.x)),
                y=float(fp_cfg.get("y", self.finish_point.y)),
                lat=float(fp_cfg.get("lat", self.finish_point.lat)),
                lon=float(fp_cfg.get("lon", self.finish_point.lon)),
                radius_m=float(fp_cfg.get("radius_m", 4.0)),
            )

    def set_finish_point(
        self,
        x: float,
        y: float,
        lat: Optional[float] = None,
        lon: Optional[float] = None,
        radius_m: float = 4.0,
    ) -> FinishPoint:
        """Hakem tarafından verilen Varış Noktasını çalışma zamanında günceller."""
        self.finish_point = FinishPoint(
            x=float(x),
            y=float(y),
            lat=float(lat) if lat is not None else self.finish_point.lat,
            lon=float(lon) if lon is not None else self.finish_point.lon,
            radius_m=float(radius_m),
        )
        return self.finish_point

    def set_visit_order(self, order: List[str]) -> List[str]:
        """Kare ziyaret sırasını günceller."""
        cleaned = [name for name in order if name in self._squares]
        if not cleaned:
            raise ValueError(f"Geçersiz ziyaret sırası: {order}. Tanımlı kareler: {list(self._squares.keys())}")
        self.visit_order = cleaned
        return list(self.visit_order)

    def get_squares(self) -> List[SquareArea]:
        """Ziyaret sırasına göre kare alanlarını döner."""
        ordered = [self._squares[name] for name in self.visit_order if name in self._squares]
        for name, sq in self._squares.items():
            if name not in self.visit_order:
                ordered.append(sq)
        return ordered

    def get_square(self, name: str) -> Optional[SquareArea]:
        """Ada göre kare alanını döner."""
        return self._squares.get(name)

    def get_next_square(self) -> Optional[SquareArea]:
        """Henüz ziyaret edilmemiş sıradaki kare alanını döner."""
        for name in self.visit_order:
            if name not in self.visited_squares and name in self._squares:
                return self._squares[name]
        return None

    def mark_square_visited(self, name: str) -> bool:
        """Belirtilen kareyi tamamlandı olarak işaretler."""
        if name not in self._squares:
            return False
        self.visited_squares.add(name)
        return True

    def reset_parkour(self, keep_timer: bool = True) -> Dict[str, Any]:
        """
        GPS yüzeye çıkış limiti aşıldığında parkuru başa sarar.
        Şartname gereği 600 saniyelik görev sayacı durdurulmaz (keep_timer=True).
        """
        self.visited_squares.clear()
        self.parkour_reset_count += 1
        return {
            "parkour_reset": True,
            "keep_timer": keep_timer,
            "reset_count": self.parkour_reset_count,
            "next_square": self.get_next_square().name if self.get_next_square() else None,
        }
