"""
validators.py — Constraint validators for configuration values.

All validators support the `in` operator via __contains__, and can be composed
with the `|` operator (Union). They operate on already-coerced values.
"""

import re as _re

class Validator:
    """Base class. Grants every subclass the `|` composition operator."""

    def __or__(self, other: "Validator") -> "Union":
        return Union(self, other)

    def __ror__(self, other: "Validator") -> "Union":
        return Union(other, self)


class Regex(Validator):
    """Matches if the value is a string that fully matches the regex pattern."""

    def __init__(self, pattern: str) -> None:
        self._rx = _re.compile(pattern)

    def __contains__(self, value: object) -> bool:
        return isinstance(value, str) and bool(self._rx.fullmatch(value))

    def __repr__(self) -> str:
        return f"Regex({self._rx.pattern!r})"


class Enum(Validator):
    """Matches if the value is one of the given allowed literals."""

    def __init__(self, *values: object) -> None:
        self._values = set(values)

    def __contains__(self, value: object) -> bool:
        return value in self._values

    def __repr__(self) -> str:
        return f"Enum({', '.join(repr(v) for v in sorted(self._values, key=str))})"


class Range(Validator):
    """Matches if the value is an integer in the half-open interval [lo, hi)."""

    def __init__(self, lo: int, hi: int) -> None:
        self._lo = lo
        self._hi = hi

    def __contains__(self, value: object) -> bool:
        return isinstance(value, int) and not isinstance(value, bool) and self._lo <= value < self._hi

    def __repr__(self) -> str:
        return f"Range({self._lo}, {self._hi})"


class Union(Validator):
    """Matches if the value is accepted by *any* of the composed validators.
    Created automatically by the `|` operator — do not instantiate directly.
    """

    def __init__(self, *validators: Validator) -> None:
        # Flatten nested Unions so repr stays readable
        flat: list[Validator] = []
        for v in validators:
            if isinstance(v, Union):
                flat.extend(v._validators)
            else:
                flat.append(v)
        self._validators = tuple(flat)

    def __contains__(self, value: object) -> bool:
        return any(value in v for v in self._validators)

    def __repr__(self) -> str:
        return " | ".join(repr(v) for v in self._validators)


# ── Pre-built convenience validators ──────────────────────────────────────────

Bool    = Enum(True, False)
OptBool = Enum(True, False, None)   # for fields that accept True/False/None