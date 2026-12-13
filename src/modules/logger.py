"""SUNGUR D — TEKNOFEST 2027 Ileri Kategori: Crash-Safe JSONL Blackbox Logger."""

from datetime import datetime, timezone
import json
import os
import threading


class DataLogger:
    """
    Thread-safe, O(1) append-only JSON Lines (.jsonl) blackbox logger.

    Automatically segregates REAL_HARDWARE logs into ``<log_dir>/real/`` and
    SIMULATION logs into ``<log_dir>/sim/``, writes an immutable session header
    on line 1, and produces a verification summary JSON for TEKNOFEST 2027
    Madde 8.2.4 Test & Verification evidence.
    """

    def __init__(
        self,
        log_dir: str = "logs",
        mode: str = "REAL_HARDWARE",
        vehicle_name: str = "SUNGUR D",
        category: str = "ILERI",
    ):
        self.log_dir = str(log_dir)
        self.mode = str(mode).upper()
        self.vehicle_name = str(vehicle_name)
        self.category = str(category)

        subdir = "sim" if self.mode in {"SIMULATION", "SIM"} else "real"
        self.session_dir = os.path.join(self.log_dir, subdir)
        os.makedirs(self.session_dir, exist_ok=True)

        now_utc = datetime.now(timezone.utc)
        self.started_at = now_utc.isoformat()
        ts_slug = now_utc.strftime("%Y%m%d_%H%M%S_%f")
        self.log_file = os.path.join(self.session_dir, f"session_{ts_slug}.jsonl")

        self._lock = threading.Lock()
        self.record_count = 0
        self.fault_count = 0

        header = {
            "type": "SESSION_HEADER",
            "vehicle_name": self.vehicle_name,
            "category": self.category,
            "mode": self.mode,
            "started_at": self.started_at,
        }
        self._append_record(header)

    def _append_record(self, record: dict) -> None:
        """Append a single JSON line under lock and flush immediately."""
        line = json.dumps(record, ensure_ascii=False)
        with self._lock:
            with open(self.log_file, "a", encoding="utf-8") as fh:
                fh.write(line + "\n")
                fh.flush()

    def log_state(
        self,
        state: str,
        telemetry: dict,
        mission_status: str = "ACTIVE",
        event=None,
    ) -> dict:
        """Append a structured state/telemetry snapshot record."""
        entry = {
            "type": "STATE",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "state": state,
            "telemetry": telemetry,
            "mission_status": mission_status,
        }
        if event is not None:
            entry["event"] = event

        self._append_record(entry)
        with self._lock:
            self.record_count += 1
        return entry

    def log_fault(
        self,
        fault_code: str,
        subsystem: str,
        severity: str,
        detail: str,
    ) -> dict:
        """Append a structured fault record for Madde 8.2.4 verification logs."""
        entry = {
            "type": "FAULT",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "fault_code": str(fault_code),
            "subsystem": str(subsystem),
            "severity": str(severity),
            "detail": str(detail),
        }
        self._append_record(entry)
        with self._lock:
            self.record_count += 1
            self.fault_count += 1
        return entry

    def write_summary(self) -> str:
        """Write a companion *_summary.json file and return its path."""
        base, _ = os.path.splitext(self.log_file)
        summary_path = f"{base}_summary.json"
        with self._lock:
            summary = {
                "vehicle_name": self.vehicle_name,
                "category": self.category,
                "mode": self.mode,
                "started_at": self.started_at,
                "ended_at": datetime.now(timezone.utc).isoformat(),
                "log_file": self.log_file,
                "total_records": self.record_count,
                "fault_count": self.fault_count,
            }
            with open(summary_path, "w", encoding="utf-8") as fh:
                json.dump(summary, fh, indent=2, ensure_ascii=False)
        return summary_path
