#!/usr/bin/env python3
"""Static HTML5 viewer for the minis: exports every whole model in models/original to a static web site.

    uv run tools/minis/web.py [--out site] [names...] [--no-thumbs] [--no-meshes] [--jobs 3]
                              [--part K/N] [--stats FILE] [--vendor] [--js-dir DIR]

With names, only those models' meshes and thumbnails are (re)made; the index and app files are always
rewritten. --part K/N takes every N-th model from the K-th (to split the work across hosts). Output (default site/
at the repo root, generated and untracked; every path relative, so it works from any subpath):

    index.html app.js worker.js style.css   the app (copied from tools/minis/web/)
    lib/three.min.js                         three.js classes the app uses + OrbitControls, bundled (vendor())
    lib/meshopt_decoder.mjs                  meshoptimizer's decoder (wasm inside), used by the worker
    lib/inflate.mjs                          fflate's inflate, for browsers without DecompressionStream
    index.json                               categories in the Python viewer's order, names, mesh sizes + hashes, impostor layout
    m/<name>.bin                             the mesh (format below)
    t/<name>.webp                            200 px 3/4 front thumbnail, rendered and lit like the previews
    .nojekyll                                (GitHub Pages: serve files as they are)

Categories follow viewer.py exactly (registry(), load_categories(), category(), the army-first rank), minus the
halo models and category. The top level is split into "Armies" and the themed categories.

Mesh: the whole slim display .ply (export_mesh(): slim.py keeps triangles wherever shape or paint changes faster than
its 0.01 mm TAU, so it is the visually lossless mesh), positions quantised to <= STEP_MM, reduced only if over its
ceiling (CAP, or CAP_BIG for is_big() models). Each vertex carries one palette index into a joint palette: an entry
holds a colour + material for the original paint and for each scheme. Plain per-paint palettes (.pal.npz) would lose
the soft blends between paints (5-14 % of vertices off by more than 24/255), so the entries are k-means clusters of
the vertices' (original, scheme 1..3) colour tuples, kept apart by material tuple.

File m/<name>.bin, all little endian, the whole of it deflate-raw compressed (the browser inflates it in a worker):
    "MW1\n", u32 header length, header JSON:
        nv, nt, lo[3], hi[3], step (position = lo + q * step), S (schemes incl. the original), K (palette entries),
        mats (material names), vb / ib (encoded byte lengths)
    palette: K * S * 4 bytes (r, g, b, material id), entry-major
    meshopt vertex buffer (stride 8: u16 x, y, z, palette index; first-use order), then the meshopt index buffer.
    Triangles run in BANDS height bands, bottom to top, so the app's growing draw range builds the model up.
"""
import argparse
import json
import os
import shutil
import struct
import sys
import time
import zlib
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(REPO))

ROOT = REPO / "models" / "original"
APP = HERE / "web"
SKIP = {"spartan", "cortana"}  # halo models: not shown
SKIP_CATS = {"halo"}
BANDS = 4  # see encode(): 4 bands cost +0.8 % bytes over the optimiser's own order (8: +2.7 %, 16: +5.2 %)
K_MAX = 512  # joint palette entries: on the full slim meshes 128 / 256 / 512 leave 2-6 / 0.3-2.2 / 0.1-0.8 % of vertices off by >12/255
STEP_MM = 0.004  # position quantisation step at most (mm): well under slim.py's TAU of 0.01 mm
CAP = 400_000  # mesh file ceiling (bytes) for a normal model ...
CAP_BIG = 900_000  # ... and for vehicles and big / special models (is_big)
VEHICLE = ("tank", "jeep", "apc", "car", "tanker", "bus", "catapult", "bike", "cavalry", "rider", "crewed", "chariot",
           "skater", "emplacement", "turret")
BIG_TRIS = 120_000  # slim triangles above which a model counts as big (decal-heavy centrepieces)
BIG_DIAG = 70.0  # mm: bounding-box diagonal above which a model counts as big (a 25 mm-base figure is ~35-50)
NAMES_PRE = {"lg": "Legion", "sq": "Squad", "rd": "Raider", "ma": "Marine", "pa": "Power armour", "ct": "Cultist",
             "fmr": "Misremembered", "skel": "Skeleton", "orc": "Orc", "elf": "Elf", "kobold": "Kobold",
             "goblin": "Goblin", "fae": "Fae", "rb": "Rust bot", "fl": "Flower"}


# ---------------------------------------------------------------- catalogue
def catalogue():
    """[(category, [model names])] in the Python viewer's order (whole models only, no halo)."""
    import viewer
    reg = viewer.registry()
    chosen, order = viewer.load_categories(ROOT)
    names = sorted(p.stem for p in ROOT.glob("*.ply") if not p.stem.endswith(viewer.PARTS))
    cats = {}
    for n in names:
        c = viewer.category(n, chosen, reg)
        if n in SKIP or c in SKIP_CATS:
            continue
        cats.setdefault(c, []).append(n)
    rank = {}
    for c in sorted(set(viewer.ARMY.values()) | {c for c in order if c.endswith("(army)")}) + order:
        rank.setdefault(c, len(rank))
    return sorted(cats.items(), key=lambda kv: (rank.get(kv[0], len(rank)), kv[0]))


def label(name):
    pre, _, rest = name.partition("_")
    if rest and pre in NAMES_PRE:
        words = rest.replace("_", " ")
        return f"{NAMES_PRE[pre]} {words}"
    s = name.replace("_", " ")
    return s[:1].upper() + s[1:]


# ---------------------------------------------------------------- mesh
def load(name):
    """Slim mesh arrays: V (n,3), F (m,3), colour tuples (S, n, 3) uint8, materials (S, n) uint8."""
    from materials import read_ply
    import palette
    ply = str(ROOT / f"{name}.ply")
    m = read_ply(ply)
    V = np.asarray(m.points, np.float32)
    F = np.asarray(m.faces).reshape(-1, 4)[:, 1:].astype(np.int64)
    rgb = [np.asarray(m.point_data["RGB"], np.uint8)]
    mat = [np.asarray(m.point_data["material"], np.uint8)]
    z = palette.read_schemes(ply, m)
    if z is not None:
        rgb += [np.asarray(r, np.uint8) for r in z["rgb"]]
        mat += [np.asarray(x, np.uint8) for x in z["mat"]]
    return V, F, np.stack(rgb), np.stack(mat)


def joint_palette(rgb, mat, kmax=K_MAX):
    """(index per vertex, palette (K, S, 4) uint8): k-means over the vertices' joint colour tuples (all schemes),
    within each joint material tuple, so materials stay exact."""
    from scipy.cluster.vq import kmeans2
    S, n = mat.shape
    col = rgb.transpose(1, 0, 2).reshape(n, S * 3).astype(np.float32)
    mt = mat.T
    keys, mk = np.unique(mt, axis=0, return_inverse=True)
    mk = mk.ravel()
    idx = np.zeros(n, np.int64)
    entries = []
    counts = np.bincount(mk, minlength=len(keys))
    # centres per material group: at least 1, the rest by the group's colour variety (unique tuples)
    uniq = [np.unique(col[mk == g] // 4, axis=0) for g in range(len(keys))]
    var = np.array([len(u) for u in uniq], float)
    share = np.maximum(1, np.floor((kmax - len(keys)) * var / var.sum()).astype(int) + 1)
    while share.sum() > kmax:
        share[np.argmax(share)] -= 1
    rng = np.random.default_rng(1)
    for g in range(len(keys)):
        sel = np.nonzero(mk == g)[0]
        X = col[sel]
        u, inv = np.unique(X, axis=0, return_inverse=True)
        inv = inv.ravel()
        k = min(share[g], len(u))
        if k >= len(u):
            cent, lab = u, np.arange(len(u))
        else:
            w = np.bincount(inv, minlength=len(u)).astype(np.float32)
            # init from frequent tuples + spread; kmeans2 on the unique tuples (unweighted, but seeded by weight)
            init = u[rng.choice(len(u), k, replace=False, p=w / w.sum())]
            cent, lab = kmeans2(u, init, iter=12, minit="matrix")
            # weighted re-centre
            for j in range(k):
                s = lab == j
                if s.any():
                    cent[j] = (u[s] * w[s, None]).sum(0) / w[s].sum()
        base = len(entries)
        for c in cent:
            e = np.zeros((S, 4), np.uint8)
            e[:, :3] = np.clip(np.round(c.reshape(S, 3)), 0, 255)
            e[:, 3] = keys[g]
            entries.append(e)
        idx[sel] = base + lab[inv]
    pal = np.stack(entries)
    used, idx = np.unique(idx, return_inverse=True)
    return idx.ravel(), pal[used]


def simplify(V, F, rgb, mat, tris):
    """slim.simplify to a triangle count, also returning meshoptimizer's result error (shape + weighted paint,
    material and normal error, mm): (kept vertex indices, faces into them, error)."""
    import slim
    if len(F) <= tris:
        return np.arange(len(V)), F, 0.0
    V = np.ascontiguousarray(V, np.float32)
    cols, w = [rgb[0].astype(np.float32) / 255], [slim.W_COLOUR] * 3
    cols.append(slim.vertex_normals(V, F)); w += [slim.W_NORMAL] * 3
    present = np.unique(mat[0])
    if len(present) > 1:
        cols.append((mat[0][:, None] == present[None]).astype(np.float32)); w += [slim.W_MAT] * len(present)
    for e in rgb[1:]:
        if len(w) + 3 <= slim.MAX_ATTR:
            cols.append(e.astype(np.float32) / 255); w += [slim.W_COLOUR] * 3
    A = np.ascontiguousarray(np.hstack(cols), np.float32)
    idx = np.ascontiguousarray(F.ravel(), np.uint32)
    dest = np.zeros_like(idx)
    err = np.zeros(1, np.float32)
    n = slim._mo.simplify_with_attributes(dest, idx, V, A, np.array(w, np.float32), target_index_count=3 * tris,
                                          target_error=1e9, options=slim._mo.SIMPLIFY_ERROR_ABSOLUTE,
                                          result_error=err)
    Fi = dest[:n].reshape(-1, 3).astype(np.int64)
    used = np.unique(Fi)
    remap = np.full(len(V), -1, np.int64)
    remap[used] = np.arange(len(used))
    return used, remap[Fi], float(err[0])


def encode(V, F, pidx, pal, bands=BANDS, bits=12):
    """The .bin body (before deflate) for a reduced mesh: one vertex buffer and one index buffer, meshopt-encoded.
    Triangles run in the vertex cache optimiser's order within `bands` horizontal bands, bottom to top, so the app's
    growing draw range builds the model up from its base (bands=1: the optimiser's own order); vertices in
    first-use order."""
    import meshoptimizer as mo
    mo.encode_vertex_version(1)
    lo, hi = V.min(0), V.max(0)
    step = float(max((hi - lo).max(), 1e-6) / (2 ** bits - 1))
    q = np.clip(np.round((V - lo) / step), 0, 2 ** bits - 1).astype(np.uint16)
    nb = max(1, min(bands, len(F) // 400))
    cz = V[F].mean(1)[:, 2]
    runs = []
    for p in np.array_split(np.argsort(cz, kind="stable"), nb):
        idx = np.ascontiguousarray(F[p].ravel(), np.uint32)
        dst = np.zeros_like(idx)
        mo.optimize_vertex_cache(dst, idx, len(idx), len(V))
        runs.append(dst)
    order = np.concatenate(runs).astype(np.int64)
    u, first, inv = np.unique(order, return_index=True, return_inverse=True)
    rank = np.empty(len(u), np.int64)
    rank[np.argsort(first)] = np.arange(len(u))  # first-use order
    local = rank[inv.ravel()]
    verts = u[np.argsort(first)]
    vb = np.zeros((len(verts), 4), np.uint16)
    vb[:, :3] = q[verts]
    vb[:, 3] = pidx[verts]
    vbe = mo.encode_vertex_buffer(vb.view(np.uint8).reshape(len(verts), 8), len(verts), 8)
    ibe = mo.encode_index_buffer(np.ascontiguousarray(local, np.uint32), len(local), len(verts))
    from materials import NAMES
    head = dict(nv=int(len(verts)), nt=int(len(F)), lo=[round(float(x), 5) for x in lo],
                hi=[round(float(x), 5) for x in hi], step=step, S=int(pal.shape[1]), K=int(len(pal)), mats=NAMES,
                vb=len(vbe), ib=len(ibe))
    hj = json.dumps(head, separators=(",", ":")).encode()
    return b"MW1\n" + struct.pack("<I", len(hj)) + hj + pal.tobytes() + bytes(vbe) + bytes(ibe)


def pack(body):
    c = zlib.compressobj(9, zlib.DEFLATED, -15)
    return c.compress(body) + c.flush()


def is_big(name, V, F):
    """Vehicles, mounts / riders, crewed weapons and big or very detailed models get the higher ceiling."""
    words = name.split("_")
    diag = float(np.linalg.norm(V.max(0) - V.min(0)))
    return any(w in VEHICLE for w in words) or len(F) > BIG_TRIS or diag > BIG_DIAG


def export_mesh(name, out, verbose=True):
    """The slim mesh itself, all of it: slim.py already keeps triangles exactly where shape or paint changes
    faster than TAU (0.01 mm, colour weighted), so it is the visually lossless mesh and nothing is padded. Positions
    are quantised to <= STEP_MM. Only a file over its ceiling (CAP, CAP_BIG) is reduced (slim.simplify, colour and
    scheme aware) to the largest triangle count that fits. Writes out/m/<name>.bin; returns stats."""
    t0 = time.perf_counter()
    V, F, rgb, mat = load(name)
    big = is_big(name, V, F)
    cap = CAP_BIG if big else CAP
    pidx, pal = joint_palette(rgb, mat)
    extent = float((V.max(0) - V.min(0)).max())
    bits = int(min(16, max(12, np.ceil(np.log2(extent / STEP_MM + 1)))))

    def size(tris):
        used, f, e = simplify(V, F, rgb, mat, tris)
        return pack(encode(V[used], f, pidx[used], pal, bits=bits)), len(f), e

    blob, nt, err = size(len(F))
    if len(blob) > cap:  # (rare) reduce to the ceiling
        t = int(len(F) * cap / len(blob))
        for _ in range(6):
            blob, nt, err = size(t)
            if len(blob) <= cap and len(blob) > 0.97 * cap:
                break
            t = int(t * cap / len(blob) * (0.995 if len(blob) > cap else 1.0))
        while len(blob) > cap:
            t = int(t * 0.95)
            blob, nt, err = size(t)
    path = Path(out) / "m" / f"{name}.bin"
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_bytes(blob)
    os.replace(tmp, path)
    st = dict(name=name, slim=len(F), tris=nt, bytes=len(blob), cap=cap, big=big, bits=bits,
              step=round(extent / (2 ** bits - 1), 5), err=round(err, 5), K=len(pal), S=pal.shape[1])
    if verbose:
        print(f"  {name}: {len(F):,} -> {nt:,} tris, {len(blob) / 1000:.1f} KB (cap {cap // 1000} KB), {bits} bits, "
              f"K={len(pal)}, {time.perf_counter() - t0:.1f}s", flush=True)
    return st


# ---------------------------------------------------------------- thumbnails
BG, BG_TOP = "#2b2d35", "#4a4e5c"  # the previews' background (build.render)
THUMB = 200


def thumb_image(name, px=THUMB, render=560, pad=0.07):
    """A 3/4 front view of the whole slim mesh, lit and shaded as build.render does the previews, cropped square
    around the model (tall figures fill the height, vehicles the width) over the previews' gradient."""
    import pyvista as pv
    from materials import read_ply, add_painted
    from PIL import Image
    pv.OFF_SCREEN = True
    m = read_ply(str(ROOT / f"{name}.ply")).rotate_x(-90)  # Z-up -> Y-up, front (-Y) faces +Z
    pl = pv.Plotter(window_size=(render, render), off_screen=True)
    pl.set_background(BG, top=BG_TOP)
    add_painted(pl, m)
    pl.view_vector((0.55, 0.38, 1.0), viewup=(0, 1, 0))
    pl.reset_camera()
    img = pl.screenshot(return_img=True)
    pl.close()
    img = np.asarray(img)[:, :, :3].astype(np.int16)
    bgcol = img[:, :2].mean(1, keepdims=True)  # the gradient, per row (the model never reaches the edges)
    mask = np.abs(img - bgcol).sum(2) > 18
    ys, xs = np.nonzero(mask)
    if len(ys) == 0:
        return Image.fromarray(img.astype(np.uint8)).resize((px, px), Image.LANCZOS)
    cy, cx = (ys.min() + ys.max()) / 2, (xs.min() + xs.max()) / 2
    half = max(ys.max() - ys.min(), xs.max() - xs.min()) / 2 * (1 + 2 * pad)
    half = min(half, render / 2)
    cy = min(max(cy, half), render - half)
    cx = min(max(cx, half), render - half)
    box = tuple(int(round(v)) for v in (cx - half, cy - half, cx + half, cy + half))
    # the background gradient spans the full frame height again (as in the previews)
    crop = Image.fromarray(img.astype(np.uint8)).crop(box).resize((px, px), Image.LANCZOS)
    return crop


def export_thumb(name, out, quality=85):
    """WebP: at equal quality 40 % smaller than JPEG (200 px, 12 models: q85 2.6 KB vs 4.4 KB; q80 2.1 vs 3.8)."""
    im = thumb_image(name)
    path = Path(out) / "t" / f"{name}.webp"
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    im.save(tmp, "WEBP", quality=quality, method=6)
    os.replace(tmp, path)
    return path.stat().st_size


# ---------------------------------------------------------------- impostors
# Made by the browser, not here: once a model's mesh is decoded, the app renders a turntable of views into one atlas
# (frame f = row * YAWS + column, yaw steps of 360/YAWS degrees from the start view, one row per elevation in ELEVS,
# at (f % ATLAS_COLS, f // ATLAS_COLS)) with the 3D view's own shader and lights, keeps it in IndexedDB (keyed by the
# mesh file's hash) and swaps frames while dragging. The site carries no impostor bytes; only the layout is given here.
YAWS = 24  # 15 degree steps: neighbouring frames still overlap well while dragging
YAW0 = float(np.degrees(np.arctan2(0.5, 1.0)))  # the start view (0.5, -1, 0.35): front, a little right, above
ELEVS = (float(np.degrees(np.arctan2(0.35, np.hypot(0.5, 1.0)))), 45.0)  # the first row is the start view
ATLAS_COLS = 8  # frames per atlas row
FOV = 30.0  # vertical field of view of the view's centred square (the app's frameCamera)


def mesh_info(path):
    """(short content hash, scheme count) of a written mesh file (its header sits at the start of the stream)."""
    import hashlib
    data = path.read_bytes()
    head = zlib.decompressobj(-15).decompress(data[:65536], 65536)
    n = struct.unpack("<I", head[4:8])[0]
    hdr = json.loads(head[8:8 + n])
    return hashlib.sha1(data).hexdigest()[:12], hdr["S"]


# ---------------------------------------------------------------- site
def write_index(out, cats):
    sizes = {}
    for _, names in cats:
        for n in names:
            p = Path(out) / "m" / f"{n}.bin"
            sizes[n] = [p.stat().st_size, *mesh_info(p)] if p.exists() else [0, "", 1]
    sections = [dict(title="Armies", cats=[c for c, _ in cats if c.endswith("(army)")]),
                dict(title="Themes", cats=[c for c, _ in cats if not c.endswith("(army)")])]
    imp = dict(yaws=YAWS, yaw0=round(YAW0, 4), elevs=[round(e, 4) for e in ELEVS], cols=ATLAS_COLS, fov=FOV)
    data = dict(sections=sections, imp=imp,
                cats=[dict(name=c, models=[[n, label(n)] + sizes[n] for n in names]) for c, names in cats])
    (Path(out) / "index.json").write_text(json.dumps(data, separators=(",", ":"), ensure_ascii=False))
    (Path(out) / ".nojekyll").write_text("")  # GitHub Pages: serve the files as they are


def copy_app(out):
    for p in APP.rglob("*"):
        if p.is_file():
            d = Path(out) / p.relative_to(APP)
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, d)


VENDOR = {"three": "0.187.0", "meshoptimizer": "1.3.0", "fflate": "0.8.2", "esbuild": "0.25.10"}


def vendor(out, js_dir):
    """lib/: three.js (core classes the app imports + OrbitControls, tree-shaken and minified by esbuild),
    meshoptimizer's decoder and fflate's inflate (for browsers without DecompressionStream("deflate-raw")).
    Needs node/npm once: packages are installed into js_dir (pinned versions above)."""
    import subprocess
    js = Path(js_dir)
    js.mkdir(parents=True, exist_ok=True)
    if not (js / "node_modules" / "three").exists():
        (js / "package.json").write_text('{"private": true}')
        subprocess.run(["npm", "install", "--no-audit", "--no-fund"] + [f"{k}@{v}" for k, v in VENDOR.items()],
                       cwd=js, check=True)
    (js / "three-entry.js").write_text(
        "export { WebGLRenderer, WebGLRenderTarget, Scene, PerspectiveCamera, BufferGeometry, BufferAttribute, ShaderMaterial, Mesh, "
        "Vector3, DoubleSide, LinearSRGBColorSpace } from 'three';\n"
        "export { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';\n")
    (js / "inflate-entry.js").write_text("export { inflateSync } from 'fflate';\n")
    lib = Path(out).resolve() / "lib"
    lib.mkdir(parents=True, exist_ok=True)
    esb = str(js / "node_modules" / ".bin" / "esbuild")
    common = ["--bundle", "--format=esm", "--minify", "--target=es2020", "--legal-comments=none"]
    subprocess.run([esb, "three-entry.js", f"--outfile={lib / 'three.min.js'}"] + common, cwd=js, check=True)
    subprocess.run([esb, "inflate-entry.js", f"--outfile={lib / 'inflate.mjs'}"] + common, cwd=js, check=True)
    shutil.copy2(js / "node_modules" / "meshoptimizer" / "meshopt_decoder.mjs", lib / "meshopt_decoder.mjs")
    (lib / "LICENSES.txt").write_text(
        "three.js (MIT) https://github.com/mrdoob/three.js - meshoptimizer (MIT) https://github.com/zeux/meshoptimizer"
        " - fflate (MIT) https://github.com/101arrowz/fflate\n")


def _job(args):
    name, out, meshes, thumbs = args
    st = {"name": name}
    try:
        if meshes:
            st.update(export_mesh(name, out, verbose=False))
        if thumbs:
            st["thumb"] = export_thumb(name, out)
    except Exception as e:  # noqa: BLE001
        st["error"] = repr(e)
    print(f"  {name}: " + ", ".join(f"{k}={v}" for k, v in st.items() if k != "name"), flush=True)
    return st


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*")
    ap.add_argument("--out", default=str(REPO / "site"))
    ap.add_argument("--no-thumbs", action="store_true")
    ap.add_argument("--no-meshes", action="store_true")
    ap.add_argument("--part", help="K/N: only every N-th model from the K-th (split the work across hosts)")
    ap.add_argument("--jobs", type=int, default=6)
    ap.add_argument("--stats", help="write per-model stats (JSON) here (not into the site)")
    ap.add_argument("--js-dir", default=os.path.join(os.environ.get("TMPDIR", "/tmp"), "minis-web-js"),
                    help="where npm installs three.js / meshoptimizer / fflate / esbuild for lib/ (made if missing)")
    ap.add_argument("--vendor", action="store_true", help="rebuild lib/ even if present")
    a = ap.parse_args()
    cats = catalogue()
    names = [n for _, ns in cats for n in ns]
    todo = a.names or names
    unknown = [n for n in todo if n not in names]
    if unknown:
        sys.exit(f"not in the catalogue: {unknown}")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.part:
        k, n_ = (int(x) for x in a.part.split("/"))
        todo = todo[k::n_]
    jobs = [(n, str(out), not a.no_meshes, not a.no_thumbs) for n in todo]
    if jobs and (not a.no_meshes or not a.no_thumbs):
        from multiprocessing import get_context
        with get_context("spawn").Pool(a.jobs) as pool:
            stats = pool.map(_job, jobs, chunksize=1)
        if a.stats:
            Path(a.stats).write_text(json.dumps(stats))
        bad = [s for s in stats if "error" in s]
        if bad:
            print(f"{len(bad)} failed: {bad[:5]}")
    copy_app(out)
    if a.vendor or not (out / "lib" / "three.min.js").exists():
        vendor(out, a.js_dir)
    write_index(out, cats)
    total = sum(p.stat().st_size for p in out.rglob("*") if p.is_file())
    print(f"{len(names)} models in {len(cats)} categories; {out} totals {total / 1e6:.2f} MB")


if __name__ == "__main__":
    main()
