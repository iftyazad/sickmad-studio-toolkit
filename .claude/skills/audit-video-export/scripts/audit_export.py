"""Compare a local video export with its delivery specification."""

import argparse
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys


def positive_integer(value):
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("expected a positive integer")
    return number


def frame_rate(value):
    try:
        rate = Fraction(value)
    except (ValueError, ZeroDivisionError) as error:
        raise argparse.ArgumentTypeError("expected a positive frame rate") from error
    if rate <= 0:
        raise argparse.ArgumentTypeError("expected a positive frame rate")
    return rate


def display_size(video):
    rotation = video.get("tags", {}).get("rotate", 0)
    for item in video.get("side_data_list", []):
        if "rotation" in item:
            rotation = item["rotation"]
            break
    angle = Fraction(str(rotation)) % 360
    if angle not in (0, 90, 180, 270):
        raise ValueError("video uses a non-right-angle rotation")
    width, height = video["width"], video["height"]
    return (height, width) if angle in (90, 270) else (width, height)


def inspect(path):
    if not path.is_file():
        raise ValueError("expected an existing local video file")
    run = subprocess.run(
        ["ffprobe", "-v", "error", "-count_frames", "-show_streams", "-show_format",
         "-of", "json", str(path.resolve())],
        capture_output=True, text=True, check=False,
    )
    if run.returncode or run.stderr.strip():
        raise ValueError(run.stderr.strip() or "FFprobe returned an error")
    return json.loads(run.stdout)


def audit(probe, specification):
    streams = probe.get("streams", [])
    video_streams = [
        stream for stream in streams
        if stream.get("codec_type") == "video" and not stream.get("disposition", {}).get("attached_pic")
    ]
    if len(video_streams) != 1:
        raise ValueError("expected exactly one picture stream")
    video = video_streams[0]
    width, height = display_size(video)
    rate = frame_rate(video.get("avg_frame_rate", "0"))
    frames = int(video["nb_read_frames"])
    audio_tracks = sum(stream.get("codec_type") == "audio" for stream in streams)
    aspect = video.get("sample_aspect_ratio")
    observed = {
        "display_size": f"{width}x{height}",
        "sample_aspect_ratio": aspect,
        "average_fps": str(rate),
        "decoded_frames": frames,
        "audio_tracks": audio_tracks,
        "container_duration_seconds": probe.get("format", {}).get("duration"),
    }
    expected = {
        "display_size": f"{specification.width}x{specification.height}",
        "average_fps": str(specification.fps),
        "decoded_frames": specification.frames,
    }
    issues = [
        f"{name}: expected {target}; observed {observed[name]}"
        for name, target in expected.items() if observed[name] != target
    ]
    if aspect not in (None, "N/A", "0:1", "1:1"):
        issues.append(f"pixel aspect ratio: expected square pixels; observed {aspect}")
    if specification.audio == "required" and not audio_tracks:
        issues.append("audio: expected an audio stream; none present")
    if specification.audio == "absent" and audio_tracks:
        issues.append(f"audio: expected no audio stream; observed {audio_tracks}")
    return {"observed": observed, "mismatches": issues}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--width", type=positive_integer, required=True)
    parser.add_argument("--height", type=positive_integer, required=True)
    parser.add_argument("--fps", type=frame_rate, required=True)
    parser.add_argument("--frames", type=positive_integer, required=True)
    parser.add_argument("--audio", choices=("required", "absent", "any"), required=True)
    args = parser.parse_args()
    try:
        report = audit(inspect(args.video), args)
    except (OSError, ValueError, KeyError, argparse.ArgumentTypeError, ZeroDivisionError) as error:
        print(f"export audit: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return int(bool(report["mismatches"]))


if __name__ == "__main__":
    raise SystemExit(main())
