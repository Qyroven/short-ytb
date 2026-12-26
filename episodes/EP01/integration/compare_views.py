"""Compare preview filters against independent 64-sample stills from sample_views.py."""
import argparse
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image
from preview_filter import FILTERS, graph


def metrics(images, reference):
    # Edge pixels include both sides of a strong RGB transition.
    ref = reference.astype(np.float32)
    edges = np.zeros(ref.shape[:2], dtype=bool)
    for axis in (0, 1):
        changes = np.max(np.abs(np.diff(ref, axis=axis)), axis=2) >= 48
        for side in (0, 1):
            pad = [(0, 0), (0, 0)]
            pad[axis] = (side, 1 - side)
            edges |= np.pad(changes, pad)
    if not edges.any():
        raise ValueError("No strong edges in reference")
    delta = np.abs(images - ref)
    return delta.mean(axis=(1, 2, 3)), delta[:, edges].mean(axis=(1, 2))


def filtered(stack, mode):
    height, width = stack.shape[1:3]
    result = subprocess.run([
        "ffmpeg", "-v", "error", "-xerror", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", f"{width}x{height}", "-i", "pipe:0", "-vf", graph(mode),
        "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"
    ], input=stack.tobytes(), stdout=subprocess.PIPE, check=True)
    return np.frombuffer(result.stdout, dtype=np.uint8).reshape(stack.shape)


def measure(folder):
    views = ("01_Hero", "08_Crayon", "09_Mia", "10_Leo")
    cases = ((1, 7), (4, 7), (8, 7), (4, 19))

    def read(view, n, seed):
        with Image.open(folder / f"{view}-{n}-{seed}.png") as im:
            return np.asarray(im.convert("RGB"))

    references = [read(view, 64, 101) for view in views]
    stack = np.stack([read(view, *case) for view in views for case in cases])
    print("camera,filter,samples,seed,mae,edge_mae,seed_mae")
    for mode in ("raw", *FILTERS):
        images = stack if mode == "raw" else filtered(stack, mode)
        for view, ref, group in zip(views, references, np.split(images, len(views))):
            mae, edge = metrics(group, ref)
            jitter = np.abs(group[1].astype(float) - group[3]).mean()
            for (n, seed), m, e in zip(cases, mae, edge):
                j = f"{jitter:.3f}" if (n, seed) == (4, 7) else ""
                print(f"{view},{mode},{n},{seed},{m:.3f},{e:.3f},{j}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    measure(parser.parse_args().folder)
