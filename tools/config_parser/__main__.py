import argparse
import sys

from .config_loader    import load
from .config_validator import validate
from .header_generator import generate

def main() -> None:
    parser = argparse.ArgumentParser(description="ExistenceDB config parser")
    parser.add_argument("config", help="Path to config file (.json, .toml, .yaml, .ini)")
    parser.add_argument("-o", "--output", default="config.h", help="Output header file")
    args = parser.parse_args()

    try:
        raw = load(args.config)
        cfg = validate(raw)
        generate(cfg, args.output)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()