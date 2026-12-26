"""Validate an EP01 edit before Blender rendering. No third-party dependencies."""
import argparse
import json
from pathlib import Path

FPS, LAST = 20, 740
FIRST_INSERT, LAST_INSERT = 361, 500


def records(data, key):
    """Adapt a bare list or a named list. Extend here when agent schemas land."""
    rows = data.get(key) if isinstance(data, dict) else data
    if not isinstance(rows, list):
        raise ValueError(f"{key}: expected an array")
    if isinstance(data, dict):
        for name, expected in (("fps", FPS), ("frame_end", LAST)):
            if name in data and (type(data[name]) is not int or data[name] != expected):
                raise ValueError(f"{key}.{name}: expected {expected}")
    for index, row in enumerate(rows):
        label = f"{key}[{index}]"
        if not isinstance(row, dict):
            raise ValueError(f"{label}: expected an object")
        spans = []
        for a, b in (("start", "end"), ("start_frame", "end_frame")):
            if a in row or b in row:
                spans.append((row.get(a), row.get(b)))
        if len(spans) != 1 or not all(type(v) is int for v in spans[0]):
            raise ValueError(f"{label}: supply one pair of integer frame bounds")
        start, end = spans[0]
        if not 1 <= start <= end <= LAST:
            raise ValueError(f"{label}: invalid inclusive range {start}..{end}")
        yield label, start, end, row


def validate(shots, cues, cameras=None):
    timeline = [None] * (LAST + 1)
    count = 0
    for label, start, end, row in records(shots, "shots"):
        insert = row.get("kind") == "insert"
        if insert:
            if (start, end) != (FIRST_INSERT, LAST_INSERT):
                raise ValueError(f"{label}: insert must cover 361..500 exactly")
            if row.get("camera") is not None:
                raise ValueError(f"{label}: insert must not use a stage camera")
        elif start <= LAST_INSERT and end >= FIRST_INSERT:
            raise ValueError(f"{label}: stage camera overlaps insert")
        else:
            name = row.get("camera")
            if not isinstance(name, str) or not name.strip():
                raise ValueError(f"{label}: missing camera")
            if cameras is not None and name not in cameras:
                raise ValueError(f"{label}: unknown camera {name}")
        for f in range(start, end + 1):
            if timeline[f] is not None:
                raise ValueError(f"{label}: overlap with {timeline[f]} at frame {f}")
            timeline[f] = label
        count += 1
    for f in range(1, LAST + 1):
        if timeline[f] is None:
            raise ValueError(f"missing coverage at frame {f}")
    lines = 0
    for label, start, end, row in records(cues, "cues"):
        kind = row.get("kind", "dialogue")
        if kind not in ("dialogue", "action", "sfx"):
            raise ValueError(f"{label}: unknown cue type {kind}")
        if kind != "dialogue":
            if any(row.get(k) for k in ("text", "dialogue", "speaker")):
                raise ValueError(f"{label}: speech fields on non-dialogue cue")
            continue
        if start <= LAST_INSERT and end >= FIRST_INSERT:
            raise ValueError(f"{label}: speech overlaps silent insert 361..500")
        lines += 1
    return {"fps": FPS, "frames": LAST, "insert_frames": LAST_INSERT-FIRST_INSERT+1,
            "shots_including_insert": count, "dialogue_cues": lines}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shots", type=Path)
    parser.add_argument("cues", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(validate(*(json.loads(p.read_text(encoding="utf8"))
                                    for p in (args.shots, args.cues)))))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
