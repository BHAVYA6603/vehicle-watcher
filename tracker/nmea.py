"""NMEA GPS sentence parser, GSM SMS alert formatter, and immobilization command handler."""

from dataclasses import dataclass


@dataclass(frozen=True)
class GpsFix:
    """Parsed GPS coordinates and speed from an NMEA sentence."""

    valid: bool
    latitude: float
    longitude: float
    speed_kmph: float = 0.0


def _nmea_deg_min_to_decimal(raw: str, hemi: str) -> float:
    if not raw or "." not in raw:
        raise ValueError("Invalid NMEA coordinate")
    dot_idx = raw.index(".")
    deg_digits = dot_idx - 2
    degrees = float(raw[:deg_digits])
    minutes = float(raw[deg_digits:])
    decimal = degrees + (minutes / 60.0)
    if hemi in ("S", "W"):
        decimal = -decimal
    return round(decimal, 6)


def parse_gprmc(sentence: str) -> GpsFix:
    """Parse a standard NMEA $GPRMC sentence into decimal degrees."""
    clean = sentence.strip().split("*")[0]
    parts = clean.split(",")
    if len(parts) < 8 or not parts[0].endswith("RMC"):
        raise ValueError("Unsupported NMEA sentence; expected $GPRMC")

    status = parts[2]
    if status != "A":
        return GpsFix(valid=False, latitude=0.0, longitude=0.0, speed_kmph=0.0)

    lat = _nmea_deg_min_to_decimal(parts[3], parts[4])
    lon = _nmea_deg_min_to_decimal(parts[5], parts[6])
    knots = float(parts[7]) if parts[7] else 0.0
    return GpsFix(valid=True, latitude=lat, longitude=lon, speed_kmph=round(knots * 1.852, 2))


def format_theft_sms(vehicle_id: str, reason: str, fix: GpsFix) -> str:
    """Format an owner GSM SMS theft alert with a Google Maps coordinate link."""
    if fix.valid:
        loc = f"https://maps.google.com/?q={fix.latitude:.6f},{fix.longitude:.6f}"
    else:
        loc = "GPS_NO_FIX"
    return f"ALERT [{vehicle_id}]: {reason} | Location: {loc} | Speed: {fix.speed_kmph:.1f} km/h"


def evaluate_remote_command(command_text: str, expected_passkey: str) -> tuple[bool, str]:
    """Validate passkey-authenticated LOCK / UNLOCK / LOCATE GSM commands."""
    tokens = command_text.strip().upper().split()
    if len(tokens) != 2:
        return False, "INVALID_FORMAT"
    action, passkey = tokens
    if passkey != expected_passkey.upper():
        return False, "AUTH_FAILED"
    if action in ("LOCK", "UNLOCK", "LOCATE"):
        return True, action
    return False, "UNKNOWN_ACTION"
