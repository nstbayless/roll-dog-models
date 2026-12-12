"""Paint materials for minis: each paint point carries one; a vertex takes its nearest point's. Also the one place
that knows the mesh file formats (read_ply reads both of them; see "Masters" below).

Stored as a per-vertex uchar `material` in the PLY (alongside red/green/blue); STL stays geometry only.
Rendering splits the mesh by material and gives each piece Phong settings that mimic the paint:
metal = true metallic paint (dim diffuse, strong highlight tinted by its own colour), glow = emissive-looking
(gems, lenses, magic), gloss = varnish/lacquer, satin = hair/polished wood, leather, skin and matte (default): both a dry clay look."""
import json
import lzma
import os

import numpy as np
import pyvista as pv

NAMES = ["matte", "skin", "leather", "satin", "gloss", "metal", "glow", "clear"]  # append only: ids are stored
ID = {n: i for i, n in enumerate(NAMES)}
PHONG = {  # ambient, diffuse, specular, specular_power
    "matte": (0.2, 0.86, 0.0, 1),  # unglazed clay: no sheen at all, a little more ambient to soften the shadows
    "skin": (0.21, 0.86, 0.015, 3),  # clay too, with only the faintest broad bloom
    "leather": (0.12, 0.85, 0.3, 22),
    "satin": (0.12, 0.85, 0.4, 30),
    "gloss": (0.1, 0.8, 0.85, 90),
    "metal": (0.14, 0.62, 1.0, 38),
    "glow": (0.85, 0.45, 0.0, 1),
    "clear": (0.2, 0.5, 0.9, 80),  # clear acrylic (flight stands, fairy wings): rendered semi-transparent
}
OPACITY = {"clear": 0.35}


def _tmp(path):
    """A hidden temp name beside path (no .ply/.png suffix, so nothing globbing the folder picks it up)."""
    d, b = os.path.split(str(path))
    return os.path.join(d, f".{b}.{os.getpid()}.tmp")


def write_ply(path, mesh, comment=None):
    """Binary PLY: float xyz, uchar rgb + material, triangle faces. Written to a temp file, then renamed into place.
    comment: an extra header line (slim.py marks its meshes "slim ...")."""
    V = np.asarray(mesh.points, "<f4")
    rgb = np.asarray(mesh.point_data["RGB"], np.uint8)
    mat = np.asarray(mesh.point_data.get("material", np.zeros(len(V))), np.uint8)
    F = np.asarray(mesh.faces).reshape(-1, 4)[:, 1:].astype("<i4")
    vt = np.dtype([("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("red", "u1"), ("green", "u1"), ("blue", "u1"),
                   ("material", "u1")])
    v = np.empty(len(V), vt)
    v["x"], v["y"], v["z"] = V.T
    v["red"], v["green"], v["blue"] = rgb.T
    v["material"] = mat
    ft = np.dtype([("n", "u1"), ("i", "<i4", 3)])
    f = np.empty(len(F), ft)
    f["n"], f["i"] = 3, F
    head = (f"ply\nformat binary_little_endian 1.0\ncomment materials: {' '.join(NAMES)}\n"
            + (f"comment {comment}\n" if comment else "")
            + 
            f"element vertex {len(V)}\nproperty float x\nproperty float y\nproperty float z\n"
            "property uchar red\nproperty uchar green\nproperty uchar blue\nproperty uchar material\n"
            f"element face {len(F)}\nproperty list uchar int vertex_indices\nend_header\n")
    tmp = _tmp(path)
    with open(tmp, "wb") as fh:
        fh.write(head.encode())
        fh.write(v.tobytes())
        fh.write(f.tobytes())
    os.replace(tmp, path)


def ply_header(path):
    with open(path, "rb") as fh:
        head = b""
        while not head.endswith(b"end_header\n"):
            line = fh.readline()
            if not line:
                break
            head += line
    return head.decode("latin-1")


def is_slim(path):
    """Whether a PLY is a slimmed display mesh (slim.py), rather than a full build mesh."""
    try:
        return "\ncomment slim" in ply_header(path)
    except OSError:
        return False


def read_ply(path):
    """Read a mesh: a PLY (keeps the material channel if this module wrote it, else falls back to pyvista) or a
    .master (full-resolution master, see below). Every tool reads meshes through here."""
    if str(path).endswith(MASTER):
        return read_master(path)[0]
    with open(path, "rb") as fh:
        head = b""
        while not head.endswith(b"end_header\n"):
            line = fh.readline()
            if not line:
                break
            head += line
        if b"property uchar material" not in head:
            return pv.read(path)
        n_v = int(head.split(b"element vertex ")[1].split(b"\n")[0])
        n_f = int(head.split(b"element face ")[1].split(b"\n")[0])
        vt = np.dtype([("x", "<f4"), ("y", "<f4"), ("z", "<f4"), ("red", "u1"), ("green", "u1"), ("blue", "u1"),
                       ("material", "u1")])
        v = np.frombuffer(fh.read(n_v * vt.itemsize), vt)
        f = np.frombuffer(fh.read(n_f * 13), np.dtype([("n", "u1"), ("i", "<i4", 3)]))
    pts = np.stack([v["x"], v["y"], v["z"]], 1).astype(np.float32)
    faces = np.hstack([np.full((n_f, 1), 3, np.int64), f["i"].astype(np.int64)]).ravel()
    m = pv.PolyData(pts, faces=faces)
    m.point_data["RGB"] = np.stack([v["red"], v["green"], v["blue"]], 1)
    m.point_data["material"] = v["material"].copy()
    return m


# ---------------------------------------------------------------- masters
# <name>[_base|_figure].master: the full-resolution build mesh, losslessly compressed (positions quantised to
# int16 over the bounding box: about 0.2 um on a figure, 1.5 um on a 100 mm vehicle). The print source (stl.py)
# and what schemes.py repaints; the .ply beside it is the slimmed display mesh (slim.py), a subset of its vertices.
# Layout: MAGIC, one JSON line (counts, quantisation, palette), then lzma of the meshoptimizer vertex codec
# (12 bytes a vertex: uint16 x3 position, uchar rgb, uchar material, uint16 palette index) and index codec.
MASTER = ".master"
MAGIC = b"MINIMASTER1\n"
_VT = np.dtype([("q", "<u2", 3), ("rgb", "u1", 3), ("mat", "u1"), ("pal", "<u2")])


def master_path(ply):
    return str(ply)[:-4] + MASTER if str(ply).endswith(".ply") else str(ply)


def _quant(V):
    V = np.asarray(V, np.float32)
    lo = V.min(0).astype(np.float32)
    step = np.float32(max(float((V.max(0) - lo).max()) / 65535.0, 1e-9))
    return lo, step, np.clip(np.round((V - lo) / step), 0, 65535).astype(np.uint16)


def _dequant(q, lo, step):
    return q.astype(np.float32) * np.float32(step) + np.asarray(lo, np.float32)


def canonical(V, F, *per_vertex):
    """The master's vertex order and positions: quantised (as stored, so a slim PLY's vertices are exactly master
    vertices) and in vertex-cache / first-use order (what the codec compresses best). Returns V, F, *per_vertex."""
    import meshoptimizer as mo
    lo, step, q = _quant(V)
    Vq = _dequant(q, lo, step)
    idx = np.ascontiguousarray(np.asarray(F).ravel(), np.uint32)
    dst = np.zeros_like(idx)
    mo.optimize_vertex_cache(dst, idx, len(idx), len(Vq))
    seen = np.full(len(Vq), -1, np.int64)
    u, first = np.unique(dst, return_index=True)
    seen[u] = first
    order = np.argsort(np.where(seen < 0, len(idx) + np.arange(len(Vq)), seen), kind="stable")
    remap = np.empty(len(Vq), np.int64)
    remap[order] = np.arange(len(Vq))
    F2 = remap[dst].reshape(-1, 3)
    return (Vq[order], F2) + tuple(None if a is None else np.asarray(a)[order] for a in per_vertex)


def write_master(path, V, F, rgb, mat, pal=None):
    """V, F already canonical(); pal = (idx per vertex, hexes, materials) or None."""
    import meshoptimizer as mo
    lo, step, q = _quant(V)
    v = np.zeros(len(V), _VT)
    v["q"], v["rgb"], v["mat"] = q, rgb, mat
    if pal is not None:
        v["pal"] = pal[0]
    idx = np.ascontiguousarray(np.asarray(F).ravel(), np.uint32)
    vb = mo.encode_vertex_buffer(v.view(np.uint8).reshape(len(V), _VT.itemsize), len(V), _VT.itemsize)
    ib = mo.encode_index_buffer(idx, len(idx), len(V))
    meta = dict(nv=len(V), nf=len(idx) // 3, lo=[float(x) for x in lo], step=float(step), vb=len(vb), ib=len(ib),
                pal=None if pal is None else dict(hex=[str(h) for h in pal[1]], mat=[str(m) for m in pal[2]]))
    tmp = _tmp(path)
    with open(tmp, "wb") as fh:
        fh.write(MAGIC + json.dumps(meta).encode() + b"\n" + lzma.compress(bytes(vb) + bytes(ib), preset=6))
    os.replace(tmp, path)


def read_master(path):
    """(mesh with RGB + material, pal dict(idx, hex, mat) or None)."""
    import meshoptimizer as mo
    with open(path, "rb") as fh:
        if fh.readline() != MAGIC:
            raise ValueError(f"{path}: not a master")
        meta = json.loads(fh.readline())
        blob = lzma.decompress(fh.read())
    nv, nf = meta["nv"], meta["nf"]
    raw = mo.decode_vertex_buffer(nv, _VT.itemsize, blob[:meta["vb"]])
    v = np.frombuffer(np.ascontiguousarray(raw).tobytes(), _VT, nv)
    F = np.asarray(mo.decode_index_buffer(nf * 3, 4, blob[meta["vb"]:meta["vb"] + meta["ib"]]), np.int64).reshape(nf, 3)
    V = _dequant(v["q"], np.array(meta["lo"], np.float32), np.float32(meta["step"]))
    m = pv.PolyData(V, faces=np.hstack([np.full((nf, 1), 3, np.int64), F]).ravel())
    m.point_data["RGB"] = v["rgb"].copy()
    m.point_data["material"] = v["mat"].copy()
    pal = None
    if meta.get("pal"):
        pal = dict(idx=v["pal"].copy(), hex=meta["pal"]["hex"], mat=meta["pal"]["mat"])
    return m, pal


# ---------------------------------------------------------------- images
def save_image(img, path, quality=90):
    """Save a rendered image (array or PIL image): .webp lossy at `quality` (previews), anything else as PIL does.
    Written to a temp file, then renamed into place."""
    from PIL import Image
    im = img if isinstance(img, Image.Image) else Image.fromarray(np.asarray(img))
    os.makedirs(os.path.dirname(str(path)) or ".", exist_ok=True)
    tmp = _tmp(path)
    fmt = {".webp": "WEBP", ".png": "PNG", ".jpg": "JPEG"}[os.path.splitext(str(path))[1].lower()]
    im.save(tmp, fmt, **(dict(quality=quality, method=4) if fmt == "WEBP" else {}))
    os.replace(tmp, path)
    return str(path)


def add_painted(pl, mesh, **kw):
    """Add a painted mini to a plotter: one actor per material (and per metal colour for tinted highlights)."""
    if "material" not in mesh.point_data:
        return [pl.add_mesh(mesh, scalars="RGB", rgb=True, smooth_shading=True, specular=0.25, **kw)]
    mesh = mesh.compute_normals(cell_normals=False, split_vertices=False, auto_orient_normals=False)
    mat = np.asarray(mesh.point_data["material"])
    faces = np.asarray(mesh.faces).reshape(-1, 4)[:, 1:]
    fm = np.where(mat[faces[:, 0]] == mat[faces[:, 1]], mat[faces[:, 0]], mat[faces[:, 2]])  # majority of 3
    actors = []
    for mid in np.unique(fm):
        sub = mesh.extract_cells(np.where(fm == mid)[0]).extract_surface(algorithm="dataset_surface")
        a, d, s, p = PHONG[NAMES[mid]]
        actor = pl.add_mesh(sub, scalars="RGB", rgb=True, smooth_shading=True, ambient=a, diffuse=d, specular=s,
                            specular_power=p, opacity=OPACITY.get(NAMES[mid], 1.0), **kw)
        if NAMES[mid] == "metal":  # highlight tinted by the metal's own colour
            actor.prop.specular_color = tuple(np.clip(np.asarray(sub.point_data["RGB"], float).mean(0) / 255 * 1.4, 0, 1))
        actors.append(actor)
    return actors
