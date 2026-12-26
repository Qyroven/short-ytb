"""Convert camera shot metadata to timeline.py input without importing Blender."""
import argparse
import json
from pathlib import Path


def adapt(spec):
    if not isinstance(spec, dict) or not isinstance(spec.get("shots"), list):
        raise ValueError("expected a camera spec with a shots list")
    for key, value in (("fps", 20), ("frame_start", 1), ("frame_end", 740)):
        if type(spec.get(key)) is not int or spec[key] != value:
            raise ValueError(f"unexpected {key}")
    if spec.get("insert_range") != [361, 500]:
        raise ValueError("unexpected insert_range")
    shots = []
    for i, row in enumerate(spec["shots"]):
        if not isinstance(row, dict) or type(row.get("is_insert", False)) is not bool:
            raise ValueError(f"bad shot or is_insert flag at index {i}")
        camera = row.get("camera_name")
        if not isinstance(camera, str) or not camera.strip():
            raise ValueError(f"missing camera_name at index {i}")
        span = {"start": row.get("start_frame"), "end": row.get("end_frame")}
        if row.get("is_insert"):
            # The marker points to a reference camera. Never render it into the cut.
            shots.append({**span, "kind": "insert"})
        else:
            shots.append({**span, "camera": camera})
    # timeline.validate owns coverage, overlap and cue checks on this representation.
    return {"fps": spec["fps"], "frame_end": spec["frame_end"], "shots": shots}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("spec", type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(adapt(json.loads(args.spec.read_text(encoding="utf8"))), indent=2))
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
