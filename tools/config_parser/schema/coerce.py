"""
coerce.py — Type coercion functions for raw configuration values.

Each function takes a raw value (string, int, bool, or None depending on the
source format) and returns the canonical Python type, or raises CoerceError.
"""

from __future__ import annotations
import re as _re


class CoerceError(ValueError):
    """Raised when a value cannot be converted to the required type."""


# ── Boolean ───────────────────────────────────────────────────────────────────

_BOOL_STRINGS: dict[str, bool] = {
    "true": True,   "false": False,
    "yes":  True,   "no":    False,
    "on":   True,   "off":   False,
}

def to_bool(value: object) -> bool:
    """
    Converts common boolean representations to True/False.
    Passes actual booleans through unchanged.
    """
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in _BOOL_STRINGS:
            return _BOOL_STRINGS[normalized]
    raise CoerceError(
        f"Cannot interpret {value!r} as a boolean."
        f"Accepted strings: {sorted(_BOOL_STRINGS)}."
    )


# ── Integer ───────────────────────────────────────────────────────────────────

def to_int(value: object) -> int:
    """Converts integer-like strings to int. Rejects booleans (bool subclasses int)."""
    if isinstance(value, bool):
        raise CoerceError(f"Expected an integer, got boolean {value!r}.")
    if isinstance(value, int):
        return value
    if isinstance(value, str) and value.strip().lstrip("-").isdecimal():
        return int(value.strip())
    raise CoerceError(f"Cannot interpret {value!r} as an integer.")


# ── String helpers ────────────────────────────────────────────────────────────

def to_lowercase(value: object) -> str | bool:
    """
    Lowercases strings for case-insensitive enum matching.
    Passes booleans through — some enum fields accept both strings and False.
    """
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower()
    raise CoerceError(f"Expected a string, got {type(value).__name__!r}.")


def to_path(value: object) -> str | bool:
    """
    Strips and validates a filesystem path string.
    Passes False through — False conventionally means 'disabled / use stdout'.
    """
    if value is False:
        return False
    if isinstance(value, str):
        stripped = value.strip()
        if not stripped:
            raise CoerceError("Path must not be an empty string.")
        return stripped
    raise CoerceError(f"Expected a path string or False, got {type(value).__name__!r}.")


# ── Size ──────────────────────────────────────────────────────────────────────

_SIZE_UNITS: dict[str, int] = {
    "b"  : 1,
    "kb" : 1_000,       "kib": 1_024,
    "mb" : 1_000 ** 2,  "mib": 1_024 ** 2,
    "gb" : 1_000 ** 3,  "gib": 1_024 ** 3,
    "tb" : 1_000 ** 4,  "tib": 1_024 ** 4,
}

def to_size(value: object) -> int:
    """Converts a human-readable size string to bytes (integer).
    '64KB' → 64_000, '64KiB' → 65_536, '1GiB' → 1_073_741_824.
    A bare integer or plain decimal string is treated as raw bytes.
    """
    if isinstance(value, bool):
        raise CoerceError(f"Expected a size string or integer, got boolean {value!r}.")
    if isinstance(value, int):
        return value
    if not isinstance(value, str):
        raise CoerceError(f"Expected a size string, got {type(value).__name__!r}.")

    s = value.strip()
    match = _re.fullmatch(r"(\d+)\s*([A-Za-z]*)", s)
    if not match:
        raise CoerceError(f"Cannot parse size {s!r}. Expected format: '64MB', '1GiB', etc.")

    number = int(match.group(1))
    unit   = match.group(2).lower() or "b"

    if unit not in _SIZE_UNITS:
        raise CoerceError(
            f"Unknown size unit {unit!r}. Accepted: {sorted(_SIZE_UNITS)}."
        )
    return number * _SIZE_UNITS[unit]