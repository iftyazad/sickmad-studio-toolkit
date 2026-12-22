"""Measure a local audio stream with FFmpeg without writing a new mix."""

import argparse
import json
import math
from pathlib import Path
import re
import subprocess
import sys


def finite(raw):
    value = float(raw)
    if not math.isfinite(value):
        raise argparse.ArgumentTypeError("expected a finite number")
    return value


def measure(path, track):
    if not path.is_file():
        raise ValueError("expected an existing local media file")
    result = subprocess.run(
        ["ffmpeg", "-nostdin", "-hide_banner", "-v", "info",
         "-protocol_whitelist", "file,pipe", "-i", str(path.resolve()),
         "-map", f"0:a:{track}", "-af", "loudnorm=I=-24:TP=-2:LRA=7:print_format=json",
         "-f", "null", "-"],
        capture_output=True, encoding="utf-8", errors="replace", check=False,
    )
    if result.returncode:
        raise ValueError("FFmpeg could not analyze the requested audio track")
    summary = re.findall(r'\{\s*"input_i"\s*:[^}]*\}', result.stderr)
    if not summary:
        raise ValueError("FFmpeg did not return loudness measurements")
    values = json.loads(summary[-1])
    observed = {}
    for name, source in (("integrated_lufs", "input_i"), ("true_peak_dbtp", "input_tp"),
                         ("loudness_range_lu", "input_lra")):
        raw = float(values[source])
        observed[name] = raw if math.isfinite(raw) else None
    return observed


def audit(observed, target, tolerance, ceiling):
    issues = []
    loudness = observed["integrated_lufs"]
    peak = observed["true_peak_dbtp"]
    if loudness is None or peak is None:
        issues.append("audio is silent or too short or quiet for a loudness reading")
    if target is not None and loudness is not None and abs(loudness - target) > tolerance + 1e-9:
        issues.append("integrated loudness is outside the requested tolerance")
    if ceiling is not None and peak is not None and peak > ceiling:
        issues.append("true peak exceeds the requested ceiling")
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("media", type=Path)
    parser.add_argument("--track", type=int, default=0, help="zero-based audio stream index")
    parser.add_argument("--target-lufs", type=finite)
    parser.add_argument("--tolerance-lu", type=finite)
    parser.add_argument("--max-dbtp", type=finite)
    args = parser.parse_args()
    if args.track < 0:
        parser.error("--track must be nonnegative")
    if (args.target_lufs is None) != (args.tolerance_lu is None):
        parser.error("provide both --target-lufs and --tolerance-lu")
    if args.tolerance_lu is not None and args.tolerance_lu < 0:
        parser.error("--tolerance-lu must be nonnegative")
    try:
        observed = measure(args.media, args.track)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"audio check: {error}", file=sys.stderr)
        return 2
    issues = audit(observed, args.target_lufs, args.tolerance_lu, args.max_dbtp)
    print(json.dumps({"track": args.track, "observed": observed, "issues": issues}, indent=2))
    return int(bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
