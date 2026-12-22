"""Check a documentary evidence register for missing or stale references."""

import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit


def timestamp(raw):
    if not isinstance(raw, str):
        raise ValueError("expected an ISO 8601 timestamp")
    value = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    if value.utcoffset() is None:
        raise ValueError("timestamps need an explicit time zone")
    return value.astimezone(timezone.utc)


def label(raw, name):
    if not isinstance(raw, str) or not raw.strip():
        raise ValueError(f"missing {name}")
    return raw.strip()


def rows(value, name):
    if not isinstance(value, list) or any(not isinstance(row, dict) for row in value):
        raise ValueError(f"{name} must be a list of objects")
    keys = [label(row.get("id"), f"{name} id") for row in value]
    if len(keys) != len(set(keys)):
        raise ValueError(f"duplicate id in {name}")
    return dict(zip(keys, value))


def positive_int(value, name):
    if type(value) is not int or value < 1:
        raise ValueError(f"{name} must be a positive whole number")
    return value


def unique_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError("duplicate field in register object")
        value[key] = item
    return value


def review(register, as_of):
    sources = {}
    for key, row in rows(register.get("sources"), "sources").items():
        url = urlsplit(label(row.get("url"), f"{key} URL"))
        if url.scheme != "https" or not url.hostname or url.username or url.password:
            raise ValueError(f"{key}: expected an HTTPS URL without credentials")
        checked = timestamp(row.get("checked_at"))
        if checked > as_of:
            raise ValueError(f"{key}: source check is after the audit time")
        origin = " ".join(label(row.get("origin"), f"{key} origin").casefold().split())
        sources[key] = origin, checked

    claims = rows(register.get("claims"), "claims")
    if not claims:
        raise ValueError("register has no claims")
    output = []
    for key, row in claims.items():
        label(row.get("line"), f"{key} line")
        kind = row.get("kind")
        if kind not in ("fact", "attributed", "inference", "illustration"):
            raise ValueError(f"{key}: unrecognized claim kind")
        ids = row.get("sources")
        if not isinstance(ids, list) or any(not isinstance(ref, str) for ref in ids):
            raise ValueError(f"{key}: expected a list of source IDs")
        issues = []
        note = row.get("on_screen_note")
        if kind != "fact" and (not isinstance(note, str) or not note.strip()):
            issues.append("missing on-screen attribution or illustration note")
        missing = sorted({ref for ref in ids if ref not in sources})
        if missing:
            issues.append("unknown source IDs: " + ", ".join(missing))
        applicable = [sources[ref] for ref in ids if ref in sources]
        if "recheck_hours" in row:
            hours = positive_int(row["recheck_hours"], f"{key} recheck_hours")
            applicable = [(origin, checked) for origin, checked in applicable
                          if as_of - checked <= timedelta(hours=hours)]
        origins = len({origin for origin, _ in applicable})
        if kind != "illustration" or "minimum_origins" in row:
            minimum = positive_int(row.get("minimum_origins", 1), f"{key} minimum_origins")
            if origins < minimum:
                issues.append(f"need {minimum} current source origin(s); found {origins}")
        output.append({"id": key, "current_origins": origins, "issues": issues})
    return {"as_of": as_of.isoformat(), "claims": output}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("register", type=Path)
    parser.add_argument("--as-of", required=True, help="ISO 8601 audit time with a time zone")
    args = parser.parse_args()
    try:
        data = json.loads(args.register.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
        if not isinstance(data, dict):
            raise ValueError("register must be an object")
        report = review(data, timestamp(args.as_of))
    except (OSError, ValueError, OverflowError) as error:
        print(f"evidence review: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return int(any(row["issues"] for row in report["claims"]))


if __name__ == "__main__":
    raise SystemExit(main())
