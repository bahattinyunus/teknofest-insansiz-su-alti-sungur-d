"""SUNGUR D — TEKNOFEST 2027 Ileri Kategori: Downward Vision & Geolocation Module."""

from dataclasses import dataclass
from datetime import datetime, timezone
import math

EARTH_RADIUS_M = 6378137.0


@dataclass
class DetectionResult:
    """Structured target detection with projected world coordinates and square ID."""

    detected: bool
    label: str = ""
    confidence: float = 0.0
    bbox: tuple = ()
    pixel_center: tuple = ()
    timestamp: str = ""
    world_x: float = 0.0
    world_y: float = 0.0
    lat: float = 0.0
    lon: float = 0.0
    square_id: str = "OUT_OF_BOUNDS"
    frame_snapshot_path: str = ""
    data_source: str = "REAL_HARDWARE"


def _extract_field(obj, key, default=0.0):
    """Read a field from either a dict or an attribute-bearing object."""
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


class VisionSystem:
    """
    Downward camera vision processing and world-frame geolocation.

    Accepts detections produced by a real CV backend (no synthetic/random
    detections), projects pixel coordinates to local NED and WGS-84 lat/lon,
    and classifies targets into competition mission squares.
    """

    def __init__(
        self,
        frame_size=(640, 480),
        fov_h_deg: float = 70.0,
        fov_v_deg: float = 55.0,
        min_confidence: float = 0.65,
        sim_mode: bool = False,
    ):
        self.frame_size = (int(frame_size[0]), int(frame_size[1]))
        self.fov_h_deg = float(fov_h_deg)
        self.fov_v_deg = float(fov_v_deg)
        self.min_confidence = float(min_confidence)
        self.sim_mode = bool(sim_mode)
        self.light_intensity_pct = 0

    @property
    def data_source(self) -> str:
        return "SIMULATION" if self.sim_mode else "REAL_HARDWARE"

    def set_light_intensity(self, pct: int) -> int:
        """Clamp underwater illumination intensity to [0, 100] percent."""
        clamped = max(0, min(100, int(pct)))
        self.light_intensity_pct = clamped
        return clamped

    def project_pixel_to_world(
        self,
        u: float,
        v: float,
        vehicle_pose,
        altitude_m: float,
    ) -> tuple:
        """
        Project downward-camera pixel (u, v) to local NED (world_x, world_y).

        Convention:
        - u increases right (starboard), v increases downward in image (aft).
        - NED x is North, y is East, heading_deg is clockwise from North.
        """
        width, height = self.frame_size
        alt = max(0.0, float(altitude_m))

        pose_x = float(_extract_field(vehicle_pose, "x", 0.0))
        pose_y = float(_extract_field(vehicle_pose, "y", 0.0))
        heading_deg = float(_extract_field(vehicle_pose, "heading_deg", 0.0))

        norm_u = (float(u) - width / 2.0) / (width / 2.0)
        norm_v = (height / 2.0 - float(v)) / (height / 2.0)

        half_w = alt * math.tan(math.radians(self.fov_h_deg / 2.0))
        half_h = alt * math.tan(math.radians(self.fov_v_deg / 2.0))

        body_forward = norm_v * half_h
        body_right = norm_u * half_w

        rad = math.radians(heading_deg)
        cos_h = math.cos(rad)
        sin_h = math.sin(rad)

        dx_north = body_forward * cos_h - body_right * sin_h
        dy_east = body_forward * sin_h + body_right * cos_h

        return (round(pose_x + dx_north, 4), round(pose_y + dy_east, 4))

    @staticmethod
    def _ned_to_latlon(
        world_x: float,
        world_y: float,
        origin_lat: float,
        origin_lon: float,
    ) -> tuple:
        """Convert local NED offsets (meters) to WGS-84 (lat, lon)."""
        dlat = (world_x / EARTH_RADIUS_M) * (180.0 / math.pi)
        cos_lat = math.cos(math.radians(origin_lat))
        if abs(cos_lat) < 1e-9:
            dlon = 0.0
        else:
            dlon = (world_y / (EARTH_RADIUS_M * cos_lat)) * (180.0 / math.pi)
        return (round(origin_lat + dlat, 7), round(origin_lon + dlon, 7))

    def classify_square(self, x: float, y: float, squares) -> str:
        """
        Classify local (x, y) into a competition square using inclusive borders.

        Per TEKNOFEST 2027 Madde 7.3.1, targets on the boundary of a square
        are counted as inside that square.
        """
        if not squares:
            return "OUT_OF_BOUNDS"

        px = float(x)
        py = float(y)
        for sq in squares:
            name = _extract_field(sq, "name", "")
            cx = float(_extract_field(sq, "center_x", 0.0))
            cy = float(_extract_field(sq, "center_y", 0.0))
            half_size = float(_extract_field(sq, "size_m", 0.0)) / 2.0
            if abs(px - cx) <= half_size and abs(py - cy) <= half_size:
                return str(name)
        return "OUT_OF_BOUNDS"

    def process_frame(
        self,
        frame_detections,
        vehicle_pose,
        squares,
        origin_lat: float = 37.0123,
        origin_lon: float = 27.4210,
    ) -> DetectionResult:
        """
        Select the highest-confidence valid detection and geolocate it.
        """
        ts = datetime.now(timezone.utc).isoformat()
        source = self.data_source

        if not frame_detections:
            return DetectionResult(detected=False, timestamp=ts, data_source=source)

        qualified = [
            det for det in frame_detections
            if float(_extract_field(det, "confidence", 0.0)) >= self.min_confidence
        ]
        if not qualified:
            return DetectionResult(detected=False, timestamp=ts, data_source=source)

        best = max(qualified, key=lambda d: float(_extract_field(d, "confidence", 0.0)))
        bbox = tuple(_extract_field(best, "bbox", (0.0, 0.0, 0.0, 0.0)))
        x1, y1, x2, y2 = bbox
        u = (float(x1) + float(x2)) / 2.0
        v = (float(y1) + float(y2)) / 2.0

        alt = _extract_field(vehicle_pose, "altitude_m", None)
        if alt is None:
            alt = _extract_field(vehicle_pose, "altitude", 1.5)

        world_x, world_y = self.project_pixel_to_world(u, v, vehicle_pose, float(alt))
        lat, lon = self._ned_to_latlon(world_x, world_y, float(origin_lat), float(origin_lon))
        square_id = self.classify_square(world_x, world_y, squares)

        return DetectionResult(
            detected=True,
            label=str(_extract_field(best, "label", "")),
            confidence=round(float(_extract_field(best, "confidence", 0.0)), 4),
            bbox=bbox,
            pixel_center=(round(u, 2), round(v, 2)),
            timestamp=ts,
            world_x=world_x,
            world_y=world_y,
            lat=lat,
            lon=lon,
            square_id=square_id,
            frame_snapshot_path=str(_extract_field(best, "frame_snapshot_path", "")),
            data_source=source,
        )
