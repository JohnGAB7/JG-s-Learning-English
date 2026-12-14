#!/usr/bin/env python3
"""Cut the character sheets JG sends into transparent sprites (idea from Actu-Basics lmec/manga/decoupe.py).

    python3 tools/videos/manga/decoupe.py          (needs numpy, pillow, scipy; offline tool)

Each pose is found automatically: every blob of drawing on the paper becomes one sprite, read left to right,
row by row, and named from NAMES. Only the paper background becomes transparent: the drawing is never
retouched or recoloured.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[3]
FOLDER = ROOT / "assets/personnages/manga"

# sheet -> sprite names, in reading order (rows top to bottom, then left to right)
SHEETS = {
    "planche-john-anglais": [
        "john-neutre", "john-surprise", "john-rire", "john-gene", "john-determine",
        "john-reflechi", "john-explique", "john-montre", "john-pouce", "john-ecoute",
        "john-salue", "john-presente",
    ],
}


def background(a: np.ndarray) -> np.ndarray:
    border = np.concatenate([a[:4].reshape(-1, 3), a[-4:].reshape(-1, 3), a[:, :4].reshape(-1, 3), a[:, -4:].reshape(-1, 3)])
    return np.median(border, axis=0)


def poses(a: np.ndarray, paper: np.ndarray, tol: int = 30, min_area: int = 20000) -> list[tuple[int, int, int, int]]:
    ink = np.abs(a - paper).sum(2) > tol
    grown = ndimage.binary_dilation(ink, iterations=3)        # glue a pose's parts (fingers, shoes) together
    lab, n = ndimage.label(grown)
    boxes = []
    for sl in ndimage.find_objects(lab):
        y0, y1, x0, x1 = sl[0].start, sl[0].stop, sl[1].start, sl[1].stop
        if (y1 - y0) * (x1 - x0) >= min_area:
            boxes.append((x0, y0, x1, y1))
    rows: list[list] = []
    for b in sorted(boxes, key=lambda b: (b[1] + b[3]) / 2):   # group into rows by vertical centre
        cy = (b[1] + b[3]) / 2
        if rows and abs(cy - rows[-1][0]) < 120:
            rows[-1][1].append(b)
        else:
            rows.append([cy, [b]])
    return [b for _, r in rows for b in sorted(r)]


def cut(src: Image.Image, box: tuple, paper: np.ndarray, tol: int = 30, hole_tol: int = 12, hole_min: int = 400, debris: int = 150) -> Image.Image:
    x0, y0, x1, y1 = box
    ink_rows = np.nonzero((np.abs(np.array(src.crop(box).convert("RGB")).astype(int) - paper).sum(2) > tol).any(1))[0]
    y1 = y0 + int(ink_rows.max()) + 1                                # cut exactly at the drawing's lowest line
    m = 6
    box = (max(x0 - m, 0), max(y0 - m, 0), min(x1 + m, src.width), y1)   # no margin below: busts are cut flat there
    a = np.array(src.crop(box).convert("RGB")).astype(int)
    near = np.abs(a - paper).sum(2)
    near[-4:] = 999                    # bottom barrier: the off-white T-shirt of a bust must not leak into the paper
    lab, _ = ndimage.label(near <= tol)
    edge = set(np.unique(np.concatenate([lab[0], lab[:, 0], lab[:, -1]]))) - {0}   # not the bottom row: the white T-shirt touches it
    clear = np.isin(lab, list(edge))
    lab_h, n = ndimage.label((near <= hole_tol) & ~clear)            # closed paper holes (between arm and body)
    if n:
        sizes = ndimage.sum(np.ones_like(lab_h), lab_h, range(1, n + 1))
        # The T-shirt is the same off-white as the paper: only clear holes low down (between the legs)
        # of a full-body pose, or near the sides (between arm and body), never the middle of the chest.
        keep = [i + 1 for i, s in enumerate(sizes) if s >= hole_min]
        if keep:
            h, w = lab_h.shape
            centres = ndimage.center_of_mass(np.ones_like(lab_h), lab_h, keep)
            keep = [k for k, (cy, cx) in zip(keep, centres) if (h > 1.4 * w and cy > 0.55 * h) or cx < 0.25 * w or cx > 0.75 * w]
        clear |= np.isin(lab_h, keep)
    solid = ~clear
    lab_o, n = ndimage.label(solid)
    if n > 1:
        sizes = ndimage.sum(np.ones_like(lab_o), lab_o, range(1, n + 1))
        solid = np.isin(lab_o, [i + 1 for i, s in enumerate(sizes) if s >= debris])
    solid[-4:] = solid[-5] & (np.abs(a[-4:] - paper).sum(2) > tol).any(0) | solid[-5]   # undo the barrier
    alpha = Image.fromarray((solid * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
    im = src.crop(box).convert("RGBA")
    im.putalpha(alpha)
    return im.crop(im.getbbox())


def main() -> None:
    for sheet, names in SHEETS.items():
        src = Image.open(FOLDER / "sources" / f"{sheet}.png").convert("RGB")
        a = np.array(src).astype(int)
        paper = background(a)
        boxes = poses(a, paper)
        if len(boxes) != len(names):
            raise SystemExit(f"{sheet}: {len(boxes)} poses found, {len(names)} names expected")
        for name, box in zip(names, boxes):
            cut(src, box, paper).save(FOLDER / f"{name}.png", optimize=True)
            print(f"{name}.png  {box}")


if __name__ == "__main__":
    main()
