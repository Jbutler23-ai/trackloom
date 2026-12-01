import argparse
import json
from pathlib import Path
import sys

from .traversal import simulate


def main():
    parser = argparse.ArgumentParser(description="Schedule a fictional line of exclusive blocks.")
    parser.add_argument("schedule", type=Path)
    args = parser.parse_args()
    try:
        manifest = json.loads(args.schedule.read_text(encoding="utf-8"))
        print(json.dumps(simulate(manifest), indent=2, allow_nan=False))
    except (OSError, ValueError) as error:
        print(f"trackloom: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
