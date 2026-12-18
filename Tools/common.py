"""Shared helpers for the ops tools."""
import subprocess


def run(cmd, timeout=30):
    """Run a command given as a list. Returns (returncode, stdout, stderr).

    Never raises for a missing binary or a timeout, so callers can handle
    failures with plain exit codes (127 = not found, 124 = timeout).
    """
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, p.stdout.strip(), p.stderr.strip()
    except FileNotFoundError:
        return 127, "", f"command not found: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return 124, "", f"timeout after {timeout}s: {' '.join(cmd)}"
