#!/usr/bin/env python3
"""Low-LOD impostor renders of the minis: an orthographic atlas per model, plus the maths to draw it.

    uv run tools/minis/impostors.py [names...] [--size 256]      (no names: every model in models/original)

For each model writes models/original/impostors/<name>.webp (RGBA atlas) and <name>.json (how to draw it).
With --scheme K (or --schemes: every one) it renders the model in its K-th named colour scheme instead (see
palette.py), as <name>@K.webp / <name>@K.json; the viewer's c key picks these in impostor mode.
The figure is rendered without its base, from
  row 0: 16 horizontal views (elevation 0, azimuth 0, 22.5 .. 337.5 degrees),
  row 1: 16 three-quarter views (elevation 45 degrees, same azimuths),
  row 2: straight down, then the base seen from above and from below (models with a base).
Every view is orthographic, centred on the same model-space point C with the same half-extent S, so a quad
of size 2S centred on C (in the model's own frame, i.e. rooted to its base) lines up with the real model:
  - side views: the quad stands upright (its up is world +Z) and turns about Z to face the camera;
  - 3/4 and top views: the quad faces the camera, rotated so the view's 'right' keeps its direction.
The base becomes two horizontal textured squares: its top (at the base's top surface) and its bottom.

Figure and base come from <name>_figure.ply / <name>_base.ply (build.py --parts split). Without them the
merged model is cut at the base top instead (grass tufts and rocks then stay in the figure views).
"""
import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))

ROOT = Path(__file__).resolve().parent.parent.parent / "models" / "original"
OUT = ROOT / "impostors"
COLS, ROWS = 16, 3
AZ = [i * 360.0 / COLS for i in range(COLS)]
ELEV_34 = 45.0
BASE_TOP = 3.0  # body.base: the base's top surface sits at z=3


def _unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def view_dir(az, el):
    """Unit vector from the model towards the camera. Azimuth 0 looks at the model's front (from -Y)."""
    a, e = np.radians(az), np.radians(el)
    return np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)])


def screen_axes(v, up):
    """VTK's screen right/up for a camera at +v looking back along -v."""
    right = _unit(np.cross(-v, up))
    return right, _unit(np.cross(v, right))


def views():
    """(row, col, kind, v, right, up) for every figure view in the atlas."""
    out = []
    for row, (kind, el) in enumerate((("side", 0.0), ("34", ELEV_34))):
        for col, az in enumerate(AZ):
            v = view_dir(az, el)
            r, u = screen_axes(v, (0, 0, 1))
            out.append((row, col, kind, v, r, u))
    v = np.array([0, 0, 1.0])
    r, u = screen_axes(v, (0, 1, 0))  # top view: model front (-Y) at the bottom of the picture
    out.append((2, 0, "top", v, r, u))
    return out


def cell_uv(row, col):
    """Texture rectangle (u0, v0, u1, v1) of a cell; v runs bottom-up as VTK/GL textures do."""
    return col / COLS, 1 - (row + 1) / ROWS, (col + 1) / COLS, 1 - row / ROWS


# ------------------------------------------------------------------ rendering
def stem(name, scheme=0):
    """File stem of a model's impostor: <name> for the original paint, <name>@K for its K-th colour scheme."""
    return name if not scheme else f"{name}@{scheme}"


def _read(path, scheme):
    """A PLY, recoloured to its scheme-th named colour scheme (0 = original paint)."""
    from materials import read_ply
    m = read_ply(str(path))
    if scheme:
        import palette
        v = palette.variants(m, str(path))
        if scheme <= len(v):
            m = v[scheme - 1][1]
    return m


def _split(name, scheme=0):
    fig, bas = ROOT / f"{name}_figure.ply", ROOT / f"{name}_base.ply"
    if fig.exists():
        return _read(fig, scheme), (_read(bas, scheme) if bas.exists() else None)
    m = _read(ROOT / f"{name}.ply", scheme)
    z0 = m.bounds[4]
    if not 1.0 < z0 < 2.0:  # no base (vehicles stand at z=0)
        return m, None
    print(f"  {name}: no _figure/_base split, cutting the merged model at z={BASE_TOP}")
    cut = lambda inv, z: m.clip("z", origin=(0, 0, z), invert=inv).extract_surface(algorithm="dataset_surface").triangulate()
    fig = cut(False, BASE_TOP + 0.45)  # above the ground's bumps
    # drop what's left of the base's rocks and grass: keep only connected pieces reaching well above the base
    parts = fig.connectivity("all")
    ids = np.asarray(parts.point_data["RegionId"])
    zs = np.asarray(parts.points)[:, 2]
    keep = [r for r in np.unique(ids) if zs[ids == r].max() > BASE_TOP + 3.0]
    fig = parts.extract_points(np.isin(ids, keep), adjacent_cells=False).extract_surface(algorithm="dataset_surface").triangulate()
    return fig, cut(True, BASE_TOP + 0.6)


def _shoot(pl, c, v, up, S, n):
    cam = pl.camera
    cam.parallel_projection = True
    cam.focal_point = tuple(c)
    cam.position = tuple(c + v * (S * 6 + 50))
    cam.up = tuple(up)
    cam.parallel_scale = S
    pl.camera_set = True  # stop pyvista resetting the camera on the first render
    pl.renderer.ResetCameraClippingRange()
    pl.render()
    img = pl.screenshot(transparent_background=True, return_img=True).astype(np.float32)
    # 2x supersampling: average 2x2 blocks with alpha weighting so edges don't pick up the background colour
    a = img[..., 3:4] / 255
    pm = img[..., :3] * a
    pm = pm.reshape(n, 2, n, 2, 3).mean((1, 3))
    a = a.reshape(n, 2, n, 2, 1).mean((1, 3))
    rgb = np.where(a > 1e-4, pm / np.maximum(a, 1e-4), 0)
    return np.concatenate([rgb, a * 255], -1).clip(0, 255).astype(np.uint8)


def make(name, size=256, scheme=0):
    import pyvista as pv
    from materials import add_painted
    pv.OFF_SCREEN = True
    fig, bas = _split(name, scheme)
    P = np.asarray(fig.points)
    lo, hi = P.min(0), P.max(0)
    C = (lo + hi) / 2
    S = float(np.linalg.norm(P - C, axis=1).max() * 1.03)
    A = np.array([0.0, 0.0, BASE_TOP if bas is not None else float(lo[2])])  # anchor: centre of the base top
    atlas = np.zeros((ROWS * size, COLS * size, 4), np.uint8)
    meta = {"name": name, "scheme": scheme, "center": C.tolist(), "anchor": A.tolist(), "half": S, "cols": COLS, "rows": ROWS, "cell": size,
            "views": [], "base": None}

    def put(row, col, img):
        atlas[row * size:(row + 1) * size, col * size:(col + 1) * size] = img

    pl = pv.Plotter(off_screen=True, window_size=(2 * size, 2 * size))
    pl.set_background("black")
    add_painted(pl, fig)
    for row, col, kind, v, r, u in views():
        put(row, col, _shoot(pl, C, v, u, S, size))
        meta["views"].append({"row": row, "col": col, "kind": kind, "dir": v.tolist(), "right": r.tolist(),
                              "up": u.tolist(),
                              # where the anchor sits in the picture, relative to its centre (model units)
                              "anchor_px": [float(np.dot(A - C, r)), float(np.dot(A - C, u))],
                              # how far the figure reaches below the anchor in the picture (feet stepping forward)
                              "below": float(max(0.0, -(P - A).dot(u).min()))})
    pl.close()
    if bas is not None:
        B = np.asarray(bas.points)
        Sb = float(np.hypot(B[:, 0], B[:, 1]).max() * 1.02)
        top_z, bot_z = BASE_TOP, float(B[:, 2].min())
        pl = pv.Plotter(off_screen=True, window_size=(2 * size, 2 * size))
        pl.set_background("black")
        add_painted(pl, bas)
        planes = []
        for col, v, z in ((1, np.array([0, 0, 1.0]), top_z), (2, np.array([0, 0, -1.0]), bot_z)):
            r, u = screen_axes(v, (0, 1, 0))
            c = np.array([0, 0, z])
            put(2, col, _shoot(pl, np.array([0, 0, (top_z + bot_z) / 2]), v, u, Sb, size))
            planes.append({"row": 2, "col": col, "center": c.tolist(), "right": r.tolist(), "up": u.tolist(),
                           "facing": v.tolist()})
        pl.close()
        meta["base"] = {"half": Sb, "top": planes[0], "bottom": planes[1]}
    OUT.mkdir(parents=True, exist_ok=True)
    from materials import save_image
    save_image(atlas, OUT / f"{stem(name, scheme)}.webp")
    old = OUT / f"{stem(name, scheme)}.png"
    if old.exists():
        old.unlink()  # the old PNG atlas
    (OUT / f"{stem(name, scheme)}.json").write_text(json.dumps(meta, indent=1) + "\n")
    return meta


# ------------------------------------------------------------------ drawing
def atlas_path(name, scheme=0):
    """The atlas image: .webp (current), else an older .png (that path, if neither exists)."""
    w = OUT / f"{stem(name, scheme)}.webp"
    p = OUT / f"{stem(name, scheme)}.png"
    return w if w.exists() or not p.exists() else p


def read_texture(path):
    """A pyvista texture from the atlas (VTK has no WebP reader: decoded with PIL)."""
    import pyvista as pv
    from PIL import Image
    im = np.asarray(Image.open(path).convert("RGBA"))
    return pv.Texture(np.ascontiguousarray(im))  # same orientation as pv.read_texture of the PNG


def load(name, scheme=0):
    p = OUT / f"{stem(name, scheme)}.json"
    return json.loads(p.read_text()) if p.exists() else None


def pick(meta, v):
    """The atlas view for a camera in direction v (unit, model -> camera): side views up to 22.5 degrees of
    elevation (and below the horizon), 3/4 views up to 67.5, the top view above that."""
    el = np.degrees(np.arcsin(np.clip(v[2], -1, 1)))
    kind = "side" if el < 22.5 else "34" if el < 67.5 else "top"
    cands = [w for w in meta["views"] if w["kind"] == kind]
    return max(cands, key=lambda w: np.dot(w["dir"], v))


def impostor_quad(meta, v, eye=None, w=None):
    """Corners (4x3, counter-clockwise from bottom-left) and texture coords (4x2) of the figure impostor for a
    camera looking from direction v (unit vector from the model towards the camera); eye = camera position for a
    perspective camera. The quad is pinned at the anchor (centre of the base top): the pixel where the anchor was
    rendered sits exactly on the anchor's line of sight. Camera-facing quads are slid towards the camera along that
    line just far enough that nothing drawn below the anchor (a forward foot) sinks under the base's top plane,
    and scaled to keep their apparent size."""
    v = _unit(v)
    w = w or pick(meta, v)  # w: force a particular atlas view (e.g. the one fading out)
    A, S = np.asarray(meta["anchor"]), meta["half"]
    if w["kind"] == "side":  # upright: up is the zenith, turned about Z to face the camera
        h = np.array([v[0], v[1], 0.0])
        h = _unit(h) if np.linalg.norm(h) > 1e-6 else np.asarray(w["dir"])
        right, up = _unit(np.cross(-h, (0, 0, 1))), np.array([0, 0, 1.0])
        lift = 0.0
    elif w["kind"] == "34":  # like the side views: turned about Z to face the camera (level, no roll), tilted
        # back by the elevation it was rendered from, so stepping between atlas columns swaps the picture but never
        # snaps the card's roll or tilt
        h = np.array([v[0], v[1], 0.0])
        h = _unit(h) if np.linalg.norm(h) > 1e-6 else _unit(np.array([w["dir"][0], w["dir"][1], 0.0]))
        el = np.arcsin(np.clip(w["dir"][2], -1, 1))
        right = _unit(np.cross(-h, (0, 0, 1)))
        up = _unit(np.array([0, 0, 1.0]) * np.cos(el) - h * np.sin(el))
        lift = w["below"] * up[2] / max(v[2], 0.2) + 0.3
    else:  # billboard facing the camera, keeping the rendered view's 'right' as close as possible
        r = np.asarray(w["right"])
        right = r - v * np.dot(r, v)
        right = _unit(right) if np.linalg.norm(right) > 1e-6 else _unit(np.cross(v, (0, 1, 0)))
        up = _unit(np.cross(v, right))
        lift = w["below"] * up[2] / max(v[2], 0.2) + 0.3
    k = 1.0
    if eye is None:
        P = A + v * lift
    else:
        eye = np.asarray(eye, float)
        dist = np.linalg.norm(eye - A)
        P = A + (eye - A) / dist * lift
        k = max(dist - lift, 1e-3) / dist  # nearer the camera: shrink to look the same size
    ar, au = w["anchor_px"]
    c = P - (right * ar + up * au) * k
    s = S * k
    corners = np.array([c - right * s - up * s, c + right * s - up * s, c + right * s + up * s, c - right * s + up * s])
    return corners, _tc(w), w


def base_quads(meta):
    """[(corners, tcoords)] for the base's top and bottom planes (empty for models without a base)."""
    b = meta.get("base")
    if not b:
        return []
    out = []
    for p in (b["top"], b["bottom"]):
        c, r, u, S = np.asarray(p["center"]), np.asarray(p["right"]), np.asarray(p["up"]), b["half"]
        out.append((np.array([c - r * S - u * S, c + r * S - u * S, c + r * S + u * S, c - r * S + u * S]), _tc(p)))
    return out


def _tc(cell):
    u0, v0, u1, v1 = cell_uv(cell["row"], cell["col"])
    return np.array([[u0, v0], [u1, v0], [u1, v1], [u0, v1]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*")
    ap.add_argument("--size", type=int, default=256, help="pixels per atlas cell")
    ap.add_argument("--scheme", type=int, default=0, help="render the K-th named colour scheme (0: original)")
    ap.add_argument("--schemes", action="store_true", help="the original and every named colour scheme")
    a = ap.parse_args()
    names = a.names or sorted(p.stem for p in ROOT.glob("*.ply") if not p.stem.endswith(("_base", "_figure")))
    for n in names:
        ks = [a.scheme]
        if a.schemes:
            import palette
            ks = range(len(palette.scheme_names(str(ROOT / f"{n}.ply"))) + 1)
        for k in ks:
            make(n, a.size, k)
            print("impostor", stem(n, k))


if __name__ == "__main__":
    main()
