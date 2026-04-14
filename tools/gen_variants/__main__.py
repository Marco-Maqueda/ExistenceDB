"""
__main__.py — Entry point for the variant generator tool. Called by the makefile.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .extract import resolve
from .generate import create_variants


# Defines the variants that need to be generated, and the settings they are based on.
VARIANTS_DICT: dict[str, list[str]] = {
    "init":   ["huge-pages", "alloc-policy"],
    "insert": ["eviction-policy"],
    "log":    ["log-level"],
}

# Hard safety cap
MAX_FILES = 500

def main() -> None:
    parser = argparse.ArgumentParser(
        prog="python3 -m tools.variants_generator",
        description="Generate .c stub files for all Enum variant combinations.",
    )
    parser.add_argument(
        "--lib", required=True, metavar="PATH",
        help="Path to src/lib/ where per-function subdirs live.",
    )
    parser.add_argument(
        "--out", required=True, metavar="PATH",
        help="Path to src/generated/ (reserved for the future copy step).",
    )
    parser.add_argument(
        "--dry-run", action="store_true",
        help="Print what would be created without writing any files.",
    )
    parser.add_argument(
        "--verbose", action="store_true",
        help="Print extra detail (passed automatically by Make when V=1).",
    )
    args = parser.parse_args()

    lib_path = Path(args.lib)
    if not lib_path.is_dir():
        print(f"error: lib directory not found: {lib_path}", file=sys.stderr)
        sys.exit(1)

    try:
        resolved = resolve(VARIANTS_DICT)
        create_variants(
            lib_path,
            resolved,
            max_files=MAX_FILES,
            dry_run=args.dry_run,
            verbose=args.verbose,
        )
    except (KeyError, TypeError, NotADirectoryError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()