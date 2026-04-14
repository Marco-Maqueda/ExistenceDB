"""
extract.py — Resolves VARIANTS_DICT entries against the config_parser schema, returning concrete
flags and their values.
Raises immediately if a non-Enum validator is referenced from the schema.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Allow running from project root without installing the package
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from ..config_parser.schema import SCHEMA
from ..config_parser.schema.validators import Validator, Enum, Union

def _collect_enum_values(validator: Validator, key: str) -> list:
    """
    Recursively collect accepted values from an Enum or Union-of-Enums.
    Raises TypeError on any non-Enum leaf (Range, Regex, Bool, …).
    """
    if isinstance(validator, Enum):
        return list(validator.values)          # adjust attr name to match your Enum

    if isinstance(validator, Union):
        result = []
        for child in validator.validators:     # adjust attr name to match your Union
            result.extend(_collect_enum_values(child, key))
        return result

    raise TypeError(
        f"Setting '{key}' uses {type(validator).__name__}, "
        "but only Enum (or Union of Enums) is allowed in VARIANTS_DICT."
    )


def resolve(variants_dict: dict[str, list[str]]) -> dict[str, dict[str, list]]:
    """
    Returns { func: { setting_key: [val, val, ...] } }

    Raises:
        KeyError  — key missing from schema
        TypeError — validator is not Enum-based
    """
    resolved: dict[str, dict[str, list]] = {}

    for func, keys in variants_dict.items():
        resolved[func] = {}
        for key in keys:
            if key not in SCHEMA:
                raise KeyError(f"[{func}] '{key}' not found in schema.")

            field = SCHEMA[key]

            if field.validator is None:
                raise TypeError(
                    f"[{func}] '{key}' has no validator — cannot derive Enum values."
                )

            resolved[func][key] = _collect_enum_values(field.validator, key)

    return resolved