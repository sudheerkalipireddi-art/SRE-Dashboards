#!/usr/bin/env python3
"""Flag Docker containers that are not running or are unhealthy.

Example:
  docker_status.py --ignore buildkit
"""
import argparse
import json
import sys

from common import run


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--ignore", nargs="*", default=[], help="container names to skip")
    args = ap.parse_args()

    rc, out, err = run(["docker", "ps", "-a", "--format", "{{json .}}"])
    if rc != 0:
        print(f"docker failed: {err}", file=sys.stderr)
        return 2

    problems = 0
    for line in out.splitlines():
        c = json.loads(line)
        name, state, status = c["Names"], c["State"], c["Status"]
        if name in args.ignore:
            continue
        if state != "running" or "unhealthy" in status:
            print(f"PROBLEM {name}: state={state} status={status}", file=sys.stderr)
            problems += 1
        else:
            print(f"OK      {name}: {status}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
