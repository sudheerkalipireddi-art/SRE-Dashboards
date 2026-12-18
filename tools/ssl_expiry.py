#!/usr/bin/env python3
"""Warn when TLS certificates are close to expiry.

Examples:
  ssl_expiry.py example.com github.com --warn-days 21
  ssl_expiry.py internal.corp:8443
"""
import argparse
import socket
import ssl
import sys
from datetime import datetime, timezone


def days_left(host: str, port: int = 443, timeout: float = 5) -> int:
    ctx = ssl.create_default_context()
    with socket.create_connection((host, port), timeout=timeout) as sock:
        with ctx.wrap_socket(sock, server_hostname=host) as tls:
            cert = tls.getpeercert()
    expires = datetime.fromtimestamp(ssl.cert_time_to_seconds(cert["notAfter"]), tz=timezone.utc)
    return (expires - datetime.now(timezone.utc)).days


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("hosts", nargs="+", help="host or host:port")
    ap.add_argument("--warn-days", type=int, default=14)
    args = ap.parse_args()

    bad = 0
    for item in args.hosts:
        host, _, port = item.partition(":")
        try:
            days = days_left(host, int(port) if port else 443)
        except (OSError, ssl.SSLError, ValueError) as exc:
            print(f"ERROR {item}: {exc}", file=sys.stderr)
            bad += 1
            continue
        if days < args.warn_days:
            print(f"WARN  {item}: expires in {days} days", file=sys.stderr)
            bad += 1
        else:
            print(f"OK    {item}: {days} days left")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
