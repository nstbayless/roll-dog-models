"""Paint materials for minis: each paint point carries one; a vertex takes its nearest point's.

Stored as a per-vertex uchar `material` in the PLY (alongside red/green/blue); STL stays geometry only.
Rendering splits the mesh by material and gives each piece Phong settings that mimic the paint:
metal = true metallic paint (dim diffuse, strong highlight tinted by its own colour), glow = emissive-looking
(gems, lenses, magic), gloss = varnish/lacquer, satin = hair/polished wood, leather, skin and matte (default): both a dry clay look."""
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


def write_ply(path, mesh):
    """Binary PLY: float xyz, uchar rgb + material, triangle faces."""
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
            f"element vertex {len(V)}\nproperty float x\nproperty float y\nproperty float z\n"
            "property uchar red\nproperty uchar green\nproperty uchar blue\nproperty uchar material\n"
            f"element face {len(F)}\nproperty list uchar int vertex_indices\nend_header\n")
    with open(path, "wb") as fh:
        fh.write(head.encode())
        fh.write(v.tobytes())
        fh.write(f.tobytes())


def read_ply(path):
    """Read a PLY; keeps the material channel if this module wrote it, else falls back to pyvista."""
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
