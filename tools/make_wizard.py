#!/usr/bin/env python3
"""Procedural 28mm-scale wizard miniature, built as a signed distance field.

Units are millimetres, Z up, and the figure faces -Y. Every part is an SDF primitive
blended with smooth-min, then marching cubes extracts one watertight surface.
Usage: .venv/bin/python tools/make_wizard.py [out.stl] [voxel_mm] [target_tris]
"""
import sys
import numpy as np
import pyvista as pv

OUT = sys.argv[1] if len(sys.argv) > 1 else "models/original/wizard.stl"
VOX = float(sys.argv[2]) if len(sys.argv) > 2 else 0.12
TRIS = int(sys.argv[3]) if len(sys.argv) > 3 else 60000

# ---------- grid ----------
xs = np.arange(-13, 13, VOX, dtype=np.float32)
ys = np.arange(-13, 13, VOX, dtype=np.float32)
zs = np.arange(-0.5, 36, VOX, dtype=np.float32)
X, Y, Z = np.meshgrid(xs, ys, zs, indexing="ij")
P = (X, Y, Z)

# ---------- SDF helpers ----------
def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)

def smax(a, b, k):
    return -smin(-a, -b, k)

def sphere(c, r):
    return np.sqrt((X - c[0])**2 + (Y - c[1])**2 + (Z - c[2])**2) - r

def ellipsoid(c, r):
    px, py, pz = (X - c[0]) / r[0], (Y - c[1]) / r[1], (Z - c[2]) / r[2]
    k0 = np.sqrt(px**2 + py**2 + pz**2)
    k1 = np.sqrt((px / r[0])**2 + (py / r[1])**2 + (pz / r[2])**2)
    return k0 * (k0 - 1) / np.maximum(k1, 1e-6)

def cone_seg(a, b, ra, rb):
    """Capsule whose radius tapers linearly from ra at a to rb at b."""
    a, b = np.asarray(a, np.float32), np.asarray(b, np.float32)
    ba = b - a
    pax, pay, paz = X - a[0], Y - a[1], Z - a[2]
    h = np.clip((pax * ba[0] + pay * ba[1] + paz * ba[2]) / ba.dot(ba), 0, 1)
    d = np.sqrt((pax - ba[0] * h)**2 + (pay - ba[1] * h)**2 + (paz - ba[2] * h)**2)
    return d - (ra + (rb - ra) * h)

def chain(pts, radii, k=0.3):
    d = cone_seg(pts[0], pts[1], radii[0], radii[1])
    for i in range(1, len(pts) - 1):
        d = smin(d, cone_seg(pts[i], pts[i + 1], radii[i], radii[i + 1]), k)
    return d

def rbox(c, h, r):
    qx, qy, qz = np.abs(X - c[0]) - h[0], np.abs(Y - c[1]) - h[1], np.abs(Z - c[2]) - h[2]
    out = np.sqrt(np.maximum(qx, 0)**2 + np.maximum(qy, 0)**2 + np.maximum(qz, 0)**2)
    return out + np.minimum(np.maximum(qx, np.maximum(qy, qz)), 0) - r

theta = np.arctan2(Y, X)

# ---------- base: bevelled 25mm round base with rocks ----------
rr = np.sqrt(X**2 + Y**2)
dx, dz = rr - 12.0, np.abs(Z - 1.5) - 1.0
base = np.sqrt(np.maximum(dx, 0)**2 + np.maximum(dz, 0)**2) + np.minimum(np.maximum(dx, dz), 0) - 0.5
for c, r in [((-6.5, 4.0, 3.0), (2.4, 1.9, 1.3)), ((-4.6, 6.4, 2.9), (1.3, 1.1, 0.9)),
             ((7.6, 4.2, 2.9), (1.5, 1.2, 0.85)), ((3.0, 8.6, 2.9), (1.0, 0.9, 0.6)),
             ((-8.6, -3.8, 2.9), (1.1, 1.4, 0.7))]:
    base = smin(base, ellipsoid(c, r), 0.4)
# a little ground texture
# only on the top face, fading out before the rim, so the bevelled edge stays clean
tw = np.clip((Z - 2.2) / 0.5, 0, 1) * np.clip((11.3 - rr) / 0.8, 0, 1)
base = base + 0.06 * np.sin(X * 2.3 + np.sin(Y * 1.7)) * np.sin(Y * 2.1) * tw

# ---------- robe: flared, folded, elliptical ----------
rz = np.clip((Z - 3.0) / 16.5, 0, 1)
fold = 0.5 * (1 - rz)**1.2 * np.sin(7 * theta + 0.9 * np.sin(3 * theta + 0.5))
re = np.sqrt(X**2 + (Y * 1.15)**2)
R = 3.05 + 3.9 * (1 - rz)**1.7 + fold
robe = smax(smax((re - R) * 0.75, 3.0 - Z, 0.2), Z - 19.8, 0.3)

# ---------- cloak: hangs from the shoulders down the back ----------
cz = np.clip((Z - 3.2) / 19.5, 0, 1)
Rc = 3.45 + 4.1 * (1 - cz)**1.6 + 0.6 * (1 - cz) * np.sin(5 * theta + 1.3)  # just outside the robe
cloak = np.abs(re - Rc) - 0.38
cloak = smax(cloak, -(Y + 1.2 * (1 - cz)), 0.4)   # back half only, wrapping a little further at the hem
cloak = smax(cloak, Z - 22.8, 0.4)                # tucks under the shoulders
cloak = smax(cloak, 3.1 - Z, 0.2)

# ---------- torso, shoulders, neck, belt, pouch ----------
torso = ellipsoid((0, 0.1, 21.4), (2.95, 2.05, 3.5))
shoulders = cone_seg((-2.9, 0.1, 23.3), (2.9, 0.1, 23.3), 1.15, 1.15)
neck = cone_seg((0, 0.1, 23.8), (0, -0.15, 25.4), 0.85, 0.75)
collar = np.sqrt((np.sqrt(X**2 + ((Y - 0.2) * 1.1)**2) - 1.55)**2 + (Z - 24.1)**2) - 0.45
belt = np.sqrt((re - 3.3)**2 + ((Z - 18.7) * 1.4)**2) - 0.36
pouch = rbox((2.35, -2.15, 17.6), (0.55, 0.3, 0.75), 0.25)
buckle = rbox((0, -2.95, 18.7), (0.45, 0.15, 0.4), 0.08)

# ---------- head, face, beard ----------
head = ellipsoid((0, -0.15, 26.6), (1.75, 1.9, 2.0))
nose = cone_seg((0, -1.85, 27.0), (0, -2.35, 26.25), 0.32, 0.24)
brow = ellipsoid((0, -1.6, 27.25), (1.15, 0.45, 0.32))
cheeks = smin(sphere((0.75, -1.45, 26.3), 0.55), sphere((-0.75, -1.45, 26.3), 0.55), 0.2)
moust = smin(chain([(0, -2.2, 25.95), (0.7, -2.15, 25.7), (1.1, -1.95, 25.0)], [0.3, 0.28, 0.18]),
             chain([(0, -2.2, 25.95), (-0.7, -2.15, 25.7), (-1.1, -1.95, 25.0)], [0.3, 0.28, 0.18]), 0.15)
beard = chain([(0, -1.55, 25.7), (0, -2.35, 24.2), (0.1, -2.85, 22.2), (0.05, -3.0, 20.4), (-0.1, -2.95, 18.9)],
              [1.35, 1.45, 1.2, 0.8, 0.25], k=0.4)
beard = beard + 0.11 * np.sin(X * 9.0 + Z * 0.8) - 0.04  # flowing strands
eyes = smin(sphere((0.62, -1.75, 26.85), 0.24), sphere((-0.62, -1.75, 26.85), 0.24), 0.05)

# ---------- hat: drooping wide brim, bent cone ----------
hr = np.sqrt(X**2 + (Y - 0.15)**2)
ht = np.arctan2(Y - 0.15, X)
zc = 28.15 - 0.045 * hr**2 + 0.12 * np.sin(3 * ht + 0.4) + 0.25 * np.clip(-(Y + 2) / 3, 0, 1)
brim = smax(np.abs(Z - zc) - 0.3, hr - 5.1, 0.25)
crown = chain([(0, 0.15, 27.9), (0, 0.35, 30.2), (0.1, 0.9, 32.2), (0.15, 1.9, 33.6), (0.1, 3.1, 34.0)],
              [2.45, 1.85, 1.15, 0.6, 0.22], k=0.5)
crown = crown + 0.07 * np.sin(np.arctan2(Y, X) * 5 + Z)  # creased felt
hatband = smax(np.abs(np.sqrt(X**2 + (Y - 0.2)**2) - 2.42) - 0.18, np.abs(Z - 28.7) - 0.35, 0.1)

# ---------- right arm holds the staff ----------
r_upper = cone_seg((2.95, 0.1, 23.4), (4.35, 0.35, 20.6), 1.05, 0.95)
r_fore = cone_seg((4.35, 0.35, 20.6), (5.0, -0.75, 21.15), 0.9, 1.35)       # flared sleeve
r_drape = cone_seg((4.6, -0.3, 20.6), (4.7, -0.5, 19.0), 0.7, 0.35)
r_hand = ellipsoid((5.45, -1.2, 21.25), (0.7, 0.75, 0.85))

# ---------- left arm raised, palm forward ----------
l_upper = cone_seg((-2.95, 0.1, 23.4), (-4.25, -1.5, 21.1), 1.05, 0.95)
l_fore = cone_seg((-4.25, -1.5, 21.1), (-3.95, -3.6, 22.3), 0.9, 1.35)
l_drape = cone_seg((-4.15, -2.6, 21.3), (-4.05, -3.1, 19.4), 0.75, 0.35)
l_hand = ellipsoid((-3.85, -4.45, 22.75), (0.55, 0.45, 0.9))
l_thumb = cone_seg((-3.5, -4.35, 22.4), (-3.15, -4.5, 22.75), 0.22, 0.18)
fingers = None
for i, fx in enumerate((-4.2, -3.95, -3.7)):
    f = cone_seg((fx, -4.5, 23.3), (fx - 0.05 * i, -4.6, 24.0), 0.2, 0.15)
    fingers = f if fingers is None else smin(fingers, f, 0.08)

# ---------- staff: gnarled shaft, claw head, crystal ----------
staff = chain([(5.55, -1.25, 3.0), (5.75, -1.35, 9.0), (5.45, -1.15, 15.0), (5.7, -1.25, 21.0),
               (5.5, -1.3, 27.0), (5.65, -1.25, 30.6)], [0.55, 0.5, 0.52, 0.48, 0.5, 0.58], k=0.4)
staff = staff + 0.06 * np.sin(Z * 2.2 + theta * 3)
knots = smin(sphere((5.7, -1.25, 12.3), 0.65), sphere((5.55, -1.3, 26.0), 0.62), 0.2)
claws = None
for a in (0, 2.09, 4.19):
    cx, cy = 5.6 + 0.85 * np.cos(a), -1.25 + 0.85 * np.sin(a)
    c = chain([(5.6, -1.25, 30.6), (cx, cy, 31.6), (5.6 + 0.45 * np.cos(a), -1.25 + 0.45 * np.sin(a), 33.4)],
              [0.4, 0.3, 0.12], k=0.15)
    claws = c if claws is None else smin(claws, c, 0.15)
qx, qy, qz = np.abs(X - 5.6), np.abs(Y + 1.25), np.abs(Z - 32.2)
crystal = (qx + qy + qz / 1.9 - 0.75) * 0.5

# ---------- boot toes peeking under the hem ----------
boots = smin(ellipsoid((1.35, -5.55, 3.45), (0.85, 1.3, 0.6)), ellipsoid((-1.5, -5.25, 3.45), (0.85, 1.3, 0.6)), 0.1)

# ---------- assemble ----------
body = smin(robe, torso, 0.9)
body = smin(body, shoulders, 0.7)
body = smin(body, cloak, 0.5)
body = smin(body, neck, 0.4)
body = smin(body, collar, 0.3)
body = smin(body, belt, 0.15)
body = smin(body, pouch, 0.15)
body = smin(body, buckle, 0.05)
body = smin(body, boots, 0.25)
face = smin(smin(smin(head, nose, 0.2), brow, 0.35), cheeks, 0.3)
face = smax(face, -eyes, 0.08)
face = smin(face, moust, 0.12)
body = smin(body, face, 0.3)
body = smin(body, beard, 0.35)
hat = smin(smin(brim, crown, 0.5), hatband, 0.1)
body = smin(body, hat, 0.2)
for part in (r_upper, r_fore, r_drape, r_hand, l_upper, l_fore, l_drape, l_hand, l_thumb, fingers):
    body = smin(body, part, 0.35)
staff_all = smin(smin(smin(staff, knots, 0.3), claws, 0.2), crystal, 0.1)
body = smin(body, staff_all, 0.2)
body = smin(body, base, 0.6)
del X, Y, Z

# ---------- mesh ----------
grid = pv.ImageData(dimensions=body.shape, spacing=(VOX,) * 3, origin=(xs[0], ys[0], zs[0]))
grid.point_data["sdf"] = body.ravel(order="F")
def faces_only(m):  # drop stray line/vertex cells that contouring can emit
    return pv.PolyData(m.points, faces=m.faces).triangulate().clean()

mesh = faces_only(grid.contour([0.0], scalars="sdf", method="flying_edges"))
mesh = faces_only(mesh.connectivity("largest").extract_surface(algorithm="dataset_surface"))
print(f"marching cubes: {mesh.n_cells:,} tris")
mesh = mesh.smooth_taubin(n_iter=20, pass_band=0.1)  # smooth voxel steps first
if mesh.n_cells > TRIS:  # topology-preserving decimation keeps the surface closed
    mesh = mesh.decimate_pro(1 - TRIS / mesh.n_cells, feature_angle=50, preserve_topology=True,
                             boundary_vertex_deletion=False)
b = mesh.bounds
print(f"final: {mesh.n_cells:,} tris, {b[1]-b[0]:.1f} x {b[3]-b[2]:.1f} x {b[5]-b[4]:.1f} mm, "
      f"watertight={mesh.n_open_edges == 0}")
import os
os.makedirs(os.path.dirname(OUT) or ".", exist_ok=True)
mesh.save(OUT, binary=True)
print("wrote", OUT)
