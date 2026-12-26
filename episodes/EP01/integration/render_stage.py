"""Render only EP01 studio frames from one saved self-contained Cycles scene."""
import argparse
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
from tempfile import TemporaryDirectory
from time import monotonic

STAGE = (*range(1, 361), *range(501, 741))


def frames(start, end):
    if not 1 <= start <= end <= 740:
        raise ValueError("Expected 1 <= start <= end <= 740")
    result = [f for f in STAGE if start <= f <= end]
    if not result:
        raise ValueError("361..500 belongs to the insert")
    return result


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def validate_png(path, width, height):
    with path.open("rb") as stream:
        header = stream.read(24)
        if header != b"\x89PNG\r\n\x1a\n\0\0\0\rIHDR" + struct.pack(">II", width, height):
            raise ValueError(f"Wrong PNG header or resolution: {path}")
        stream.seek(-12, os.SEEK_END)
        if stream.read() != b"\0\0\0\0IEND\xaeB\x60\x82":
            raise ValueError(f"Incomplete PNG: {path}")


@contextmanager
def exclusive(folder):
    folder.mkdir(parents=True, exist_ok=True)
    with (folder / ".ep01.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def render_batch(folder, signature, selected, render, *, repair=False, verify=False):
    """One owner per directory. Publish the hash before each atomic image rename."""
    if verify and repair:
        raise ValueError("Verification cannot repair")
    started = monotonic()
    with exclusive(folder), TemporaryDirectory(dir=folder) as tmp:
        index = folder / ".ep01.json"
        pending = Path(tmp) / "index.json"

        def checkpoint():
            pending.write_text(json.dumps(state, sort_keys=True), encoding="utf8")
            os.replace(pending, index)

        if index.exists():
            state = json.loads(index.read_text(encoding="utf8"))
            if state["signature"] != signature:
                raise ValueError("Different scene, Blender build or settings: use a new directory")
        else:
            if verify or any(folder.glob("*.png")):
                raise ValueError("Missing render manifest: use a new empty directory")
            state = {"signature": signature, "frames": {}}
            checkpoint()

        hashes = state["frames"]
        allowed = {f"{f:04d}.png" for f in STAGE}
        for path in folder.glob("*.png"):
            if path.is_symlink() or path.name not in allowed or path.name not in hashes:
                raise ValueError(f"Untracked image: {path}")
        done = 0
        for f in selected:
            path = folder / f"{f:04d}.png"
            if path.exists():
                if digest(path) == hashes[path.name]:
                    continue
                if not repair:
                    raise ValueError(f"Changed or corrupt: {path}. Check before using --repair")
            if verify:
                raise ValueError(f"Missing: {path}")
            draft = Path(tmp) / path.name
            render(f, draft)
            validate_png(draft, signature["width"], signature["height"])
            hashes[path.name] = digest(draft)
            checkpoint()
            os.replace(draft, path)
            done += 1
        return {"selected": len(selected), "rendered": done, "reused": len(selected) - done,
                "seconds": round(monotonic() - started, 3)}


def main(argv):
    import bpy

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--end", type=int, default=740)
    parser.add_argument("--width", type=int, default=960)
    parser.add_argument("--samples", type=int, default=8)
    parser.add_argument("--repair", action="store_true")
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args(argv)
    selected = frames(args.start, args.end)
    if args.width < 32 or args.width % 32 or args.samples < 1:
        parser.error("Positive samples and width divisible by 32 required")
    if not bpy.app.background or not bpy.data.filepath:
        parser.error("Run Blender in background mode with a saved file")
    # Background loads can start dirty. Reload the saved scene so the file
    # fingerprint describes exactly the source used for this batch.
    if bpy.data.is_dirty:
        bpy.ops.wm.open_mainfile(filepath=bpy.data.filepath, load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    r = scene.render
    if (scene.frame_start, scene.frame_end, scene.frame_step, r.fps, r.fps_base) != (1, 740, 1, 20, 1):
        parser.error("Expected EP01 frames 1..740 at 20 fps")
    if (bpy.data.libraries
            or any(i.source in {'FILE', 'SEQUENCE', 'MOVIE'} and not i.packed_file
                   for i in bpy.data.images)):
        parser.error("Load an unmodified, self-contained .blend directly")
    if (r.engine != "CYCLES" or not scene.camera or r.use_border or r.use_multiview
            or r.pixel_aspect_x != r.pixel_aspect_y or (scene.sequence_editor and scene.sequence_editor.sequences_all)):
        parser.error("Expected a full, square-pixel Cycles frame and no sequencer")
    source = Path(bpy.data.filepath)
    signature = {"blend": digest(source), "renderer": digest(Path(__file__)),
                 "build": bpy.app.build_hash.decode(), "version": bpy.app.version_string,
                 "scene": scene.name, "width": args.width, "height": args.width * 9 // 16,
                 "samples": args.samples}
    r.resolution_x, r.resolution_y, r.resolution_percentage = args.width, signature["height"], 100
    r.use_persistent_data = True
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "8"
    r.use_overwrite = True
    r.use_placeholder = False
    scene.cycles.samples = args.samples
    scene.cycles.device = "CPU"

    def draw(f, path):
        scene.frame_set(f)
        r.filepath = str(path)
        if bpy.ops.render.render(write_still=True) != {'FINISHED'}:
            raise RuntimeError(f"Cancelled at frame {f}")

    result = render_batch(args.output.resolve(), signature, selected, draw,
                          repair=args.repair, verify=args.verify)
    print("EP01", json.dumps(result), flush=True)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:])
