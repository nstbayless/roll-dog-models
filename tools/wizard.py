#!/usr/bin/env python3
"""Procedural 28mm wizard miniature (Numba SDF version).

mm units, Z up, figure faces -Y.
Usage: uv run tools/wizard.py [out.stl] [voxel_mm] [target_tris]
"""
import math
import sys
import time

import numpy as np
from numba import njit

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from sdflib import (smin, smax, sphere, ellipsoid, cone_seg, chain, rbox, clamp,  # noqa: E402
                    build_mesh, colourize, ring)

F = np.float32
BEARD_P = np.array([(0, -1.55, 25.7), (0, -2.35, 24.2), (0.1, -2.85, 22.2), (0.05, -3.0, 20.4), (-0.1, -2.95, 18.9)], F)
BEARD_R = np.array([1.35, 1.45, 1.2, 0.8, 0.25], F)
CROWN_P = np.array([(0, 0.15, 27.9), (0, 0.35, 30.2), (0.1, 0.9, 32.2), (0.15, 1.9, 33.6), (0.1, 3.1, 34.0)], F)
CROWN_R = np.array([2.45, 1.85, 1.15, 0.6, 0.22], F)
STAFF_P = np.array([(5.55, -1.25, 3.0), (5.75, -1.35, 9.0), (5.45, -1.15, 15.0), (5.7, -1.25, 21.0),
                    (5.5, -1.3, 27.0), (5.65, -1.25, 30.6)], F)
STAFF_R = np.array([0.55, 0.5, 0.52, 0.48, 0.5, 0.58], F)
MOUST_R = np.array([0.3, 0.28, 0.18], F)
MOUST_A = np.array([(0, -2.2, 25.95), (0.7, -2.15, 25.7), (1.1, -1.95, 25.0)], F)
MOUST_B = np.array([(0, -2.2, 25.95), (-0.7, -2.15, 25.7), (-1.1, -1.95, 25.0)], F)
CLAW_R = np.array([0.4, 0.3, 0.12], F)
CLAWS = np.array([[(5.6, -1.25, 30.6),
                    (5.6 + 0.85 * math.cos(a), -1.25 + 0.85 * math.sin(a), 31.6),
                    (5.6 + 0.45 * math.cos(a), -1.25 + 0.45 * math.sin(a), 33.4)]
                   for a in (0.0, 2.0944, 4.1888)], F)
ROCKS = np.array([(-6.5, 4.0, 3.0, 2.4, 1.9, 1.3), (-4.6, 6.4, 2.9, 1.3, 1.1, 0.9), (7.6, 4.2, 2.9, 1.5, 1.2, 0.85),
                  (3.0, 8.6, 2.9, 1.0, 0.9, 0.6), (-8.6, -3.8, 2.9, 1.1, 1.4, 0.7)], F)


@njit(cache=True)
def base_sdf(x, y, z):
    rr = math.sqrt(x * x + y * y)
    dx, dz = rr - 12.0, abs(z - 1.5) - 1.0
    d = math.sqrt(max(dx, 0.0)**2 + max(dz, 0.0)**2) + min(max(dx, dz), 0.0) - 0.5
    for i in range(ROCKS.shape[0]):
        r = ROCKS[i]
        d = smin(d, ellipsoid(x, y, z, r[0], r[1], r[2], r[3], r[4], r[5]), 0.4)
    tw = clamp((z - 2.2) / 0.5, 0.0, 1.0) * clamp((11.3 - rr) / 0.8, 0.0, 1.0)
    return d + 0.06 * math.sin(x * 2.3 + math.sin(y * 1.7)) * math.sin(y * 2.1) * tw


@njit(cache=True)
def scene(x, y, z):
    theta = math.atan2(y, x)
    re = math.sqrt(x * x + (y * 1.15)**2)
    # robe
    rz = clamp((z - 3.0) / 16.5, 0.0, 1.0)
    fold = 0.5 * (1 - rz)**1.2 * math.sin(7 * theta + 0.9 * math.sin(3 * theta + 0.5))
    R = 3.05 + 3.9 * (1 - rz)**1.7 + fold
    robe = smax(smax((re - R) * 0.75, 3.0 - z, 0.2), z - 19.8, 0.3)
    # cloak (back half)
    cz = clamp((z - 3.2) / 19.5, 0.0, 1.0)
    Rc = 3.45 + 4.1 * (1 - cz)**1.6 + 0.6 * (1 - cz) * math.sin(5 * theta + 1.3)
    cloak = abs(re - Rc) - 0.38
    cloak = smax(cloak, -(y + 1.2 * (1 - cz)), 0.4)
    cloak = smax(cloak, z - 22.8, 0.4)
    cloak = smax(cloak, 3.1 - z, 0.2)
    # torso etc
    torso = ellipsoid(x, y, z, 0, 0.1, 21.4, 2.95, 2.05, 3.5)
    shoulders = cone_seg(x, y, z, -2.9, 0.1, 23.3, 2.9, 0.1, 23.3, 1.15, 1.15)
    neck = cone_seg(x, y, z, 0, 0.1, 23.8, 0, -0.15, 25.4, 0.85, 0.75)
    collar = math.sqrt((math.sqrt(x * x + ((y - 0.2) * 1.1)**2) - 1.55)**2 + (z - 24.1)**2) - 0.45
    belt = math.sqrt((re - 3.3)**2 + ((z - 18.7) * 1.4)**2) - 0.36
    pouch = rbox(x, y, z, 2.35, -2.15, 17.6, 0.55, 0.3, 0.75, 0.25)
    buckle = rbox(x, y, z, 0, -2.95, 18.7, 0.45, 0.15, 0.4, 0.08)
    # head
    head = ellipsoid(x, y, z, 0, -0.15, 26.6, 1.75, 1.9, 2.0)
    nose = cone_seg(x, y, z, 0, -1.85, 27.0, 0, -2.35, 26.25, 0.32, 0.24)
    brow = ellipsoid(x, y, z, 0, -1.6, 27.25, 1.15, 0.45, 0.32)
    cheeks = smin(sphere(x, y, z, 0.75, -1.45, 26.3, 0.55), sphere(x, y, z, -0.75, -1.45, 26.3, 0.55), 0.2)
    moust = smin(chain(x, y, z, MOUST_A, MOUST_R, 0.15), chain(x, y, z, MOUST_B, MOUST_R, 0.15), 0.15)
    beard = chain(x, y, z, BEARD_P, BEARD_R, 0.4) + 0.11 * math.sin(x * 9.0 + z * 0.8) - 0.04
    eyes = smin(sphere(x, y, z, 0.62, -1.75, 26.85, 0.24), sphere(x, y, z, -0.62, -1.75, 26.85, 0.24), 0.05)
    # hat
    hr = math.sqrt(x * x + (y - 0.15)**2)
    ht = math.atan2(y - 0.15, x)
    zc = 28.15 - 0.045 * hr * hr + 0.12 * math.sin(3 * ht + 0.4) + 0.25 * clamp(-(y + 2) / 3, 0.0, 1.0)
    brim = smax(abs(z - zc) - 0.3, hr - 5.1, 0.25)
    crown = chain(x, y, z, CROWN_P, CROWN_R, 0.5) + 0.07 * math.sin(theta * 5 + z)
    hatband = smax(abs(math.sqrt(x * x + (y - 0.2)**2) - 2.42) - 0.18, abs(z - 28.7) - 0.35, 0.1)
    # right arm + staff hand
    r_arm = smin(cone_seg(x, y, z, 2.95, 0.1, 23.4, 4.35, 0.35, 20.6, 1.05, 0.95),
                 cone_seg(x, y, z, 4.35, 0.35, 20.6, 5.0, -0.75, 21.15, 0.9, 1.35), 0.35)
    r_arm = smin(r_arm, cone_seg(x, y, z, 4.6, -0.3, 20.6, 4.7, -0.5, 19.0, 0.7, 0.35), 0.35)
    r_arm = smin(r_arm, ellipsoid(x, y, z, 5.45, -1.2, 21.25, 0.7, 0.75, 0.85), 0.35)
    # left arm raised
    l_arm = smin(cone_seg(x, y, z, -2.95, 0.1, 23.4, -4.25, -1.5, 21.1, 1.05, 0.95),
                 cone_seg(x, y, z, -4.25, -1.5, 21.1, -3.95, -3.6, 22.3, 0.9, 1.35), 0.35)
    l_arm = smin(l_arm, cone_seg(x, y, z, -4.15, -2.6, 21.3, -4.05, -3.1, 19.4, 0.75, 0.35), 0.35)
    l_arm = smin(l_arm, ellipsoid(x, y, z, -3.85, -4.45, 22.75, 0.55, 0.45, 0.9), 0.35)
    l_arm = smin(l_arm, cone_seg(x, y, z, -3.5, -4.35, 22.4, -3.15, -4.5, 22.75, 0.22, 0.18), 0.35)
    for i in range(3):
        fx = -4.2 + 0.25 * i
        l_arm = smin(l_arm, cone_seg(x, y, z, fx, -4.5, 23.3, fx - 0.05 * i, -4.6, 24.0, 0.2, 0.15), 0.08)
    # staff
    staff = chain(x, y, z, STAFF_P, STAFF_R, 0.4) + 0.06 * math.sin(z * 2.2 + theta * 3)
    staff = smin(staff, smin(sphere(x, y, z, 5.7, -1.25, 12.3, 0.65), sphere(x, y, z, 5.55, -1.3, 26.0, 0.62), 0.2), 0.3)
    claws = 1e9
    for i in range(3):
        c = chain(x, y, z, CLAWS[i], CLAW_R, 0.15)
        claws = c if i == 0 else smin(claws, c, 0.15)
    crystal = (abs(x - 5.6) + abs(y + 1.25) + abs(z - 32.2) / 1.9 - 0.75) * 0.5
    staff = smin(smin(staff, claws, 0.2), crystal, 0.1)
    boots = smin(ellipsoid(x, y, z, 1.35, -5.55, 3.45, 0.85, 1.3, 0.6),
                 ellipsoid(x, y, z, -1.5, -5.25, 3.45, 0.85, 1.3, 0.6), 0.1)
    # assemble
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
    body = smin(body, smin(smin(brim, crown, 0.5), hatband, 0.1), 0.2)
    body = smin(body, r_arm, 0.35)
    body = smin(body, l_arm, 0.35)
    body = smin(body, staff, 0.2)
    return smin(body, base_sdf(x, y, z), 0.6)


# ---------------- paint: (x, y, z, colour, sharpness) ----------------
PURPLE, PURPLE_DK, PURPLE_HAT = "#5b2c86", "#3b1c5e", "#4c2474"
GOLD, SKIN, BEARD, BEARD_LT = "#d4a72c", "#d9a283", "#bdb39a", "#d8cfae"
LEATHER, WOOD, CRYSTAL, BOOT = "#5a3920", "#5e4027", "#62e0ff", "#33241a"


def robe_r(z):
    rz = min(max((z - 3.0) / 16.5, 0.0), 1.0)
    return 3.05 + 3.9 * (1 - rz) ** 1.7


def paint():
    pts = []
    front = lambda p: p[1] < -1.0  # noqa: E731
    # base: earthy top, dark painted rim, grey rocks
    pts += ring((0, 0, 3.0), (0, 0, 1), 10.6, 10, "#6b5b45", 0.15)
    pts += ring((0, 0, 3.0), (0, 0, 1), 8.0, 8, "#7a6a4f", 0.15, phase=0.3)
    pts += ring((0, 0, 1.4), (0, 0, 1), 12.9, 16, "#2c2926", 1.0)
    for r in ROCKS:
        pts.append((r[0], r[1], r[2] + r[5] * 0.6, "#8c877d", 0.4))
    # robe: purple, darker toward the hem; gold hem trim
    for z, col in ((5.0, "#4d2473"), (7.5, "#53287b"), (10.5, PURPLE), (14.0, PURPLE), (17.5, "#63309a")):
        pts += ring((0, 0, z), (0, 0, 1), robe_r(z), 24, col, 0.3, squash_y=1.15)
    pts += ring((0, 0, 3.3), (0, 0, 1), robe_r(3.3), 24, GOLD, 1.0, squash_y=1.15)
    # cloak (back): darker purple
    for z in (5.5, 8.0, 10.5, 13.0, 15.5, 18.0, 20.5, 22.5):
        cz = (z - 3.2) / 19.5
        pts += ring((0, 0, z), (0, 0, 1), 3.45 + 4.1 * (1 - cz) ** 1.6 + 0.3, 12, PURPLE_DK, 0.3,
                    squash_y=1.15, skip=lambda p: p[1] < 0.2)
    # torso + collar
    pts += [(2.4, -1.2, 21.5, PURPLE, 0.3), (-2.4, -1.2, 21.5, PURPLE, 0.3), (0, 1.9, 21.5, PURPLE, 0.3),
            (3.2, 0.1, 24.0, PURPLE, 0.5), (-3.2, 0.1, 24.0, PURPLE, 0.5), (2.1, 1.3, 23.9, PURPLE_DK, 0.5),
            (-2.1, 1.3, 23.9, PURPLE_DK, 0.5), (0, 1.9, 23.6, PURPLE_DK, 0.5), (1.9, -1.0, 23.9, PURPLE, 0.5),
            (-1.9, -1.0, 23.9, PURPLE, 0.5)]
    pts += [(0, 1.6, 26.4, BEARD, 0.6), (1.3, 1.0, 26.3, BEARD, 0.6), (-1.3, 1.0, 26.3, BEARD, 0.6),
            (0, 1.2, 25.3, BEARD, 0.6), (1.7, 0.0, 26.0, BEARD, 0.6), (-1.7, 0.0, 26.0, BEARD, 0.6)]
    pts += ring((0, 0.2, 24.3), (0, 0, 1), 1.9, 10, GOLD, 1.0, skip=front)
    # belt, buckle, pouch, boots
    pts += ring((0, 0, 18.7), (0, 0, 1), 3.62, 16, LEATHER, 1.0, squash_y=1.15, skip=lambda p: p[1] > 0.3)
    pts += [(0, -3.2, 18.7, GOLD, 1.0), (2.35, -2.55, 17.6, "#6e4a2a", 1.0), (2.35, -2.1, 17.0, "#6e4a2a", 1.0),
            (1.35, -6.4, 3.6, BOOT, 1.0), (-1.5, -6.1, 3.6, BOOT, 1.0)]
    # sleeves (purple) with gold cuffs; hands skin
    pts += [(3.8, 0.3, 22.1, PURPLE, 0.3), (4.7, -0.2, 20.9, PURPLE, 0.3), (4.7, -0.4, 19.2, PURPLE, 0.3),
            (-3.7, -0.7, 22.3, PURPLE, 0.3), (-4.1, -2.5, 21.6, PURPLE, 0.3), (-4.1, -3.0, 19.6, PURPLE, 0.3)]
    pts += ring((5.0, -0.75, 21.15), (0.65, -1.1, 0.55), 1.4, 6, GOLD, 1.0)
    pts += ring((-3.95, -3.6, 22.3), (0.3, -2.1, 1.2), 1.4, 6, GOLD, 1.0)
    pts += [(5.6, -1.5, 21.3, SKIN, 0.8), (5.9, -1.0, 21.5, SKIN, 0.8),
            (-3.85, -4.7, 22.75, SKIN, 0.8), (-3.95, -4.6, 23.8, SKIN, 0.8), (-3.2, -4.55, 22.7, SKIN, 0.8)]
    # face, eyes, beard, moustache
    pts += [(0, -2.5, 26.3, SKIN, 0.7), (0.95, -1.9, 26.4, SKIN, 0.7), (-0.95, -1.9, 26.4, SKIN, 0.7),
            (0, -2.0, 27.3, SKIN, 0.7), (1.5, -1.0, 26.6, SKIN, 0.7), (-1.5, -1.0, 26.6, SKIN, 0.7),
            (0.62, -1.95, 26.85, "#2a1d16", 1.0), (-0.62, -1.95, 26.85, "#2a1d16", 1.0)]
    for i, (bx, by, bz) in enumerate(BEARD_P):
        pts.append((bx, by - 0.4, bz, BEARD_LT if i < 2 else BEARD, 0.15))
    pts += [(0.75, -2.45, 25.65, BEARD_LT, 0.4), (-0.75, -2.45, 25.65, BEARD_LT, 0.4)]
    # hat: purple, gold band
    for z, r, yc in ((29.6, 2.1, 0.3), (30.8, 1.75, 0.5), (32.0, 1.2, 0.85), (33.2, 0.75, 1.5)):
        pts += ring((0, yc, z), (0, 0, 1), r, 10, PURPLE_HAT, 0.3)
    pts += [(0.1, 3.1, 34.0, PURPLE_HAT, 0.3), (0.15, 2.4, 33.9, PURPLE_HAT, 0.3)]
    pts += ring((0, 0.15, 27.6), (0, 0, 1), 4.0, 14, PURPLE_HAT, 0.3)
    pts += ring((0, 0.15, 27.6), (0, 0, 1), 3.0, 12, PURPLE_HAT, 0.6, skip=lambda p: p[1] < -1.5)
    pts += ring((0, 0.2, 28.7), (0, 0, 1), 2.65, 10, GOLD, 1.0)
    # staff: wood, crystal
    for a, b in zip(STAFF_P[:-1], STAFF_P[1:]):
        for t in np.linspace(0, 1, 5, endpoint=False):
            pts.append((*(a + (b - a) * t), WOOD, 0.9))
    pts.append((*STAFF_P[-1], WOOD, 0.9))
    pts += [(5.7, -1.25, 12.3, "#4b321e", 0.4), (5.55, -1.3, 26.0, "#4b321e", 0.4)]
    for c in CLAWS:
        pts += [(*c[1], WOOD, 0.4), (*c[2], WOOD, 0.4)]
    pts.append((5.6, -1.25, 32.2, CRYSTAL, 1.0))
    return pts


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "models/original/wizard.stl"
    vox = float(sys.argv[2]) if len(sys.argv) > 2 else 0.12
    tris = int(sys.argv[3]) if len(sys.argv) > 3 else 60000
    t = time.perf_counter()
    mesh = build_mesh(scene, (-13.0, -13.0, -0.5), (13.0, 13.0, 36.0), vox, target_tris=tris)
    mesh.save(out, binary=True)
    colourize(mesh, paint())
    mesh.save(out.rsplit(".", 1)[0] + ".ply", texture="RGB", binary=True)
    b = mesh.bounds
    print(f"wrote {out}: {b[1]-b[0]:.1f} x {b[3]-b[2]:.1f} x {b[5]-b[4]:.1f} mm, total {time.perf_counter()-t:.1f}s")
