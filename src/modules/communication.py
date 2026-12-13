"""SUNGUR D — TEKNOFEST 2027 Ileri Kategori: Telemetry & Command Lock Module."""

from datetime import datetime, timezone

VALID_MODES = {"STANDBY", "PREP", "AUTONOMOUS", "COMPLETED", "ABORTED"}
AUTONOMOUS_ALLOWED_COMMANDS = {"ABORT", "CANCEL"}
PREP_ALLOWED_COMMANDS = {"START", "SET_FINISH_WAYPOINT", "SET_VISIT_ORDER", "ABORT"}


class CommunicationSystem:
    """
    GCS telemetry & uplink command gatekeeper.

    Enforces TEKNOFEST 2027 Madde 7.2.2 & 7.3.2.3: during AUTONOMOUS mode,
    only ABORT/CANCEL commands are accepted; all other uplink commands are
    rejected and audited via ``unauthorized_uplink_attempts``.
    """

    def __init__(
        self,
        category: str = "ILERI",
        vehicle_name: str = "SUNGUR D",
        telemetry_freq: float = 2.0,
    ):
        self.category = str(category)
        self.vehicle_name = str(vehicle_name)
        self.telemetry_freq = float(telemetry_freq)
        self.mode = "STANDBY"
        self.unauthorized_uplink_attempts = 0
        self.last_telemetry = None

    def set_mode(self, mode: str) -> str:
        """Transition communication gatekeeper to a valid operational mode."""
        normalized = str(mode).upper()
        if normalized not in VALID_MODES:
            raise ValueError(f"Invalid mode '{mode}'. Must be one of {sorted(VALID_MODES)}.")
        self.mode = normalized
        return self.mode

    def send_telemetry(self, payload: dict) -> dict:
        """Package telemetry with vehicle identity, category, mode, and UTC timestamp."""
        packet = dict(payload) if isinstance(payload, dict) else {"data": payload}
        packet["vehicle_name"] = self.vehicle_name
        packet["category"] = self.category
        packet["mode"] = self.mode
        packet["timestamp"] = datetime.now(timezone.utc).isoformat()
        self.last_telemetry = packet
        return packet

    def receive_command(self, cmd: dict) -> dict:
        """
        Validate an incoming GCS command against current mode rules.

        During AUTONOMOUS mode, strictly enforces telemetry-only lock:
        only ABORT or CANCEL is permitted.
        """
        if not isinstance(cmd, dict):
            self.unauthorized_uplink_attempts += 1
            return {
                "accepted": False,
                "command": "",
                "mode": self.mode,
                "reason": "INVALID_COMMAND_FORMAT",
            }

        cmd_type = str(cmd.get("type", "")).upper()

        if self.mode == "AUTONOMOUS":
            if cmd_type in AUTONOMOUS_ALLOWED_COMMANDS:
                return {
                    "accepted": True,
                    "command": cmd_type,
                    "mode": self.mode,
                    "reason": "EMERGENCY_OVERRIDE_ALLOWED",
                }
            self.unauthorized_uplink_attempts += 1
            return {
                "accepted": False,
                "command": cmd_type,
                "mode": self.mode,
                "reason": "TELEMETRY_ONLY_LOCK",
            }

        if self.mode in {"STANDBY", "PREP"}:
            if cmd_type in PREP_ALLOWED_COMMANDS:
                return {
                    "accepted": True,
                    "command": cmd_type,
                    "mode": self.mode,
                    "reason": "OK",
                }
            self.unauthorized_uplink_attempts += 1
            return {
                "accepted": False,
                "command": cmd_type,
                "mode": self.mode,
                "reason": "COMMAND_NOT_ALLOWED_IN_MODE",
            }

        self.unauthorized_uplink_attempts += 1
        return {
            "accepted": False,
            "command": cmd_type,
            "mode": self.mode,
            "reason": "MISSION_TERMINATED",
        }
