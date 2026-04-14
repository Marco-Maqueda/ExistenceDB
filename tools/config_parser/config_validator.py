from .schema import *

class ConfigError(Exception):
    """Raised when the user-supplied config is invalid.

    str(err) gives a formatted, human-readable summary of every violation.
    err.errors is the raw list of strings if the caller needs to inspect them.
    """

    def __init__(self, errors: list[str]) -> None:
        self.errors = errors
        lines = "\n".join(f"  • {e}" for e in errors)
        super().__init__(f"Configuration is invalid ({len(errors)} error(s)):\n{lines}")


def validate(raw: dict) -> dict:
    
    errors: list[str] = []
    result: dict      = {}
    
    # ── Stage 1: unknown keys ─────────────────────────────────────────────────
    for key in raw:
        if key not in SCHEMA:
            errors.append(f"Unknown setting {key!r}.")

    # ── Stage 2 & 3: coerce + validate each supplied key ─────────────────────
    for key, spec in SCHEMA.items():
        if key not in raw:
            continue

        value = raw[key]

        # Coerce
        if spec.coerce is not None:
            try:
                value = spec.coerce(value)
            except (CoerceError, ValueError, TypeError) as exc:
                errors.append(f"{key!r}: {exc}")
                continue
        
        # Validate
        # TODO: Decide what to do with None
        if value is not None and spec.validator is not None:
            if value not in spec.validator:
                errors.append(
                    f"{key!r}: {value!r} is not a valid value "
                    f"(expected {spec.validator})."
                )
                continue
        
        # Append valid value
        result[key] = value

    # ── Stage 4: fill defaults ────────────────────────────────────────────────
    for key, spec in SCHEMA.items():
        if key in result:
            continue
        if isinstance(spec.default, type(REQUIRED)):
            errors.append(f"{key!r}: required but not provided.")
        else:
            result[key] = spec.default

    # Invariance checking cannot be done if the user settings aren't valid.
    # Therefore we raise the found ConfigError errors if any.
    if errors:
        raise ConfigError(errors)
    
    # ── Stage 5: cross-field invariants ──────────────────────────────────────
    for inv in INVARIANTS:
        if inv.when(result) and not inv.check(result):
            errors.append(inv.message)

    if errors:
        raise ConfigError(errors)
    
    return result