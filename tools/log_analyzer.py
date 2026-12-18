#!/usr/bin/env python3
"""Analyze nginx/Apache combined-format access logs.

Examples:
  log_analyzer.py /var/log/nginx/access.log --top 5
  tail -n 5000 access.log | log_analyzer.py --max-error-rate 1.0
"""
import argparse
import re
import sys
from collections import Counter

LINE = re.compile(
    r'^(?P<ip>\S+) \S+ \S+ \[(?P<ts>[^\]]+)\] '
    r'"(?P<method>\S+) (?P<path>\S+) [^"]*" (?P<status>\d{3}) (?P<size>\S+)'
)


def parse(lines):
    for line in lines:
        m = LINE.match(line)
        if m:
            yield m.groupdict()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("logfile", nargs="?", help="log file path (default: stdin)")
    ap.add_argument("--top", type=int, default=5, help="how many top IPs/paths to show")
    ap.add_argument("--max-error-rate", type=float, default=None,
                    help="exit 1 if the 5xx percentage exceeds this value")
    args = ap.parse_args()

    f = open(args.logfile, errors="replace") if args.logfile else sys.stdin
    with f:
        entries = list(parse(f))

    total = len(entries)
    if total == 0:
        print("No parsable log lines found.", file=sys.stderr)
        return 2

    status = Counter(e["status"] for e in entries)
    errors_5xx = sum(c for s, c in status.items() if s.startswith("5"))
    rate = errors_5xx / total * 100

    print(f"Requests: {total}")
    print(f"5xx rate: {rate:.2f}% ({errors_5xx} errors)")
    print("\nStatus codes:")
    for code, count in sorted(status.items()):
        print(f"  {code}: {count}")
    print(f"\nTop {args.top} IPs:")
    for ip, count in Counter(e["ip"] for e in entries).most_common(args.top):
        print(f"  {ip:<18} {count}")
    print(f"\nTop {args.top} paths:")
    for path, count in Counter(e["path"] for e in entries).most_common(args.top):
        print(f"  {path:<40} {count}")

    if args.max_error_rate is not None and rate > args.max_error_rate:
        print(f"\nFAIL: 5xx rate {rate:.2f}% > {args.max_error_rate}%", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
