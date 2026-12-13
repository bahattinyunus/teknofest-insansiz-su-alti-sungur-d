"""SUNGUR D — TEKNOFEST 2027 Ileri Kategori: Multi-Frame Target Verification Tracker."""

from collections import Counter, deque
import math


def _get(obj, key, default=None):
    """Read a field from a dataclass/object or dict."""
    if isinstance(obj, dict):
        return obj.get(key, default)
    return getattr(obj, key, default)


class ObjectTracker:
    """
    Multi-frame temporal target verifier and pixel-error tracker.

    Eliminates single-frame underwater false positives by requiring consistent
    world-frame observations across ``min_confirmations`` consecutive frames.
    """

    def __init__(
        self,
        frame_size=(640, 480),
        min_confirmations: int = 3,
        max_world_jump_m: float = 2.0,
    ):
        self.frame_size = (int(frame_size[0]), int(frame_size[1]))
        self.frame_center = (self.frame_size[0] / 2.0, self.frame_size[1] / 2.0)
        self.min_confirmations = max(1, int(min_confirmations))
        self.max_world_jump_m = float(max_world_jump_m)
        self.is_locked = False
        self._history = deque(maxlen=max(self.min_confirmations * 2, 10))

    def reset(self) -> None:
        """Clear lock status and observation history."""
        self.is_locked = False
        self._history.clear()

    def update(self, detection) -> dict:
        """
        Ingest a DetectionResult (or dict) and perform temporal verification.
        """
        if detection is None or not bool(_get(detection, "detected", False)):
            self.reset()
            return {
                "confirmed": False,
                "is_locked": False,
                "confirmations": 0,
                "label": "",
                "world_x": 0.0,
                "world_y": 0.0,
                "lat": 0.0,
                "lon": 0.0,
                "square_id": "OUT_OF_BOUNDS",
                "confidence": 0.0,
                "pixel_center": (),
            }

        world_x = float(_get(detection, "world_x", 0.0))
        world_y = float(_get(detection, "world_y", 0.0))
        lat = float(_get(detection, "lat", 0.0))
        lon = float(_get(detection, "lon", 0.0))
        square_id = str(_get(detection, "square_id", "OUT_OF_BOUNDS"))
        confidence = float(_get(detection, "confidence", 0.0))
        label = str(_get(detection, "label", ""))
        pixel_center = tuple(_get(detection, "pixel_center", ()) or ())

        if self._history:
            prev = self._history[-1]
            jump = math.hypot(world_x - prev["world_x"], world_y - prev["world_y"])
            if jump > self.max_world_jump_m:
                self.reset()

        self._history.append(
            {
                "label": label,
                "world_x": world_x,
                "world_y": world_y,
                "lat": lat,
                "lon": lon,
                "square_id": square_id,
                "confidence": confidence,
                "pixel_center": pixel_center,
            }
        )

        count = len(self._history)
        confirmed = count >= self.min_confirmations
        self.is_locked = confirmed

        avg_x = sum(item["world_x"] for item in self._history) / count
        avg_y = sum(item["world_y"] for item in self._history) / count
        avg_lat = sum(item["lat"] for item in self._history) / count
        avg_lon = sum(item["lon"] for item in self._history) / count
        avg_conf = sum(item["confidence"] for item in self._history) / count

        sq_counts = Counter(item["square_id"] for item in self._history)
        best_square = sq_counts.most_common(1)[0][0]

        return {
            "confirmed": confirmed,
            "is_locked": self.is_locked,
            "confirmations": count,
            "label": label,
            "world_x": round(avg_x, 4),
            "world_y": round(avg_y, 4),
            "lat": round(avg_lat, 7),
            "lon": round(avg_lon, 7),
            "square_id": best_square,
            "confidence": round(avg_conf, 4),
            "pixel_center": pixel_center,
        }

    def calculate_tracking_error(self, target_coords) -> tuple:
        """Compute pixel offset (error_x, error_y) from frame center."""
        if not target_coords or len(target_coords) < 2:
            return (0.0, 0.0)
        error_x = float(target_coords[0]) - self.frame_center[0]
        error_y = float(target_coords[1]) - self.frame_center[1]
        return (error_x, error_y)
