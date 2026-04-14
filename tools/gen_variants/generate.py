"""
generate.py — Builds filenames and writes stub .c files for every VARIANT_DICT
key value combination.
"""

from __future__ import annotations

from itertools import product
from pathlib import Path


def _normalize(s: str) -> str:
    """Produce a filesystem-safe token."""
    return str(s).lower().replace("-", "_").replace("+", "_plus_")


def build_filename(func: str, keys: list[str], combo: tuple) -> str:
    """"""
    parts = [f"{_normalize(k)}_{_normalize(v)}" for k, v in zip(keys, combo)]
    return func + "__" + "__".join(parts) + ".c"


_STUB = """\
/* AUTO-GENERATED STUB — fill in implementation
 * function : {func}
{settings_block}
 */
#include "{func}.h"
"""

def _stub_content(func: str, keys: list[str], combo: tuple) -> str:
    block = "\n".join(f" * {k:<24} {v}" for k, v in zip(keys, combo))
    return _STUB.format(func=func, settings_block=block)

def create_variants(
    lib_path: Path,
    resolved: dict[str, dict[str, list]],
    max_files: int,
    dry_run: bool = False,
    verbose: bool = False,
) -> None:
    total = 0

    for func, settings in resolved.items():
        func_dir = lib_path / func

        if not func_dir.is_dir():
            raise NotADirectoryError(
                f"Variant directory not found: {func_dir}\n"
                "Create it (empty) before running gen."
            )

        keys   = list(settings.keys())
        combos = list(product(*[settings[k] for k in keys]))

        print(f"[{func}]  {len(combos)} combination(s)")
        if verbose:
            for key, vals in settings.items():
                print(f"  {key}: {vals}")

        for combo in combos:
            if total >= max_files:
                raise RuntimeError(
                    f"Hard cap of {max_files} files reached. "
                    "Raise MAX_FILES in __main__.py if intentional."
                )

            filename = build_filename(func, keys, combo)
            filepath = func_dir / filename

            if filepath.exists():
                if verbose:
                    print(f"  skip    {filename}")
                continue

            if not dry_run:
                filepath.write_text(_stub_content(func, keys, combo))

            print(f"  {'dry-run' if dry_run else 'create'}  {filename}")
            total += 1

    print(f"\n{'Would create' if dry_run else 'Created'} {total} file(s).")