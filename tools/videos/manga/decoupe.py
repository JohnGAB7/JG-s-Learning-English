#!/usr/bin/env python3
"""Cut the character sheets JG sends into transparent sprites (idea from Actu-Basics lmec/manga/decoupe.py).

    python3 tools/videos/manga/decoupe.py                 (needs numpy, pillow, scipy; offline tool)
    python3 tools/videos/manga/decoupe.py --expressions   (only the mouth and eye plates, sources/expressions-*.png)

Each pose is found automatically: every blob of drawing on the paper becomes one sprite, read left to right,
row by row, and named from NAMES. Only the paper background becomes transparent: the drawing is never
retouched or recoloured.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

# paper tolerance per sheet (flood tolerance, closed-hole tolerance): lower where white clothes are close to the paper
TOLERANCES = {"planche-scientifique": (12, 2), "planche-voisins": (22, 2), "planche-metiers": (12, 2), "planche-services": (12, 2), "planche-polyvalente": (30, 8)}

ROOT = Path(__file__).resolve().parents[3]
FOLDER = ROOT / "assets/personnages/manga"

# sheet -> sprite names in reading order (poses found automatically), or (name, box) pairs when poses touch
SHEETS = {
    "planche-john-anglais": [
        "john-neutre", "john-surprise", "john-rire", "john-gene", "john-determine",
        "john-reflechi", "john-explique", "john-montre", "john-pouce", "john-ecoute",
        "john-salue", "john-presente",
    ],
    # JG, 2026-12-14, 13:03: John's second outfit (blue hoodie, copper headphones), same 12 poses in the same order
    "planche-john-bleu": [
        "john-bleu-neutre", "john-bleu-surprise", "john-bleu-rire", "john-bleu-gene", "john-bleu-determine",
        "john-bleu-reflechi", "john-bleu-explique", "john-bleu-montre", "john-bleu-pouce", "john-bleu-ecoute",
        "john-bleu-salue", "john-bleu-presente",
    ],
    # JG, 2026-12-14: English presenter (teal shirt), same face as the scientist sheet
    "planche-presentatrice": [
        ("presentatrice-pied", (20, 5, 300, 1020)), ("presentatrice-neutre", (332, 10, 594, 337)),
        ("presentatrice-rire", (617, 20, 869, 337)), ("presentatrice-reflechie", (897, 20, 1146, 337)),
        ("presentatrice-surprise", (1146, 20, 1407, 337)), ("presentatrice-presente", (311, 342, 660, 676)),
        ("presentatrice-montre", (665, 345, 941, 676)), ("presentatrice-livre", (991, 341, 1281, 676)),
        ("presentatrice-ecoute", (316, 692, 600, 1022)), ("presentatrice-ecrit", (610, 679, 930, 1022)),
        ("presentatrice-pouce", (950, 684, 1270, 1022)),
        ("objet-livre-ouvert", (1298, 405, 1535, 566)), ("objet-fiches", (1321, 576, 1516, 738)),
        ("objet-carnet-bleu", (1305, 742, 1490, 932)),
    ],
    # JG, 2026-12-14: scientist in a lab coat (same face as the presenter)
    "planche-scientifique": [
        ("scientifique-pied", (16, 17, 295, 1004)), ("scientifique-neutre", (299, 47, 604, 450)),
        ("scientifique-rire", (604, 47, 900, 450)), ("scientifique-reflechie", (902, 60, 1214, 449)),
        ("scientifique-presente", (268, 478, 615, 957)), ("scientifique-carnet", (615, 478, 900, 957)),
        ("scientifique-fiole", (900, 488, 1250, 957)),
        ("objet-becher", (1214, 149, 1338, 306)), ("objet-tubes", (1351, 124, 1520, 309)),
        ("objet-ballon", (1302, 323, 1441, 524)), ("objet-molecule", (1258, 536, 1510, 706)),
        ("objet-chaine", (1252, 790, 1531, 888)),
    ],
    # JG, 2026-12-14: versatile woman in a yellow cardigan (student, shop, interview, microphone)
    "planche-polyvalente": [
        ("polyvalente-pied", (2, 15, 288, 1076)), ("polyvalente-etudiante", (288, 15, 530, 380)),
        ("polyvalente-commercante", (530, 18, 829, 377)), ("polyvalente-entretien", (828, 36, 1150, 377)),
        ("polyvalente-micro", (1172, 18, 1428, 380)), ("polyvalente-explique", (266, 387, 555, 693)),
        ("polyvalente-reflechie", (555, 390, 770, 693)), ("polyvalente-surprise", (770, 389, 996, 692)),
        ("polyvalente-rire", (996, 395, 1218, 692)), ("polyvalente-inquiete", (256, 712, 470, 1037)),
        ("polyvalente-pouce", (474, 719, 706, 1037)), ("polyvalente-montre", (706, 713, 960, 1037)),
        ("polyvalente-salue", (960, 710, 1229, 1037)),
        ("objet-carnet-stylo", (1232, 408, 1370, 555)), ("objet-stylo", (1368, 417, 1428, 555)),
        ("objet-telephone", (1235, 565, 1329, 692)), ("objet-sac-courses", (1311, 566, 1447, 750)),
        ("objet-dossier", (1241, 752, 1423, 881)), ("objet-micro", (1257, 882, 1389, 1064)),
    ],
    # JG, 2026-12-14: secondary cast (full-body poses; busts stay on the sheets and are cut when a video needs them).
    # Metiers and services boxes start at the top of the sheet: the hair reaches it and was cut flat before
    # (JG, 2026-12-14, 12:58: heads cut in the videos).
    "planche-voisins": [
        ("voisin-lunettes-pied", (5, 30, 252, 995)), ("voisine-tresses-pied", (338, 40, 560, 995)),
        ("voisine-ainee-pied", (676, 75, 908, 985)), ("voisin-chemise-jaune-pied", (1002, 40, 1240, 992)),
        ("objet-cles-maison", (1390, 70, 1482, 205)), ("objet-tasse", (1393, 205, 1517, 352)),
        ("objet-carnet-crayon", (1383, 372, 1532, 517)), ("objet-smartphone", (1398, 528, 1497, 652)),
        ("objet-panier-marche", (1366, 658, 1527, 817)), ("objet-ballon-foot", (1386, 832, 1507, 957)),
    ],
    "planche-metiers": [
        ("infirmiere-pied", (10, 2, 292, 712)), ("serveur-cafe-pied", (356, 2, 634, 712)),
        ("responsable-pied", (682, 2, 952, 712)), ("etudiant-pied", (1006, 2, 1268, 712)),
    ],
    "planche-services": [
        ("chauffeur-taxi-pied", (10, 2, 332, 672)), ("serveuse-pied", (392, 2, 688, 672)),
        ("voisin-cles-pied", (688, 2, 978, 672)), ("cliente-pied", (1006, 2, 1262, 672)),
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


def cut(src: Image.Image, box: tuple, paper: np.ndarray, largest_only: bool = False, tol: int = 30, hole_tol: int = 12, hole_min: int = 400, debris: int = 150) -> Image.Image:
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
        if largest_only:                # hand-drawn box: drop the edges of neighbouring poses
            solid = lab_o == int(np.argmax(sizes)) + 1
        else:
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
        if isinstance(names[0], tuple):
            items, manual = names, True
        else:
            boxes = poses(a, paper)
            if len(boxes) != len(names):
                raise SystemExit(f"{sheet}: {len(boxes)} poses found, {len(names)} names expected")
            items, manual = list(zip(names, boxes)), False
        for name, box in items:
            tol, hole_tol = TOLERANCES.get(sheet, (30, 12))
            cut(src, box, paper, largest_only=manual, tol=tol, hole_tol=hole_tol).save(FOLDER / f"{name}.png", optimize=True)
            print(f"{name}.png  {box}")


# ---------------------------------------------------------------- mouths and eyes (JG, 2026-12-14: "les bouches doivent bouger")
# As in Actu-Basics (lmec/manga/decoupe.py, expressions): a ChatGPT plate from JG, sources/expressions-<sprite>.png,
# shows the same drawing four times, left to right: mouth closed, mouth half open, mouth open on "a", eyes closed.
# The first becomes <sprite>.png, the others <sprite>--parle, --a and --cligne, all on the same canvas and aligned
# to the pixel on the first one (render_manga.py alive() then moves the mouth and blinks the eyes).
STATES = ["", "parle", "a", "cligne"]


def align(ref: np.ndarray, im: np.ndarray, radius: int = 12) -> tuple[int, int]:
    """Shift (dx, dy) that best lays the opacity of im on that of ref."""
    best, arg = None, (0, 0)
    h, w = ref.shape
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            a = ref[max(0, dy):h + min(0, dy), max(0, dx):w + min(0, dx)]
            b = im[max(0, -dy):h + min(0, -dy), max(0, -dx):w + min(0, -dx)]
            e = np.abs(a - b).mean()
            if best is None or e < best:
                best, arg = e, (dx, dy)
    return arg


def skin(a: np.ndarray) -> np.ndarray:
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    return (r > 150) & (g > 80) & (g < 185) & (b < 130) & (r - b > 70) & (a[..., 3] > 200)


def patch_box(base: np.ndarray, other: np.ndarray, margin: int, min_area: int = 300, eyes: bool = False):
    """Box around what really changed on the face (skin becoming mouth or eye, or the reverse), ignoring the
    thin differences of a redrawn outline. Union of the two largest changes (two eyes, or mouth and chin)."""
    d = np.abs(base[..., :3] - other[..., :3]).sum(2)
    m = (d > 140) & (skin(base) ^ skin(other))
    m = ndimage.binary_closing(ndimage.binary_opening(m, iterations=1), iterations=4)
    lab, _ = ndimage.label(m)
    found = []
    for i, sl in enumerate(ndimage.find_objects(lab)):
        area = int((lab[sl] == i + 1).sum())
        if area >= min_area:
            found.append((area, (sl[1].start, sl[0].start, sl[1].stop, sl[0].stop)))
    if eyes:
        # On a small (full-length) figure an eye can stay under min_area: keep every change of at least a quarter of
        # the largest one lying at the same height (the other eye), never an earring or the mouth below.
        for i, sl in enumerate(ndimage.find_objects(lab)):
            area = int((lab[sl] == i + 1).sum())
            if 40 <= area < min_area:
                found.append((area, (sl[1].start, sl[0].start, sl[1].stop, sl[0].stop)))
        found = sorted(found, reverse=True)
        if found:
            big = found[0]
            top, bottom = big[1][1], big[1][3]
            found = [f for f in found if f[0] >= big[0] / 4 and top - 10 <= (f[1][1] + f[1][3]) / 2 <= bottom + 10][:2]
    found = sorted(found, reverse=True)[:2]
    if not found:
        return None
    x0 = min(b[0] for _, b in found) - margin
    y0 = min(b[1] for _, b in found) - margin
    x1 = max(b[2] for _, b in found) + margin
    y1 = max(b[3] for _, b in found) + margin
    return (max(0, x0), max(0, y0), min(base.shape[1] - 1, x1), min(base.shape[0] - 1, y1))


def expressions() -> None:
    for plate in sorted((FOLDER / "sources").glob("expressions-*.png")):
        name = plate.stem[len("expressions-"):]
        src = Image.open(plate).convert("RGB")
        a = np.array(src).astype(int)
        paper = background(a)
        boxes = sorted(poses(a, paper), key=lambda b: b[0])
        if len(boxes) != 4:
            raise SystemExit(f"{plate.name}: {len(boxes)} drawings found, 4 expected (closed, half open, a, eyes closed)")
        ims = [cut(src, b, paper) for b in boxes]
        W, H = max(i.width for i in ims) + 40, max(i.height for i in ims) + 20
        canvases = []
        for im in ims:                                  # bottom and centre first
            c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            c.alpha_composite(im, ((W - im.width) // 2, H - im.height))
            canvases.append(c)
        ref = np.asarray(canvases[0])[..., 3].astype(np.float32) / 255
        aligned = [canvases[0]]
        for c in canvases[1:]:
            dx, dy = align(ref, np.asarray(c)[..., 3].astype(np.float32) / 255)
            c2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            c2.paste(c, (dx, dy), c)
            aligned.append(c2)
        # An AI redraw is never identical to the pixel: swapping the whole drawing would make hair and clothes
        # shimmer. Only the mouth (from the "a" state) and the eyes (from the closed-eyes state) are taken from
        # the variants and laid on the first drawing, with soft edges.
        base = np.asarray(aligned[0]).astype(int)
        mouth = patch_box(base, np.asarray(aligned[2]).astype(int), 10)
        eyes = patch_box(base, np.asarray(aligned[3]).astype(int), 8, eyes=True)
        aligned[0].save(FOLDER / f"{name}.png", optimize=True)
        for c, state, box in zip(aligned[1:], STATES[1:], (mouth, mouth, eyes)):
            if box is None:
                raise SystemExit(f"{plate.name}: no {state} change found on the face; check the plate")
            mask = Image.new("L", (W, H), 0)
            ImageDraw.Draw(mask).rectangle(box, fill=255)
            mask = mask.filter(ImageFilter.GaussianBlur(4))
            out = aligned[0].copy()
            out.paste(c, (0, 0), mask)
            out.save(FOLDER / f"{name}--{state}.png", optimize=True)
            print(name, state, box)


if __name__ == "__main__":
    import sys
    if "--expressions" in sys.argv:
        expressions()
    else:
        main()
        expressions()
