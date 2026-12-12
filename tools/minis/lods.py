"""Reduced-detail copy of a model, made on the fly (the viewer's l key): what 8K triangles look like.

Colour-aware, like slim.py: meshoptimizer simplifies to N triangles while weighing the shown paint (and material,
normals), so eyes, insignia and stripes keep their triangles and smooth cloth gives them up. The reduced mesh
keeps a subset of the shown mesh's vertices, so its colours are exact; reducing the shown (possibly re-schemed)
mesh makes every colour scheme work. Takes ~10-30 ms, so nothing is stored (the old models/original/lods/ folder
of pymeshlab reductions is obsolete).
"""
import numpy as np
import pyvista as pv

LEVELS = (8000,)


def available():
    import slim
    return slim.available()


def reduce(mesh, n):
    """mesh (RGB + material per vertex) at about n triangles; the mesh itself if it is already that small."""
    import slim
    F = np.asarray(mesh.faces).reshape(-1, 4)[:, 1:]
    if len(F) <= n:
        return mesh
    rgb = np.asarray(mesh.point_data["RGB"])
    mat = np.asarray(mesh.point_data["material"]) if "material" in mesh.point_data else np.zeros(len(rgb), np.uint8)
    used, f = slim.simplify(np.asarray(mesh.points, np.float32), F, rgb, mat, target=n)
    out = pv.PolyData(np.asarray(mesh.points, np.float32)[used],
                      faces=np.hstack([np.full((len(f), 1), 3, np.int64), f]).ravel())
    for key in ("RGB", "material"):
        if key in mesh.point_data:
            out.point_data[key] = np.asarray(mesh.point_data[key])[used]
    return out
