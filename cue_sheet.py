"""Convert a checked frame-based caption sheet to SubRip."""

import argparse
import csv
from fractions import Fraction
from pathlib import Path
import re
import sys


def frame_rate(raw):
    if not re.fullmatch(r"[0-9]{1,6}(?:/[0-9]{1,6})?", raw):
        raise argparse.ArgumentTypeError("use an integer or a fraction such as 24000/1001")
    try:
        rate = Fraction(raw)
    except ZeroDivisionError as exc:
        raise argparse.ArgumentTypeError("the rate denominator must be positive") from exc
    if not 1 <= rate <= 240:
        raise argparse.ArgumentTypeError("the rate must be between 1 and 240 fps")
    return rate


def timestamp(frame, rate):
    elapsed = frame * 1000 * rate.denominator // rate.numerator
    hours, elapsed = divmod(elapsed, 3_600_000)
    minutes, elapsed = divmod(elapsed, 60_000)
    seconds, milliseconds = divmod(elapsed, 1000)
    return f"{hours:02}:{minutes:02}:{seconds:02},{milliseconds:03}"


def read_cues(path, frame_count):
    previous_end = 0
    cues = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, []) != ["start_frame", "end_frame", "text"]:
            raise ValueError("expected columns start_frame,end_frame,text")
        for record, row in enumerate(reader, start=2):
            if not row:
                continue
            if len(row) != 3 or any(not re.fullmatch(r"[0-9]{1,10}", x) for x in row[:2]):
                raise ValueError(f"record {record}: expected two whole-number frames and text")
            start, end = map(int, row[:2])
            if start < previous_end or not start < end <= frame_count:
                raise ValueError(f"record {record}: cue overlaps, runs backwards, or exceeds the clip")
            lines = row[2].strip().splitlines()
            if not lines or not all(line.strip() for line in lines):
                raise ValueError(f"record {record}: caption needs text and cannot contain an empty line")
            cues.append((start, end, "\n".join(line.strip() for line in lines)))
            previous_end = end
    return cues


def main():
    cli = argparse.ArgumentParser(description="Check a frame cue sheet and write an SRT file to stdout.")
    cli.add_argument("sheet", type=Path)
    cli.add_argument("--fps", type=frame_rate, required=True)
    cli.add_argument("--frames", type=int, required=True)
    args = cli.parse_args()
    if not 0 < args.frames <= 9_999_999_999:
        cli.error("--frames must be a positive clip length of at most ten digits")
    try:
        cues = read_cues(args.sheet, args.frames)
    except (OSError, ValueError, csv.Error) as error:
        print(f"cue-sheet: {error}", file=sys.stderr)
        return 2

    sys.stdout.reconfigure(encoding="utf-8", newline="")
    for line, (start, end, caption) in enumerate(cues, start=1):
        print(f"{line}\n{timestamp(start, args.fps)} --> {timestamp(end, args.fps)}\n{caption}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
