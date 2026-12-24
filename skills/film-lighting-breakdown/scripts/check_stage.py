"""Audit per-frame stage data exported by a renderer. Uses only the standard library."""
import argparse
import json
import math
import sys
from collections import Counter


def number(value):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError("expected a finite number")
    return value


def level(value):
    if not 0 <= number(value) <= 1:
        raise ValueError("expected levels in [0, 1]")
    return value


def audit(stream, expected, limit):
    errors = Counter()
    first = {}
    previous = None
    last = {}
    count = 0

    def flag(kind):
        errors[kind] += 1
        first.setdefault(kind, count)

    for line in stream:
        row = json.loads(line)
        if type(row["frame"]) is not int or row["frame"] != count:
            flag("nonconsecutive_frame")
        t = number(row["source_s"])
        if previous is not None and t < previous:
            flag("source_time_reversed")
        previous = t
        parts = row["gobo_layers"]
        if not isinstance(parts, list):
            raise ValueError("gobo_layers must be a list of weighted contributions")
        if abs(level(row["gobo"]) - sum(map(level, parts))) > .01 + 1e-9:
            flag("gobo_mismatch")
        if "practical" in row:
            if type(row["emitter_visible"]) is not bool:
                raise ValueError("emitter_visible must be true or false")
            if level(row["practical"]) > .005 and not row["emitter_visible"]:
                flag("practical_without_emitter")
        if "props" in row:
            keys = row["props"]
            if not isinstance(keys, list):
                raise ValueError("props must be a list of displayed IDs")
            if len(keys) != len(set(keys)) or (limit and len(keys) > limit):
                flag("prop_display")
        entries = row.get("entries", {})
        if not isinstance(entries, dict):
            raise ValueError("entries must map onstage roles to entry frames")
        if any(type(start) is not int or start != last.get(role, count)
               for role, start in entries.items()):
            flag("entry_history")
        last = entries
        count += 1
    if not count or (expected is not None and count != expected):
        flag("frame_count")
    return {"frames": count, "errors": dict(errors), "first_frame": first}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=argparse.FileType("r", encoding="utf-8"))
    parser.add_argument("--frames", type=int, help="expected output frame count")
    parser.add_argument("--max-props", type=int, default=0, help="panel capacity, 0 for unlimited")
    args = parser.parse_args()
    try:
        with args.input:
            result = audit(args.input, args.frames, args.max_props)
    except (KeyError, TypeError, ValueError, OverflowError) as ex:
        parser.error(str(ex))
    print(json.dumps(result, ensure_ascii=False))
    return int(bool(result["errors"]))


if __name__ == "__main__":
    sys.exit(main())
