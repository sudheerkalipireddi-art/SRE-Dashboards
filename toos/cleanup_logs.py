#!/usr/bin/env python3
"""Delete old files. Dry run unless --apply is given.

Examples:
  cleanup_logs.py /var/log/myapp --days 14              # preview only
  cleanup_logs.py /var/log/myapp --days 14 --apply      # really delete
  cleanup_logs.py /tmp/dumps --pattern "*.hprof" --days 3
"""
import argparse
import sys
import time
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("directory", type=Path)
    ap.add_argument("--days", type=int, default=14, help="delete files older than this")
    ap.add_argument("--pattern", default="*.log*", help="glob pattern (default: *.log*)")
    ap.add_argument("--apply", action="store_true", help="actually delete (default: dry run)")
    args = ap.parse_args()

    if not args.directory.is_dir():
        print(f"Not a directory: {args.directory}", file=sys.stderr)
        return 2

    cutoff = time.time() - args.days * 86400
    count, freed = 0, 0
    for path in args.directory.rglob(args.pattern):
        if not path.is_file() or path.is_symlink():
            continue
        if path.stat().st_mtime < cutoff:
            size = path.stat().st_size
            count += 1
            freed += size
            print(f"{'DELETE' if args.apply else 'would delete'}: {path} ({size / 1e6:.1f} MB)")
            if args.apply:
                path.unlink()

    mode = "Freed" if args.apply else "Would free"
    print(f"{mode} {freed / 1e6:.1f} MB across {count} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
