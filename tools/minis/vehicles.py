"""Vehicles (no bases): tank, jeep, APC, slightly worn car and fuel tanker for each of the Legion (1930s riveted
olive-brown, brass, arcane teal), the Squad (sleek sci-fi blue armour, light strips) and the raiders (rust, scrap
plate, spikes), plus a barely-running post-apocalyptic bus and a generic wooden catapult. Front faces -Y, the
ground is z = 0 (everything below is cut flat). Builders draw at ~7 mm per metre and SCALE (1.7) lifts them to ~12 mm per metre, compressed game scale.
Helpers: tyre, track, lamp, slit, rivet_line, spike_row, dents, rust_patches, spare, jerrycan, ground_cut.
"""
import numpy as np

from scene import unit, shade, perp_frame
from characters2 import std_material, _beast_fig
from legion import C as LGC
from squad import P as SQP
from raiders import K as RDK
from marines import M as MRM
from cultists import C as CTC, censer
import fae as fz

STYLE = {
    "lg": dict(body="#5e5238", dark="#3e3626", trim=LGC["BRASS"], metal=LGC["STEEL"], glass=LGC["GLASS"],
               tyre="#1e1c1a", accent=LGC["ARCANE"], mark=LGC["RED"], light="#ffe7a0", spokes=True),
    "sq": dict(body=SQP["ARMOR"], dark=SQP["ARMOR_DK"], trim=SQP["STRIPE"], metal=SQP["GUN"], glass=SQP["VISOR"],
               tyre="#1a1b1e", accent=SQP["LAMP"], mark=SQP["STRIPE"], light=SQP["LENS"], spokes=False),
    "rd": dict(body=RDK["RUST"], dark=RDK["SCRAP_DK"], trim=RDK["SCRAP"], metal=RDK["CHROME"], glass=RDK["GLASS"],
               tyre=RDK["RUBBER"], accent=RDK["FIRE"], mark="#d8b030", light="#ffd27a", spokes=False),
    "mr": dict(body=MRM["OLIVE"], dark=MRM["ARMOR"], trim=MRM["GUN_LT"], metal=MRM["GUN"], glass="#33433f",
               tyre=MRM["BOOT"], accent=MRM["LENS"], mark=MRM["TAN"], light=MRM["GLOW"], spokes=False),
    "ct": dict(body=CTC["ROBE"], dark=CTC["UNDER"], trim=CTC["BRASS"], metal=CTC["IRON"], glass="#2a1e22",
               tyre="#141012", accent=CTC["SIGIL"], mark=CTC["MASK"], light=CTC["FLAME"], spokes=True),
    "fae": dict(body=fz.CEDAR, dark=fz.BARK, trim=fz.CEDAR_LT, metal=fz.BARK_LT, glass=fz.GAUZE,
                tyre=fz.BARK, accent=fz.AMBER, mark=fz.ANTLER, light=fz.AMBER, spokes=False),
}
RUSTS = ("#8a5232", "#b4743e", "#5a3220")
X = np.array([1.0, 0, 0])


def materials(sc, S):
    std_material(sc)
    sc.material("metal", S["metal"], S["trim"] if S is not STYLE["sq"] else S["metal"], "#c9ccd1", LGC["BRASS"])
    sc.material("satin", S["body"], S["dark"], *RUSTS)
    sc.material("gloss", S["glass"])
    sc.material("matte", S["tyre"])
    sc.material("glow", S["accent"], S["light"], "#ff7a1a", "#ff3a1a")


def ground_cut(sc):
    sc.box((0, 0, -10.0), (300, 300, 10.0), 0.0, None, op="s", k=0.0)


# ---------------------------------------------------------------- parts
def tyre(sc, c, r, w, S, spokes=False, flat=False, hub=None, treads=16):
    c = np.asarray(c, float)
    side = 1.0 if c[0] >= 0 else -1.0
    sc.cylinder(c, X, r, w / 2, min(w * 0.3, r * 0.3), S["tyre"], k=0.1)
    for a in np.linspace(0, 2 * np.pi, treads, endpoint=False):
        rr = np.array([0, np.cos(a), np.sin(a)])
        if flat and rr[2] < -0.8:
            continue
        sc.box(c + rr * (r - 0.05), (w / 2 * 0.85, 0.32 * r / 3, 0.2), 0.08, S["tyre"],
               axes=(X, (0, -np.sin(a), np.cos(a))), k=0.05)
    hub = hub or S["metal"]
    o = c + X * side * (w / 2)
    sc.cylinder(o, X, r * 0.58, 0.18, 0.12, hub, k=0.08)
    sc.cylinder(o + X * side * 0.2, X, r * 0.2, 0.2, 0.08, shade(hub, 0.7), k=0.05)
    if spokes:
        for a in np.linspace(0, 2 * np.pi, 10, endpoint=False):
            rr = np.array([0, np.cos(a), np.sin(a)])
            sc.capsule(o + rr * r * 0.2, o + rr * r * 0.68, 0.12, None, hub, k=0.03)
    else:
        for a in np.linspace(0, 2 * np.pi, 5, endpoint=False):
            sc.sphere(o + X * side * 0.18 + np.array([0, np.cos(a), np.sin(a)]) * r * 0.36, 0.14, shade(hub, 0.7), k=0.02)
    if flat:  # the flattened tyre bulges where it sags onto the ground
        sc.ellipsoid(c + (0, 0, -r + 0.5), (w / 2 + 0.25, r * 0.55, 0.7), S["tyre"], k=0.3)


def wheel_z(r, flat=False):
    return r + (0.05 if not flat else -0.55)


def running_gear(sc, x_in, ys, z, top, S):
    """Axles between each wheel pair and chassis rails up into the body, so wheels hang on something."""
    for y in ys:
        sc.capsule((-x_in, y, z), (x_in, y, z), 0.55, 0.55, shade(S["metal"], 0.7), k=0.1)
    y0, y1 = min(ys), max(ys)
    for x in (-2.6, 2.6):
        sc.box((x, (y0 + y1) / 2, (z + top) / 2), (0.6, (y1 - y0) / 2 + 1.0, (top - z) / 2 + 0.5), 0.2,
               shade(S["metal"], 0.6), k=0.1)


def track(sc, x, y0, y1, r, w, S, n=5, skirt=None):
    """Track run: a rounded belt with cleats, road wheels on the outer face, and an optional armour skirt."""
    side = 1.0 if x >= 0 else -1.0
    L, yc = (y1 - y0) / 2, (y0 + y1) / 2
    sc.box((x, yc, r), (w / 2, L + r, r), r * 0.92, S["tyre"], k=0.1)
    for y in np.arange(y0, y1 + 0.01, 0.9):  # cleats on top
        sc.box((x, y, 2 * r), (w / 2, 0.18, 0.15), 0.06, S["tyre"], k=0.04)
    sc.box((x - side * (w / 2 + 0.9), yc, r * 1.3), (1.4, L, r * 0.55), 0.3, shade(S["metal"], 0.6), k=0.1)  # suspension
    for y in np.linspace(y0, y1, n):
        sc.cylinder((x + side * w / 2, y, r * 0.9), X, r * 0.68, 0.22, 0.1, S["metal"], k=0.06)
        sc.cylinder((x + side * (w / 2 + 0.2), y, r * 0.9), X, r * 0.22, 0.12, 0.05, shade(S["metal"], 0.7), k=0.03)
    for yy in (y0 - r * 0.15, y1 + r * 0.15):  # drive sprocket and idler
        sc.cylinder((x + side * w / 2, yy, r * 1.05), X, r * 0.6, 0.24, 0.1, shade(S["metal"], 0.8), k=0.06)
    if skirt:
        sc.box((x + side * (w / 2 + 0.25), yc, r * 1.55), (0.22, L + r * 0.6, r * 0.55), 0.15, skirt, k=0.1)


def lamp(sc, c, n, r, S, rim=None):
    n = unit(n)
    sc.cylinder(c, n, r * 1.25, 0.25, 0.1, rim or S["metal"], k=0.06)
    sc.sphere(c + n * 0.1, r, S["light"], k=0.04, mat="glow")


def slit(sc, c, n, w, S, h=0.22):
    n = unit(n)
    u = unit(np.cross(n, (0, 0, 1)))
    sc.box(c, (w, 0.3, h), 0.06, S["dark"], axes=(u, n), k=0.04)
    sc.box(c + n * 0.25, (w * 0.85, 0.08, h * 0.45), 0.03, S["glass"], axes=(u, n), k=0.02)


def rivet_line(sc, a, b, n, colour, r=0.15):
    a, b = np.asarray(a, float), np.asarray(b, float)
    for t in np.linspace(0, 1, n):
        sc.sphere(a + (b - a) * t, r, colour, k=0.02, sharp=1.0)


def spike_row(sc, a, b, n, d, colour, length=1.4, r=0.32):
    a, b, d = np.asarray(a, float), np.asarray(b, float), unit(d)
    for t in np.linspace(0, 1, n):
        p = a + (b - a) * t
        sc.capsule(p, p + d * length, r, 0.04, colour, k=0.04, sharp=1.0)


def dents(sc, pts, r=0.7):
    for p in pts:
        sc.sphere(p, r, None, op="s", k=0.25)


def rust_patches(sc, centre, reach, n, seed, zmin=0.6, size=0.9, colours=RUSTS):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        d = unit(rng.normal(size=3) * (1, 1, 0.6))
        q = sc.surface(np.asarray(centre) + d * reach, -d, reach=reach)
        if q is not None and q[2] > zmin:
            sc.ellipsoid(q, (size, size * 0.75, 0.12), colours[rng.integers(len(colours))], axes=perp_frame(d)[:2],
                         k=0.15, noise=(0.05, 4, 1))


def jerrycan(sc, c, colour, axes=((1, 0, 0), (0, 1, 0))):
    sc.box(c, (0.55, 1.1, 1.5), 0.2, colour, axes=axes, k=0.05)
    sc.capsule(np.asarray(c) + (0, -0.5, 1.6), np.asarray(c) + (0, 0.5, 1.6), 0.15, None, colour, k=0.04)


def spare(sc, c, r, w, S, n=(0, 1, 0)):
    n = unit(n)
    sc.cylinder(c, n, r, w / 2, w * 0.3, S["tyre"], k=0.1)
    sc.cylinder(np.asarray(c) + n * w / 2, n, r * 0.55, 0.15, 0.1, S["metal"], k=0.06)


def body_box(sc, c, half, rnd, colour, slope=0.0, **kw):
    """Box tipped by `slope` radians about X (positive: top leans back)."""
    ax_y = (0, np.cos(slope), np.sin(slope))
    sc.box(c, half, rnd, colour, axes=(X, ax_y), **kw)


def fender(sc, c, r, w, colour, th=0.22):
    """Mudguard: a half shell over a wheel."""
    c = np.asarray(c, float)
    sc.ellipsoid(c + (-np.sign(c[0]) * 0.3, 0, 0), (w / 2 + 0.9, r + 0.7, r + 0.7), colour, shell=th, k=0.1,
                 sharp=0.95, clip=((0, 0, -1), c + (0, 0, 0.3)), clipk=0.05)


def plate(sc, c, half, n, colour, rivets=None, noise=None):
    n = unit(n)
    u = unit(np.cross((0, 0, 1), n)) if abs(n[2]) < 0.9 else np.array([1.0, 0, 0])
    v = np.cross(n, u)
    sc.box(c, (half[0], half[1], 0.16), 0.08, colour, axes=(u, v), k=0.05, noise=noise)
    if rivets:
        for su in (-1, 1):
            for sv in (-1, 1):
                sc.sphere(np.asarray(c) + n * 0.15 + u * su * half[0] * 0.8 + v * sv * half[1] * 0.8, 0.16, rivets,
                          k=0.02, sharp=1.0)


def slab(sc, a, b, width, th, colour, lat=X, rnd=0.12, inset=0.0, **kw):
    """Flat armour plate whose centre line runs from edge a to edge b, `width` half-wide along `lat` (which must be
    perpendicular to b - a). `inset` pushes the plate inward along -normal and thickens it by the same amount, so the
    outer face stays on the a-b line while the back fills the wedge-shaped gap behind a sloped plate."""
    a, b, lat = np.asarray(a, float), np.asarray(b, float), unit(lat)
    v = unit(b - a)
    n = np.cross(lat, v)
    c = (a + b) / 2 - n * inset / 2 if inset else (a + b) / 2
    sc.box(c, (width, np.linalg.norm(b - a) / 2, th + inset / 2), rnd, colour, axes=(lat, v), **kw)
    return n


def smoke_rack(sc, c, d, lat, n, S):
    """A block with a row of smoke-grenade tubes firing along d."""
    c, d, lat = np.asarray(c, float), unit(d), unit(lat)
    w = unit(np.cross((0, 0, 1), lat))
    sc.box(c, (0.42 * n, 0.5, 0.4), 0.1, S["dark"], axes=(lat, w), k=0.06)
    for j in range(n):
        p = c + lat * (j - (n - 1) / 2) * 0.8 + (0, 0, 0.35)
        sc.cylinder(p + d * 0.35, d, 0.3, 0.5, 0.08, S["metal"], k=0.04)
        sc.cylinder(p + d * 0.86, d, 0.18, 0.04, 0.02, S["dark"], k=0.01)


def aim(yaw=0.45, pitch=0.04):
    """Turret/gun direction swung across toward -X so the sheet's front-left camera sees it side-on."""
    return unit((-np.sin(yaw), -np.cos(yaw), pitch))


# ---------------------------------------------------------------- tank
def _lg_tank(sc, S):
    """Legion tank, redone: a riveted interwar medium on track guards, stepped nose with a driver's hood and a hull
    MG, a tall turret turned with its long iron-banded gun, cupola with the hatch thrown open, a big regimental
    banner flying off the bustle, a field kit on the guards, and front-line wear: dents, pocks, rust and mud.
    Years past its last refit: no parade brass left, rivets and fittings in dull iron, the banner a scorched,
    tattered rag on a scrap pole, welded patch plates over old hits, sandbags on the glacis, wire on the guards."""
    A, D, M = S["body"], S["dark"], S["metal"]
    T = "#4a4640"  # rivets, bands and fittings in dull, sooty iron: the parade brass is long gone
    MUD, WOOD, CANVAS = "#4a3a26", "#6e4524", "#8a7a5a"
    RAG, PATCH, WELD = "#6e3428", "#6a6458", "#3a3632"
    Z = np.array([0, 0, 1.0])
    r, w = 3.4, 3.2
    for x in (-8.6, 8.6):
        track(sc, x, -14.6, 15.5, r, w, S, n=6)
    hc = np.array([0, 0.3, 7.6])
    body_box(sc, hc, (7.0, 15.0, 2.6), 0.45, A, k=0.15)                                                    # hull
    gl_a, gl_b = np.array([0, -14.4, 10.0]), np.array([0, -18.0, 7.6])
    gn = slab(sc, gl_a, gl_b, 6.8, 0.35, A, k=0.12)                                                         # upper glacis
    slab(sc, (0, -18.0, 7.6), (0, -15.8, 4.4), 6.6, 0.35, D, k=0.12)                                       # lower nose
    sc.box((0, -15.2, 6.8), (6.6, 1.0, 1.5), 0.3, A, k=0.12)
    gv, go = unit(gl_b - gl_a), -gn                                                                         # down-slope, out

    def G(x, t, h=0.35):  # a point on the glacis face, t from its top edge (0) to the nose (1)
        return gl_a + (gl_b - gl_a) * t + X * x + go * h

    for s in (-1, 1):
        rivet_line(sc, G(s * 6.4, 0.04, 0.38), G(s * 6.4, 0.96, 0.38), 6, T)
        for y in np.linspace(-12, 13, 6):  # riveted plate seams on the flanks
            rivet_line(sc, (s * 7.05, y, 8.0), (s * 7.05, y, 9.9), 3, T)
        sc.capsule((s * 7.05, -14.2, 10.15), (s * 7.05, 15.0, 10.15), 0.12, None, T, k=0.02)               # edge strip
        body_box(sc, (s * 9.0, 0.3, 7.5), (2.3, 15.6, 0.2), 0.12, D, k=0.1)                               # track guard
        droop = 1.0 if s < 0 else 0.0  # the left front guard has been bent down by something
        slab(sc, (s * 9.0, -15.2, 7.5), (s * (9.0 + droop * 0.4), -18.0, 5.8 - droop), 2.2, 0.18, D, k=0.08)
        for y in (-10.0, 0.0, 10.0):  # guard brackets
            sc.box((s * 7.5, y, 7.0), (0.6, 0.15, 0.55), 0.05, D, k=0.04)
        # headlamp on a stalk, brass rim
        sc.capsule((s * 5.2, -16.2, 8.75), (s * 5.2, -16.5, 9.4), 0.15, None, M, k=0.03)
        lamp(sc, (s * 5.2, -16.7, 9.55), (0, -1, 0.1), 0.5, S, T)
        sc.capsule((s * 4.0, -16.4, 5.6), (s * 4.0, -17.5, 5.6), 0.32, None, M, k=0.04)                    # tow hooks
        sc.torus((s * 4.0, -17.65, 5.6), X, 0.45, 0.12, colour=M, k=0.03)
        sc.box((s * 5.6, 15.45, 9.4), (0.6, 0.1, 0.25), 0.04, "#ff3a1a", k=0.02, mat="glow")              # tail lamps
        # exhaust: a pipe out of the rear plate into a long sooty silencer
        sc.capsule((s * 1.4, 15.0, 7.0), (s * 1.4, 15.8, 7.0), 0.3, None, M, k=0.04)
        sc.capsule((s * 1.4, 15.8, 7.0), (s * 5.4, 15.8, 7.0), 0.55, None, shade(M, 0.6), k=0.05)
        sc.ellipsoid((s * 5.9, 15.8, 7.0), (0.25, 0.42, 0.42), "#1a1714", k=0.04)
        sc.ellipsoid((s * 3.4, 16.3, 7.2), (0.7, 0.12, 0.35), RUSTS[0], k=0.05, noise=(0.05, 4, 1))
    sc.capsule((-5.5, 15.6, 9.0), (5.5, 15.6, 9.0), 0.45, None, WOOD, k=0.05)                             # unditching beam
    for x in (-4.5, 4.5):
        sc.box((x, 15.6, 9.0), (0.25, 0.5, 0.6), 0.05, M, k=0.03)
    # spare track links bolted across the glacis, and a ball-mounted hull MG
    for x in (-4.2, 4.6):
        for t in (0.22, 0.4, 0.58):
            sc.box(G(x, t, 0.5), (1.5, 0.38, 0.14), 0.06, S["tyre"], axes=(X, gv), k=0.03)
            sc.box(G(x, t, 0.68), (0.18, 0.22, 0.1), 0.03, M, axes=(X, gv), k=0.02)
    mg = G(1.4, 0.3, 0.45)
    sc.sphere(mg, 0.75, D, k=0.06)
    sc.capsule(mg, mg + unit((0, -1, 0.05)) * 2.6, 0.18, 0.15, M, k=0.03)
    sc.cylinder(mg + unit((0, -1, 0.05)) * 2.5, (0, -1, 0.05), 0.24, 0.18, 0.05, M, k=0.02)
    # driver's hood with a vision slit and hatch
    sc.box((-3.2, -13.0, 10.7), (1.8, 1.5, 0.8), 0.3, A, k=0.1)
    slit(sc, (-3.2, -14.5, 11.0), (0, -1, 0.1), 0.9, S)
    sc.cylinder((-3.2, -12.6, 11.5), Z, 0.95, 0.1, 0.05, D, k=0.04)
    rivet_line(sc, (-4.9, -14.45, 10.4), (-1.5, -14.45, 10.4), 5, T)
    # engine deck: louvres, a rolled tarpaulin
    body_box(sc, (0, 10.4, 10.4), (5.0, 4.4, 0.45), 0.2, D, k=0.1)
    for y in np.linspace(7.6, 13.2, 7):
        sc.box((0, y, 10.88), (4.2, 0.16, 0.08), 0.03, M, k=0.02)
    sc.capsule((-4.6, 14.2, 11.35), (4.6, 14.2, 11.35), 0.6, None, CANVAS, k=0.1, noise=(0.04, 6, 1))
    for x in (-3.0, 3.0):
        sc.torus((x, 14.2, 11.35), X, 0.66, 0.08, colour="#2a1a10", k=0.02)
    # field kit on the guards: a tow cable coil, shovel and pick on the left; jerrycans and ammo boxes on the right
    for i in range(3):
        sc.torus((-9.2, 6.0, 7.84 + i * 0.3), Z, 1.35 - i * 0.06, 0.17, colour=shade(M, 0.8), k=0.06)
    for y in (4.6, 7.4):  # straps over the coil
        sc.box((-9.2, y, 8.2), (0.3, 0.12, 0.55), 0.04, "#2a1a10", k=0.05)
    sc.capsule((-9.7, -9.6, 7.85), (-9.7, -3.6, 7.85), 0.15, None, WOOD, k=0.03)
    sc.box((-9.7, -10.4, 7.8), (0.6, 0.85, 0.07), 0.05, M, k=0.03)
    sc.capsule((-8.4, -8.0, 7.85), (-8.4, -2.4, 7.85), 0.15, None, WOOD, k=0.03)
    sc.capsule((-8.4, -2.4, 7.85), (-8.4, -1.6, 8.6), 0.13, 0.08, M, k=0.03)
    sc.capsule((-8.4, -2.4, 7.85), (-8.4, -1.6, 7.3), 0.13, 0.08, M, k=0.03)
    for y in (-6.6, -1.0):  # clamps
        sc.box((-9.05, y, 7.95), (1.2, 0.12, 0.12), 0.04, D, k=0.02)
    for y in (7.6, 10.0):
        jerrycan(sc, (9.2, y, 9.2), "#4f5a46")
    for y in (-8.0, -4.6):
        sc.box((9.2, y, 8.35), (1.0, 1.4, 0.65), 0.12, WOOD, k=0.05)
        sc.box((9.2, y, 9.02), (1.05, 0.12, 0.04), 0.02, M, k=0.01)
    sc.box((9.2, -1.4, 8.1), (0.8, 1.0, 0.45), 0.1, M, k=0.04)                                             # tool box

    # ---- turret, turned with the gun
    d = aim()
    fw = unit((d[0], d[1], 0))
    lt, bk = np.cross(fw, Z), -fw
    tb = np.array([0, 1.5, 10.2])

    def L(x, y, z):  # turret-local point: x right, y back, z up
        return tb + lt * x + bk * y + Z * z

    ax = (lt, bk)
    sc.cylinder(tb, Z, 4.6, 0.35, 0.1, D, k=0.05)                                                           # ring
    sc.box(L(0, 0.4, 2.0), (4.0, 4.6, 1.8), 0.5, A, axes=ax, k=0.15)                                       # body
    sc.box(L(0, 5.6, 2.3), (3.2, 1.6, 1.2), 0.35, A, axes=ax, k=0.12)                                      # bustle
    slab(sc, L(0, -4.1, 3.7), L(0, -5.0, 0.6), 3.7, 0.35, A, lat=lt, inset=0.6, k=0.1)                    # front plate
    for s in (-1, 1):
        for y in (-3.2, -1.0, 1.2, 3.4):
            rivet_line(sc, L(s * 4.06, y, 0.6), L(s * 4.06, y, 3.4), 4, T)
        slit(sc, L(s * 4.0, -2.1, 2.8), lt * s, 0.6, S)
        sc.cylinder(L(s * 4.05, 2.3, 1.4), lt * s, 0.32, 0.12, 0.05, D, k=0.03)                            # pistol port
        sc.chain([L(s * 4.0, -1.4, 3.3), L(s * 4.35, -1.1, 3.3), L(s * 4.35, 2.6, 3.3), L(s * 4.0, 2.9, 3.3)],
                 [0.1] * 4, M, k=0.03)                                                                      # handrail
        sc.box(L(s * 4.07, 0.6, 1.9), (0.06, 1.3, 0.8), 0.05, S["mark"], axes=ax, k=0.03)                 # red badge
        sc.box(L(s * 4.12, 0.1, 1.9), (0.05, 0.1, 0.55), 0.02, "#c8c0a8", axes=ax, k=0.01)                 # "IV"
        for sg in (-1, 1):  # painted on in off-white
            sc.box(L(s * 4.12, 0.95 + sg * 0.22, 1.9), (0.05, 0.08, 0.57), 0.02, "#c8c0a8",
                   axes=(lt, unit(bk + Z * sg * 0.35)), k=0.01)
    rivet_line(sc, L(-3.6, -4.3, 3.85), L(3.6, -4.3, 3.85), 7, T)
    # mantlet and the long gun: fume extractor, iron bands, muzzle brake; a coax MG beside it
    m = L(0, -5.4, 2.0)
    sc.box(m, (1.8, 0.7, 1.3), 0.3, D, axes=ax, k=0.08)
    for x in (-1.3, 1.3):
        for z in (-0.8, 0.8):
            sc.sphere(m + lt * x + Z * z - bk * 0.72, 0.17, T, k=0.02, sharp=1.0)
    sc.capsule(m, m + d * 12.5, 0.55, 0.42, M, k=0.04, sharp=1.0)
    sc.cylinder(m + d * 6.0, d, 0.78, 0.8, 0.2, D, k=0.04)
    for t in (2.2, 3.6, 8.6):
        sc.torus(m + d * t, d, 0.6, 0.12, colour=T, k=0.02, mat="metal")
    sc.cylinder(m + d * 12.4, d, 0.72, 0.28, 0.08, D, k=0.03)
    sc.cylinder(m + d * 13.2, d, 0.72, 0.28, 0.08, D, k=0.03)
    sc.capsule(m + d * 12.4, m + d * 13.2, 0.45, None, D, k=0.03)
    sc.capsule(m + lt * 1.15 - Z * 0.5, m + lt * 1.15 - Z * 0.5 + d * 2.8, 0.15, None, M, k=0.03)
    for p_ in (L(-2.0, -4.8, 1.0), L(2.6, -4.7, 3.0), G(-1.0, 0.7, 0.36), G(2.8, 0.15, 0.36)):  # bullet pocks
        sc.sphere(p_, 0.17, None, op="s", k=0.02)
    # cupola, hatch thrown open, vision blocks; searchlight; whip aerial
    cu = L(-1.6, 1.6, 4.2)
    sc.cylinder(cu, Z, 1.4, 0.6, 0.15, D, k=0.06)
    for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):
        o = lt * np.cos(a) + bk * np.sin(a)
        sc.box(cu + o * 1.38 + Z * 0.15, (0.32, 0.08, 0.14), 0.03, S["glass"], axes=(np.cross(Z, o), o), k=0.02)
    sc.cylinder(L(-1.6, 3.15, 6.0), bk, 1.3, 0.12, 0.05, A, k=0.04)
    sc.capsule(L(-2.4, 3.0, 4.8), L(-0.8, 3.0, 4.8), 0.14, None, M, k=0.03)
    sc.capsule(L(-3.3, -2.8, 3.6), L(-3.3, -3.1, 4.3), 0.14, None, M, k=0.03)
    lamp(sc, L(-3.3, -3.3, 4.6), fw, 0.5, S, T)
    sc.capsule(L(-2.6, 5.6, 3.4), L(-3.0, 7.4, 10.0), 0.09, 0.05, M, k=0.02)
    sc.sphere(L(-3.0, 7.4, 10.0), 0.16, T, k=0.02)
    # bustle rack: rails, kit bags
    sc.chain([L(-3.0, 4.4, 3.9), L(-3.0, 7.4, 3.9), L(3.0, 7.4, 3.9), L(3.0, 4.4, 3.9)], [0.1] * 4, M, k=0.03)
    for x, c_ in ((-1.6, CANVAS), (0.4, "#5a5440")):
        sc.ellipsoid(L(x, 6.0, 4.0), (1.0, 0.9, 0.6), c_, axes=ax, k=0.15, noise=(0.04, 5, 1))
    # what is left of the regimental colour: a scorched, shot-through rag on a bent length of pipe, lashed to the
    # bustle rack, its fly end burnt and torn into tails
    pb, pk_, pt = L(2.6, 5.2, 3.4), L(2.9, 5.6, 8.4), L(2.95, 5.65, 12.4)  # kinked low, upright where the rag flies
    sc.capsule(pb, pk_, 0.2, 0.18, M, k=0.04)
    sc.capsule(pk_, pt, 0.18, 0.16, M, k=0.04)
    sc.cylinder(pb, Z, 0.45, 0.3, 0.08, D, k=0.04)
    for z_ in (4.2, 4.7):  # wire lashing to the rack
        sc.torus(pb + Z * (z_ - 3.4), Z, 0.26, 0.07, colour=WELD, k=0.02)
    pts = [pt + bk * (0.05 + i * 1.15) + lt * 0.5 * np.sin(i * 1.3) - Z * (0.35 + 0.16 * i) for i in range(7)]
    sc.chain(pts[:6], [0.12] * 6, S["mark"], k=0.04)  # the rolled top edge holds the rag together
    rag_h = (2.0, 2.2, 1.5, 2.0, 1.1, 1.6)  # ragged lower edge
    for i in range(6):
        a_, b_ = pts[i], pts[i + 1]
        v = unit(b_ - a_)
        u = unit(np.cross(v, Z))
        H = rag_h[i]
        col = S["mark"] if i < 4 else shade(S["mark"], 0.45)  # the fly end scorched
        if i < 5:
            sc.box((a_ + b_) / 2 - Z * H, (0.08, np.linalg.norm(b_ - a_) / 2 + 0.06, H), 0.05, col,
                   axes=(u, v), k=0.04)
        else:  # torn into tails
            for e, hh in ((0.6, 1.4), (2.2, 0.9)):
                sc.box((a_ + b_) / 2 - Z * e, (0.08, np.linalg.norm(b_ - a_) / 2 + 0.25, hh * 0.45), 0.05, col,
                       axes=(u, unit(v - Z * 0.25)), k=0.04)
    for i, zz in ((1, 1.4), (3, 2.3)):  # shot holes
        sc.sphere((pts[i] + pts[i + 1]) / 2 - Z * zz, 0.28, None, op="s", k=0.03)
    # welded patches over old hits on the hull flanks and turret, beaded round with weld
    for c_, n_, hw in (((-7.0, -2.6, 8.8), X * -1, (1.5, 1.0)), ((7.0, 9.6, 9.1), X, (1.3, 0.8)),
                       ((-7.0, 11.4, 8.4), X * -1, (0.9, 0.7)), (L(4.0, -2.9, 1.2), lt, (0.9, 0.7))):
        n_ = unit(n_)
        u_ = unit(np.cross(Z, n_))
        p_ = np.asarray(c_, float) + n_ * 0.15
        sc.box(p_, (hw[0], hw[1], 0.14), 0.06, PATCH, axes=(u_, Z), k=0.04)
        for e in (-1, 1):
            sc.capsule(p_ + n_ * 0.05 + u_ * e * hw[0] - Z * hw[1], p_ + n_ * 0.05 + u_ * e * hw[0] + Z * hw[1],
                       0.11, None, WELD, k=0.03, noise=(0.03, 9, 0))
            sc.capsule(p_ + n_ * 0.05 + Z * e * hw[1] - u_ * hw[0], p_ + n_ * 0.05 + Z * e * hw[1] + u_ * hw[0],
                       0.11, None, WELD, k=0.03, noise=(0.03, 9, 0))
    # sandbags packed along the foot of the glacis as extra armour
    sandbag_row(sc, G(-5.8, 0.8, 0.35), G(5.8, 0.8, 0.35), 5, up=go, seed=3)
    # a coil of barbed wire hung on the front of the left track guard
    wc = [np.array([-9.0 + 0.75 * np.cos(t * 1.9), -13.8 + t * 0.21, 8.45 + 0.75 * np.sin(t * 1.9)])
          for t in np.linspace(0, 22, 70)]
    sc.chain(wc, [0.08] * len(wc), WELD, k=0.02)
    for p_ in wc[3::6]:
        sc.capsule(p_ - Z * 0.22, p_ + Z * 0.22, 0.06, None, WELD, k=0.01)
    # front-line wear: dents, rust, mud thrown up over the running gear and the lower hull
    dents(sc, [(-7.45, -6.0, 9.0), (7.45, 4.0, 8.9), (-7.45, 9.5, 9.3), G(-3.0, 0.8, 0.8)], r=0.65)
    dents(sc, [L(4.45, -0.4, 1.0)], r=0.6)
    rust_patches(sc, (0, 0, 9.0), 16, 34, 21, zmin=7.6, size=0.9)
    rng_ = np.random.default_rng(11)
    with sc.detail(0.08):
        for _ in range(110):
            x = rng_.choice((-1, 1)) * 14.0
            q = sc.surface((x, rng_.uniform(-16, 16), rng_.uniform(0.6, 6.4)), (-np.sign(x), 0, 0), reach=6)
            if q is not None:
                sc.ellipsoid(q, (0.12, rng_.uniform(0.3, 0.8), rng_.uniform(0.2, 0.5)), MUD, k=0.1)
        for _ in range(25):
            q = sc.surface((rng_.uniform(-6, 6), -22.0, rng_.uniform(4.6, 7.4)), (0, 1, 0), reach=8)
            if q is not None:
                sc.ellipsoid(q, (rng_.uniform(0.3, 0.7), 0.12, rng_.uniform(0.2, 0.4)), MUD, k=0.1)
    return L(0, 0, 4.0)


def tank(sc, f):
    S = STYLE[f]
    materials(sc, S)
    if f == "lg":
        return _beast_fig({"head": _lg_tank(sc, S)})
    r, w = 3.4, 3.2
    for x in (-8.6, 8.6):
        track(sc, x, -15.0, 15.5, r, w, S, n=6)
    hull_c = np.array([0, 0.3, 7.6])
    if f == "sq":  # faceted hull: two-plane nose, sloped side armour over segmented skirts, raised engine deck
        A, D = S["body"], S["dark"]
        body_box(sc, hull_c + (0, 1.2, 0), (7.2, 14.8, 2.4), 0.3, A, k=0.15)
        sc.box((0, -15.2, 6.6), (7.0, 1.9, 1.4), 0.2, A, k=0.12)                                           # nose filler
        slab(sc, (0, -13.2, 9.9), (0, -19.0, 7.4), 7.0, 0.35, A, k=0.12)                                  # upper glacis
        slab(sc, (0, -19.0, 7.4), (0, -16.6, 4.2), 6.8, 0.35, D, k=0.12)                                  # lower nose
        for s in (-1, 1):
            n = slab(sc, (s * 10.7, 1.0, 8.1), (s * 7.0, 1.0, 10.0), 16.2, 0.28, A, lat=(0, s, 0), k=0.1)  # side armour
            slab(sc, (s * 10.3, 1.0, 8.3) + n * 0.3, (s * 9.5, 1.0, 8.71) + n * 0.3, 15.4, 0.07, S["trim"],
                 lat=(0, s, 0), k=0.02)
            for i, y in enumerate(np.linspace(-13.0, 15.0, 5)):                                           # skirt panels
                sc.box((s * 10.5, y, 6.1), (0.25, 3.3, 2.1), 0.12, D if i % 2 else A, k=0.06)
                for yy in (y - 2.6, y + 2.6):
                    sc.sphere((s * 10.78, yy, 7.5), 0.17, S["metal"], k=0.02, sharp=1.0)
            sc.box((s * 5.2, -18.0, 8.2), (1.1, 0.6, 0.4), 0.1, D, k=0.06)                               # headlamp pods
            sc.box((s * 5.2, -18.62, 8.2), (0.8, 0.08, 0.2), 0.04, S["light"], k=0.02, mat="glow")
            sc.capsule((s * 4.0, -17.5, 5.6), (s * 4.0, -18.6, 5.6), 0.32, None, S["metal"], k=0.04)         # tow hooks
            sc.box((s * 5.5, -8.5, 10.5), (1.0, 2.6, 0.6), 0.12, D, k=0.06)                               # stowage bins
            sc.box((s * 5.5, -8.5, 11.12), (1.05, 0.12, 0.05), 0.02, S["metal"], k=0.01)
            sc.box((s * 5.4, 15.2, 12.2), (0.9, 0.9, 2.2), 0.15, D, k=0.08)                               # heat-sink stacks
            for z in (11.0, 12.0, 13.0):
                sc.box((s * 5.4, 15.2, z), (1.1, 1.1, 0.08), 0.03, S["metal"], k=0.02)
            sc.box((s * 5.4, 15.2, 14.45), (0.55, 0.55, 0.08), 0.03, S["accent"], k=0.02, mat="glow")
            sc.box((s * 5.6, 16.45, 9.0), (0.8, 0.1, 0.25), 0.04, "#ff3a1a", k=0.02, mat="glow")          # tail lights
        body_box(sc, (0, 12.0, 10.4), (4.2, 4.0, 0.6), 0.2, D, k=0.1)                                     # engine deck
        for y in np.linspace(9.0, 15.0, 6):
            sc.box((0, y, 11.05), (3.4, 0.15, 0.1), 0.03, S["metal"], k=0.02)                             # vent slats
        sc.box((-3.0, -12.4, 10.3), (2.0, 0.7, 0.45), 0.12, D, k=0.06)                                   # driver's periscopes
        for x in (-4.0, -3.0, -2.0):
            sc.box((x, -13.12, 10.4), (0.35, 0.06, 0.16), 0.03, S["glass"], k=0.02)
    else:
        body_box(sc, hull_c, (7.0, 15.6, 2.6), 0.3, S["body"], k=0.15,
                 noise=(0.04, 3, 0) if f == "rd" else None)
        body_box(sc, hull_c + (0, -14.4, 0.3), (6.8, 3.4, 0.3), 0.2, S["body"], slope=-0.55, k=0.15)
        for x in (-1, 1):
            body_box(sc, (x * 9.0, 0.3, 7.5), (2.3, 16.2, 0.2), 0.12, S["dark"], k=0.1)                # fenders
    top = hull_c[2] + 2.0  # turrets sink a little into the deck
    if f == "sq":  # stepped, wedge-fronted turret turned toward the gun: cupola, sensor mast, smoke racks, bustle
        A, D = S["body"], S["dark"]
        Z = np.array([0, 0, 1.0])
        d = aim(0.5)
        fw = unit((d[0], d[1], 0))
        lt = np.cross(Z, fw)                    # turret right
        bk = -fw
        tb = np.array([0, 1.5, top + 0.4])

        def L(x, y, z):  # turret-local point: x right, y back, z up
            return tb + lt * x + bk * y + Z * z

        ax = (lt, bk)
        sc.cylinder(L(0, 0.5, 0.3), Z, 4.4, 0.6, 0.2, D, k=0.1)                                           # ring
        sc.box(L(0, 1.4, 2.0), (4.8, 5.4, 1.5), 0.3, A, axes=ax, k=0.15)
        sc.box(L(0, -4.0, 2.0), (2.2, 2.2, 1.5), 0.2, A, axes=(unit(lt + bk), unit(bk - lt)), k=0.12)     # wedge core
        for s in (-1, 1):
            sc.box(L(s * 2.4, -5.0, 2.0), (3.15, 1.5, 0.45), 0.12, A,
                   axes=(unit(lt * s * 4.8 + bk * 4.0), Z), k=0.1)                                         # cheek plates
            sc.box(L(s * 4.86, 1.4, 2.9), (0.06, 4.6, 0.1), 0.03, S["trim"], axes=ax, k=0.02)
            smoke_rack(sc, L(s * 5.2, -1.2, 2.2), lt * s * 0.5 - bk * 0.7 + Z * 0.6, bk, 3, S)
        slab(sc, L(0, -6.6, 3.3), L(0, -1.6, 4.6), 3.4, 0.3, A, lat=lt, k=0.1)                            # roof rake
        sc.box(L(0.4, 2.6, 4.2), (3.6, 4.2, 0.8), 0.2, A, axes=ax, k=0.1)                                 # upper tier
        sc.box(L(0.4, 2.6, 5.05), (3.0, 3.6, 0.1), 0.05, D, axes=ax, k=0.03)
        cu = L(2.0, 3.4, 5.6)
        sc.cylinder(cu, Z, 1.4, 0.7, 0.15, D, k=0.08)                                                     # cupola
        sc.cylinder(cu + Z * 0.8, Z, 1.15, 0.15, 0.08, A, k=0.04)
        for a in np.linspace(-np.pi * 0.75, np.pi * 0.75, 5):
            rr = -bk * np.cos(a) + lt * np.sin(a)
            sc.box(cu + rr * 1.38 + Z * 0.2, (0.38, 0.08, 0.2), 0.03, S["glass"], axes=(np.cross(Z, rr), rr),
                   k=0.02)
        sc.capsule(L(-2.6, 4.6, 4.8), L(-2.6, 4.6, 10.6), 0.3, 0.25, S["metal"], k=0.05)                  # sensor mast
        sc.box(L(-2.6, 4.3, 11.2), (1.3, 0.8, 0.75), 0.15, D, axes=ax, k=0.06)
        eye = L(-2.6, 3.42, 11.2)
        sc.box(eye, (0.85, 0.08, 0.35), 0.04, S["light"], axes=ax, k=0.02, mat="glow")
        sc.sphere(L(-2.6, 4.3, 12.05), 0.35, D, k=0.04)
        for x, h in ((3.8, 12.0), (-4.0, 8.5)):                                                            # antennas
            sc.cylinder(L(x, 6.2, 3.6), Z, 0.35, 0.25, 0.08, D, k=0.04)
            sc.capsule(L(x, 6.2, 3.7), L(x * 1.06, 6.7, h), 0.12, 0.05, S["metal"], k=0.03)
        sc.box(L(0, 8.0, 1.9), (4.2, 1.6, 1.1), 0.15, D, axes=ax, k=0.08)                                 # bustle
        sc.box(L(1.8, 8.0, 3.4), (1.4, 1.0, 0.5), 0.1, shade(D, 1.4), axes=ax, k=0.04)
        for x in (-4.1, 4.1):
            sc.capsule(L(x, 6.6, 3.15), L(x, 9.5, 3.15), 0.1, None, S["metal"], k=0.03)
            sc.capsule(L(x, 9.5, 3.15), L(x, 9.5, 1.4), 0.1, None, S["metal"], k=0.03)
        v = np.cross(d, Z)
        m = L(0, -7.2, 1.9)
        sc.box(m, (1.6, 1.1, 1.2), 0.25, D, axes=(v, d), k=0.1)                                          # mantlet
        for s_ in (-1, 1):  # twin rails with glowing coils
            sc.box(m + d * 6.0 + v * s_ * 0.6, (0.22, 6.0, 0.6), 0.1, S["metal"], axes=(v, d), k=0.04)
        for t in np.linspace(1.5, 10.5, 7):
            sc.box(m + d * t, (0.9, 0.18, 0.75), 0.05, D, axes=(v, d), k=0.03)
            sc.box(m + d * t + (0, 0, 0.78), (0.4, 0.1, 0.06), 0.02, S["accent"], axes=(v, d), k=0.02, mat="glow")
        sc.box(m + d * 12.2, (1.1, 0.5, 0.9), 0.12, D, axes=(v, d), k=0.04)                              # muzzle block
        sc.capsule(L(1.2, -6.8, 1.4), L(1.2, -6.8, 1.4) + d * 3.4, 0.2, None, S["metal"], k=0.03)         # coax
        head = eye
    else:  # raider: an oil-tank turret welded onto a dozer-ish hull
        plate(sc, hull_c + (3.5, -16.0, -0.4), (2.8, 1.6), (0.2, -1, 0.3), S["trim"], rivets=S["dark"])
        plate(sc, hull_c + (-3.0, -16.1, 0.6), (3.0, 1.5), (-0.1, -1, 0.4), shade(S["body"], 1.2), rivets=S["dark"])
        sc.box((0, -20.2, 3.0), (8.0, 0.5, 2.6), 0.2, S["dark"], axes=(X, unit((0, 1, -0.35))), k=0.1)    # dozer ram
        spike_row(sc, (-7, -20.8, 3.2), (7, -20.8, 3.2), 7, (0, -1, 0.1), S["metal"], 2.0)
        for x in (-6, 6):
            sc.capsule((x, -20.0, 3.0), (x * 0.9, -14.5, 6.6), 0.5, 0.5, S["dark"], k=0.1)
        tc = np.array([0, 2.5, top + 2.6])
        sc.cylinder(tc, (0, 0, 1), 4.6, 2.4, 0.6, S["body"], k=0.2, noise=(0.05, 4, 0))
        sc.torus(tc + (0, 0, 1.0), (0, 0, 1), 4.65, 0.2, colour=S["dark"], k=0.04)
        sc.ellipsoid(tc + (0, 0, 2.3), (4.4, 4.4, 1.0), S["trim"], k=0.3)
        d = aim()
        sc.capsule(tc + d * 4.0, tc + d * 13.0, 0.75, 0.7, S["dark"], k=0.04)                             # pipe cannon
        sc.cylinder(tc + d * 13.0, d, 0.95, 0.4, 0.08, S["trim"], k=0.03)
        for t in (6.0, 9.5):
            sc.torus(tc + d * t, d, 0.82, 0.18, colour=S["trim"], k=0.03)
        spike_row(sc, tc + (-4.2, -1.8, 2.6), tc + (4.2, -1.8, 2.6), 5, (0, -0.4, 1), S["metal"], 1.6)
        for x in (-1, 1):  # exhaust stacks
            sc.capsule((x * 5.6, 13.5, top), (x * 5.9, 14.0, top + 6.0), 0.55, 0.5, S["dark"], k=0.05)
            sc.cylinder((x * 5.9, 14.0, top + 6.1), (0, 0, 1), 0.5, 0.12, 0.03, None, op="s", k=0.02)
        sc.box(tc + (0, -4.0, 0.6), (1.6, 0.6, 0.35), 0.1, S["dark"], k=0.03)                             # vision slit
        sc.box(tc + (0, -4.55, 0.6), (1.3, 0.1, 0.15), 0.03, S["accent"], k=0.02, mat="glow")
        jerrycan(sc, (6.0, 10.5, top + 1.5), "#5a6a3a")
        rust_patches(sc, hull_c + (0, 0, 2), 12, 26, 3)
        head = tc + (0, -4.55, 0.6)
    ground_cut(sc)
    return _beast_fig({"head": head})


# ---------------------------------------------------------------- jeep
def jeep(sc, f):
    S = STYLE[f]
    materials(sc, S)
    r, w = 3.0, 2.2
    WY = (-10.5, 9.5)
    for x in (-6.8, 6.8):
        for y in WY:
            tyre(sc, (x, y, wheel_z(r)), r, w, S, spokes=S["spokes"])
    running_gear(sc, 6.0, WY, wheel_z(r), 4.4, S)
    bc = np.array([0, 0, 5.4])
    if f == "lg":  # open staff car with sweeping mudguards and running boards, battered from the front line
        MUD, LEATHER, CANVAS = "#4a3a26", "#4e2f1a", "#8a7a5a"
        body_box(sc, bc, (5.4, 13.6, 1.6), 0.8, S["body"], k=0.2)
        body_box(sc, bc + (0, -9.5, 1.5), (4.0, 4.2, 1.0), 0.8, S["body"], k=0.3)                            # bonnet
        # footwells in front of each bench (the front one running on under the scuttle), so seated legs drop into
        # the car instead of sinking into a solid deck
        for c_, h_ in (((0, -3.85, 1.2), (4.5, 1.25, 1.4)), ((0, -5.9, 0.3), (4.0, 1.0, 0.5)),
                       ((0, 2.25, 1.2), (4.5, 1.35, 1.4))):
            sc.box(bc + c_, h_, 0.25, None, op="s", k=0.1)
        for y0, y1 in ((-6.7, -2.7), (1.0, 3.5)):                                                             # floor mats
            sc.box(bc + (0, (y0 + y1) / 2, -0.15), (4.3, (y1 - y0) / 2, 0.08), 0.05, S["tyre"], k=0.05)
        sc.box(bc + (0, -4.35, 1.9), (4.6, 0.28, 0.5), 0.1, S["dark"], k=0.05)                                 # scuttle dash
        sc.box(bc + (0, -9.5, 2.55), (0.18, 4.0, 0.1), 0.05, S["trim"], k=0.02)                                # bonnet hinge
        for x in (-1, 1):
            for y in np.linspace(-12.2, -7.4, 7):  # louvres down the bonnet sides
                sc.box(bc + (x * 4.02, y, 1.6), (0.1, 0.16, 0.6), 0.04, S["dark"], k=0.02)
        sc.box(bc + (0, -13.9, 1.4), (3.0, 0.25, 1.4), 0.2, S["trim"], k=0.05)                                 # brass grille
        for z in np.linspace(-0.8, 0.8, 5):
            sc.box(bc + (0, -14.15, 1.4 + z * 1.3), (2.7, 0.06, 0.08), 0.02, S["dark"], k=0.01)
        sc.cylinder(bc + (0, -13.4, 2.95), (0, 0, 1), 0.3, 0.2, 0.05, S["trim"], k=0.03)                      # radiator cap
        sc.sphere(bc + (0, -13.4, 3.4), 0.28, S["accent"], k=0.03, mat="glow")                                # warded mascot
        for s_ in (-1, 1):
            sc.box(bc + (s_ * 0.5, -13.3, 3.45), (0.45, 0.06, 0.16), 0.04, S["trim"], axes=((1, 0, s_ * 0.5), (0, 1, 0)),
                   k=0.02)
        for yb, sg in ((-14.7, -1), (14.1, 1)):  # bumper bars on brackets, the front one bent
            a_, b_ = bc + (-4.6, yb, -0.6), bc + (4.6, yb + (0.5 if sg < 0 else 0), -0.6)
            sc.capsule(a_, (a_ + b_) / 2 + (0, sg * 0.25, 0), 0.3, None, S["metal"], k=0.05)
            sc.capsule((a_ + b_) / 2 + (0, sg * 0.25, 0), b_, 0.3, None, S["metal"], k=0.05)
            for x in (-2.5, 2.5):
                sc.box(bc + (x, yb - sg * 0.6, -0.4), (0.15, 0.6, 0.15), 0.05, S["metal"], k=0.03)
        for x in (-1, 1):
            for y in WY:
                fender(sc, (x * 6.8, y, wheel_z(r)), r, w, S["dark"])
            sc.box((x * 6.2, -0.5, 3.8), (1.4, 6.8, 0.2), 0.1, S["dark"], k=0.1)                               # running board
            for y in np.linspace(-6.4, 5.4, 9):  # rubber treads on the boards
                sc.box((x * 6.2, y, 4.02), (1.2, 0.1, 0.05), 0.03, S["tyre"], k=0.01)
            lamp(sc, bc + (x * 3.6, -13.4, 2.9), (0, -1, 0), 0.6, S, S["trim"])
            sc.capsule(bc + (x * 3.6, -13.4, 2.4), bc + (x * 4.8, -12.6, 0.6), 0.12, None, S["trim"], k=0.02)  # lamp stay
            sc.box(bc + (x * 5.42, 0.8, 0.5), (0.05, 3.0, 1.0), 0.05, S["dark"], k=0.01)                       # door seam
            sc.capsule(bc + (x * 5.5, -1.4, 1.2), bc + (x * 5.5, -0.6, 1.2), 0.1, None, S["trim"], k=0.02)      # handle
        sc.box((6.2, -4.4, 4.9), (0.9, 1.0, 0.8), 0.15, S["metal"], k=0.05)                                   # tool box
        jerrycan(sc, (6.2, 2.6, 4.0), "#4f5a46")
        sc.capsule((-5.7, -3.0, 4.5), (-5.5, 4.0, 6.4), 0.42, 0.38, LEATHER, k=0.12)                         # rifle boot
        sc.capsule((-5.5, 4.0, 6.4), (-5.3, 5.6, 7.2), 0.25, 0.25, S["metal"], k=0.05)
        for y_ in (-1.6, 2.2):  # straps holding it to the door
            sc.box((-5.55, y_, 4.95 + (y_ + 3.0) * 0.27), (0.4, 0.14, 0.5), 0.05, "#2a1a10", k=0.06)
        sc.box(bc + (0, -4.6, 3.0), (4.6, 0.12, 1.6), 0.08, S["glass"], k=0.03)                                 # windscreen
        sc.box(bc + (0, -4.6, 4.65), (4.7, 0.2, 0.12), 0.05, S["trim"], k=0.03)
        for x in (-4.7, 4.7):
            sc.capsule(bc + (x, -4.6, 1.2), bc + (x, -4.6, 4.7), 0.16, None, S["trim"], k=0.02)                 # screen posts
        for p_ in ((-2.4, -4.75, 3.6), (-1.6, -4.75, 2.9), (-2.9, -4.75, 2.6)):  # a crack star in the glass
            sc.capsule(bc + (-2.2, -4.75, 3.0), bc + p_, 0.05, None, "#9aa8b0", k=0.01)
        lamp(sc, bc + (4.6, -4.9, 4.9), (0, -1, 0.1), 0.4, S, S["trim"])                                     # spotlight
        wn_ = unit((0, 0.75, 1))  # big wooden-rimmed wheel on a raked column, tipped toward the driver
        sc.torus(bc + (2.4, -3.0, 3.1), wn_, 1.35, 0.17, colour="#5a3a22", k=0.03)                           # wheel
        for a_ in (0.0, 2.1, 4.2):  # spokes
            sp_ = np.cos(a_) * np.array((1, 0, 0)) + np.sin(a_) * unit(np.cross(wn_, (1, 0, 0)))
            sc.capsule(bc + (2.4, -3.0, 3.1), bc + (2.4, -3.0, 3.1) + sp_ * 1.35, 0.1, None, S["metal"], k=0.03)
        sc.sphere(bc + (2.4, -3.0, 3.1), 0.3, S["trim"], k=0.03)                                              # boss
        sc.capsule(bc + (2.4, -3.0, 3.1), bc + (2.4, -4.25, 1.9), 0.14, None, S["metal"], k=0.03)            # column
        sc.capsule(bc + (0.2, -2.0, 1.6), bc + (0.4, -2.3, 2.9), 0.08, None, S["metal"], k=0.02)              # gear lever
        sc.sphere(bc + (0.4, -2.3, 3.0), 0.18, S["trim"], k=0.02)
        for y, z in ((-1.0, 1.9), (5.2, 2.0)):  # leather bench seats, buttoned
            sc.box(bc + (0, y, z), (4.6, 1.6, 0.5), 0.4, LEATHER, k=0.1)
            sc.box(bc + (0, y + 1.5, z + 1.2), (4.6, 0.4, 1.2), 0.35, LEATHER, k=0.1)
            for x in np.linspace(-3.6, 3.6, 7):
                sc.sphere(bc + (x, y + 1.08, z + 1.4), 0.1, "#2a1a10", k=0.02)
        sc.capsule(bc + (-4.6, 7.6, 3.0), bc + (4.6, 7.6, 3.0), 0.75, None, CANVAS, k=0.15, noise=(0.04, 6, 1))  # folded hood
        for x in (-3.0, 0.0, 3.0):
            sc.torus(bc + (x, 7.6, 3.0), (1, 0, 0), 0.8, 0.1, colour=LEATHER, k=0.03)
        sc.box(bc + (0, 11.2, 2.2), (3.4, 1.6, 0.8), 0.3, LEATHER, k=0.08)                                   # luggage
        sc.box(bc + (0, 11.2, 3.15), (2.4, 1.2, 0.5), 0.25, "#6a4a2a", k=0.08)
        for x in (-1.6, 1.6):
            sc.torus(bc + (x, 11.2, 2.6), (1, 0, 0), 1.25, 0.08, Rv=1.0, colour="#2a1a10", k=0.02)
        sc.capsule(bc + (-4.8, 10.0, 1.0), bc + (-4.8, 10.0, 8.0), 0.1, None, S["metal"], k=0.02)              # pennant pole
        sc.box(bc + (-4.8, 11.1, 7.2), (0.05, 1.1, 0.6), 0.03, S["mark"], k=0.02)
        sc.sphere(bc + (-4.8, 10.0, 8.1), 0.22, S["trim"], k=0.02)
        spare(sc, bc + (0, 14.6, 1.6), r, w, S)
        # battle damage: dents, bullet holes, chipped paint and mud thrown up the flanks
        dents(sc, [bc + (5.6, -6.0, 0.6), bc + (-5.6, 3.5, 0.2), bc + (-3.0, -13.9, 1.6), bc + (4.4, -9.5, 2.6)], 0.8)
        for p_ in ((5.5, 1.6, 0.9), (5.5, 2.3, 0.4), (5.5, 3.1, 1.0), (-5.5, -6.4, 0.7), (-5.5, -5.8, 1.1)):
            sc.sphere(bc + p_, 0.16, None, op="s", k=0.02)
        rust_patches(sc, bc, 10, 12, 5, zmin=4.0, size=0.7)
        rng_ = np.random.default_rng(7)
        with sc.detail(0.08):
            for _ in range(70):  # mud splashed up the lower body and the mudguards
                x = rng_.choice((-1, 1)) * 12.0
                q = sc.surface((x, rng_.uniform(-13, 13), rng_.uniform(3.2, 6.0)), (-np.sign(x), 0, 0), reach=10)
                if q is not None:
                    sc.ellipsoid(q, (0.1, rng_.uniform(0.3, 0.7), rng_.uniform(0.2, 0.45)), MUD, k=0.1)
        head = bc + (0, -13.4, 2.9)
    elif f == "sq":  # armoured scout buggy: angled armour tub, roll cage with a light bar, pintle gun, sensor kit
        A, D, M_, T = S["body"], S["dark"], S["metal"], S["trim"]
        body_box(sc, bc, (5.2, 13.4, 1.4), 0.4, A, k=0.15)
        body_box(sc, bc + (0, -10.8, 0.8), (5.0, 3.2, 0.6), 0.3, A, slope=-0.35, k=0.15)                     # glacis
        sc.box(bc + (0, -13.75, 0.0), (4.6, 0.3, 0.9), 0.2, D, k=0.06)                                         # nose plate
        for x in np.linspace(-3.6, 3.6, 7):  # intake grille
            sc.box(bc + (x, -14.0, 0.05), (0.18, 0.1, 0.6), 0.04, M_, k=0.02)
        sc.box(bc + (0, -13.6, 1.25), (3.0, 0.12, 0.16), 0.04, S["light"], k=0.02, mat="glow")                 # sensor bar
        for x in (-1, 1):  # bull bar
            sc.capsule(bc + (x * 4.0, -14.4, -1.2), bc + (x * 3.6, -14.6, 1.6), 0.28, None, M_, k=0.05)
        sc.capsule(bc + (-3.6, -14.6, 1.6), bc + (3.6, -14.6, 1.6), 0.28, None, M_, k=0.05)
        sc.capsule(bc + (-4.0, -14.4, -0.4), bc + (4.0, -14.4, -0.4), 0.28, None, M_, k=0.05)
        for x in (-1.5, 1.5):  # tow hooks
            sc.torus(bc + (x, -14.4, -0.85), (1, 0, 0), 0.35, 0.1, colour=M_, k=0.04)
        for x in (-1, 1):
            for y in WY:
                sc.box((x * 6.4, y, wheel_z(r) + r + 0.5), (1.7, r + 0.6, 0.18), 0.1, D, k=0.08)                # arches
                sc.box((x * 6.4, y - (r + 0.5), wheel_z(r) + r - 0.3), (1.7, 0.16, 0.8), 0.08, D, k=0.06)   # arch lips
                hub = np.array([x * 6.8, y, wheel_z(r)])  # suspension: a wishbone and a coil-over up into the body
                sc.capsule(hub - (x * 1.0, 0, 0), np.array([x * 4.6, y - 1.2, 4.6]), 0.22, None, M_, k=0.04)
                sc.capsule(hub - (x * 1.0, 0, 0), np.array([x * 4.6, y + 1.2, 4.6]), 0.22, None, M_, k=0.04)
                top_ = np.array([x * 4.8, y, 7.2])
                sc.capsule(hub - (x * 1.0, 0, -0.4), top_, 0.2, None, T, k=0.03)
                for t in np.linspace(0.25, 0.75, 4):
                    sc.torus(hub - (x * 1.0, 0, -0.4) + (top_ - hub + (x * 1.0, 0, -0.4)) * t,
                             unit(top_ - hub + (x * 1.0, 0, -0.4)), 0.38, 0.08, colour=S["light"] if t > 0.7 else M_,
                             k=0.02)
            sc.box((x * 5.2, 0, bc[2] + 0.6), (0.08, 10.0, 0.1), 0.03, T, k=0.02)
            sc.box((x * 3.6, -13.4, bc[2] + 0.4), (1.0, 0.15, 0.22), 0.04, S["light"], k=0.02, mat="glow")
            lamp(sc, bc + (x * 2.4, -14.1, -0.6), (0, -1, 0), 0.35, S)                                          # fog lamps
            sc.box((x * 5.45, -1.6, bc[2] - 1.6), (0.5, 2.2, 0.16), 0.06, M_, k=0.03)                           # side step
            for y_ in (-3.2, 0.0):  # step brackets up into the tub
                sc.box((x * 5.1, y_, bc[2] - 1.2), (0.2, 0.18, 0.5), 0.04, M_, k=0.04)
            for y in (-6.0, -1.6, 2.8, 7.2):  # armour panel seams and bolts
                sc.box((x * 5.22, y, bc[2]), (0.05, 0.06, 1.2), 0.02, D, k=0.01)
                for z in (-0.9, 0.9):
                    sc.sphere((x * 5.25, y + 0.45, bc[2] + z), 0.13, M_, k=0.02)
            sc.box((x * 5.25, 4.6, bc[2] - 0.2), (0.08, 1.1, 0.7), 0.05, D, k=0.02)                            # vent
            for z in (-0.4, 0.0, 0.4):
                sc.box((x * 5.32, 4.6, bc[2] - 0.2 + z), (0.05, 0.95, 0.07), 0.02, M_, k=0.01)
            sc.box((x * 4.6, 13.45, bc[2] + 0.4), (0.55, 0.1, 0.25), 0.04, "#ff3a1a", k=0.02, mat="glow")     # tail
        cage = [(-4.4, -3.6), (4.4, -3.6), (4.4, 5.0), (-4.4, 5.0)]
        for x, y in cage:
            sc.capsule(bc + (x, y, 1.2), bc + (x * 0.85, y, 7.0), 0.28, 0.28, M_, k=0.05)
        for (x0, y0), (x1, y1) in zip(cage, cage[1:] + cage[:1]):
            sc.capsule(bc + (x0 * 0.85, y0, 7.0), bc + (x1 * 0.85, y1, 7.0), 0.28, 0.28, M_, k=0.05)
        sc.capsule(bc + (-4.4, -3.6, 1.2), bc + (3.74, 5.0, 7.0), 0.22, None, M_, k=0.05)                     # X brace
        sc.box(bc + (0, -3.9, 7.35), (3.2, 0.35, 0.3), 0.1, D, k=0.04)                                         # light bar
        for x in np.linspace(-2.6, 2.6, 5):
            sc.sphere(bc + (x, -4.25, 7.35), 0.24, S["light"], k=0.02, mat="glow")
        sc.box(bc + (0, -3.6, 4.2), (4.2, 0.1, 2.0), 0.05, S["glass"], k=0.02)
        sc.box(bc + (0, -3.75, 6.25), (4.2, 0.12, 0.12), 0.03, T, k=0.02)                                     # screen frame
        for x, h_ in ((-3.7, 13.0), (3.4, 10.5)):  # whip antennas off the cage, glowing tips
            sc.cylinder(bc + (x, 5.0, 7.4), (0, 0, 1), 0.22, 0.25, 0.05, D, k=0.03)
            sc.capsule(bc + (x, 5.0, 7.6), bc + (x - 0.3, 6.4, h_), 0.09, 0.05, M_, k=0.02)
            sc.sphere(bc + (x - 0.3, 6.4, h_), 0.18, S["light"], k=0.02, mat="glow")
        sc.torus(bc + (2.3, -2.4, 3.4), unit((0, -0.7, 1)), 0.9, 0.14, colour=D, k=0.03)                    # yoke
        sc.capsule(bc + (2.3, -2.4, 3.4), bc + (2.3, -3.6, 1.0), 0.14, None, M_, k=0.03)
        for a_ in (0.0, np.pi):  # yoke grips joined across the hub
            sp_ = np.cos(a_) * np.array((1, 0, 0)) + np.sin(a_) * unit(np.cross(unit((0, -0.7, 1)), (1, 0, 0)))
            sc.capsule(bc + (2.3, -2.4, 3.4), bc + (2.3, -2.4, 3.4) + sp_ * 0.9, 0.1, None, M_, k=0.03)
        sc.box(bc + (0, -3.2, 2.4), (1.2, 0.3, 0.6), 0.1, D, axes=((1, 0, 0), unit((0, 0.6, 1))), k=0.03)   # console
        sc.box(bc + (0, -3.5, 2.5), (0.9, 0.05, 0.4), 0.03, S["light"], axes=((1, 0, 0), unit((0, 0.6, 1))), k=0.02,
               mat="glow")
        g = bc + (0, 5.0, 7.3)
        sc.cylinder(g, (0, 0, 1), 0.6, 0.4, 0.1, D, k=0.05)
        d = aim(0.6, 0.08)
        v = np.cross(d, (0, 0, 1))
        sc.box(g + (0, 0, 0.9) + d * 1.0, (0.55, 2.0, 0.55), 0.15, M_, axes=(v, d), k=0.05)
        for s_ in (-1, 1):  # twin barrels with shrouds
            sc.capsule(g + (0, 0, 0.9) + d * 2.8 + v * s_ * 0.25, g + (0, 0, 0.9) + d * 6.4 + v * s_ * 0.25, 0.18,
                       None, M_, k=0.03)
            sc.cylinder(g + (0, 0, 0.9) + d * 3.4 + v * s_ * 0.25, d, 0.3, 0.6, 0.05, D, k=0.03)
            sc.cylinder(g + (0, 0, 0.9) + d * 6.4 + v * s_ * 0.25, d, 0.26, 0.2, 0.05, M_, k=0.03)
        sc.box(g + (0, 0, 1.2) + d * 0.2 - v * 0.8, (0.3, 0.7, 0.6), 0.1, D, axes=(v, d), k=0.03)
        sc.box(g + (0, 0, 1.3) + d * 2.2, (1.4, 0.12, 0.9), 0.08, A, axes=(v, d), k=0.04)                     # gun shield
        sc.box(g + (0, 0, 1.0) + v * 1.0, (0.45, 0.6, 0.45), 0.08, D, axes=(v, d), k=0.03)                    # ammo box
        sc.chain([g + (0, 0, 1.2) + v * 0.8 + d * 0.3, g + (0, 0, 1.3) + v * 0.45 + d * 0.9], [0.14, 0.14], T, k=0.04)
        sc.sphere(g + (0, 0, 1.75) + d * 0.6, 0.18, S["light"], k=0.02, mat="glow")                         # sight
        for y in (-1.0, 3.0):  # bucket seats with harness straps
            sc.box(bc + (-1.9, y, 1.8), (1.5, 1.2, 0.5), 0.3, "#1a1d24", k=0.1)
            sc.box(bc + (1.9, y, 1.8), (1.5, 1.2, 0.5), 0.3, "#1a1d24", k=0.1)
            for x in (-1.9, 1.9):
                sc.box(bc + (x, y + 1.1, 3.0), (1.4, 0.3, 1.3), 0.25, "#1a1d24", k=0.08)
                sc.box(bc + (x, y + 0.75, 3.0), (0.16, 0.05, 1.2), 0.03, T, k=0.01)
        sc.box(bc + (0, 13.6, 1.2), (4.0, 0.8, 1.2), 0.3, D, k=0.08)                                           # battery pack
        for x in np.linspace(-3.0, 3.0, 7):
            sc.box(bc + (x, 14.45, 1.2), (0.16, 0.08, 0.8), 0.03, M_, k=0.01)
        sc.box(bc + (2.6, 14.45, 2.0), (0.6, 0.06, 0.18), 0.03, S["light"], k=0.02, mat="glow")
        for x in (-3.6, 3.6):
            sc.chain([bc + (x, 13.2, 2.4), bc + (x * 0.9, 11.0, 2.6), bc + (x * 0.7, 9.0, 1.6)], [0.16] * 3,
                     "#1a1b1e", k=0.05)                                                                          # power leads
        sc.box(bc + (0, 9.6, 2.0), (3.6, 2.2, 0.12), 0.05, M_, k=0.03)                                         # cargo rack
        for x in (-3.6, 3.6):
            for y in (7.6, 11.6):
                sc.capsule(bc + (x, y, 1.4), bc + (x, y, 3.0), 0.12, None, M_, k=0.02)
        sc.box(bc + (-1.6, 9.4, 2.8), (1.5, 1.1, 0.7), 0.15, A, k=0.05)                                       # cargo cases
        sc.box(bc + (1.8, 10.0, 2.6), (1.1, 1.4, 0.5), 0.15, D, k=0.05)
        sc.box(bc + (1.8, 10.0, 3.12), (0.6, 0.06, 0.03), 0.02, T, k=0.01)
        spare(sc, (0, 14.9, 7.6), 2.2, 1.5, S)                                                                  # spare
        head = bc + (3.8, -14.0, 0.9)
    else:  # raider dune buggy: exposed frame, spikes, harpoon gun
        sc.box(bc + (0, 0, -0.6), (4.6, 12.6, 0.6), 0.3, S["dark"], k=0.1)                                     # floor pan
        body_box(sc, bc + (0, -9.0, 0.6), (4.2, 4.0, 1.0), 0.4, S["body"], slope=-0.25, k=0.15,
                 noise=(0.05, 4, 0))
        sc.box(bc + (0, 10.6, 1.2), (3.2, 2.2, 1.6), 0.4, S["trim"], k=0.1)                                     # engine
        for x in (-1, 1):
            sc.capsule(bc + (x * 1.6, 12.4, 2.4), bc + (x * 2.2, 15.0, 5.6), 0.35, 0.3, "#c9ccd1", k=0.05)     # pipes
        cage = [(-4.0, -4.6), (4.0, -4.6), (4.0, 7.0), (-4.0, 7.0)]
        for x, y in cage:
            sc.capsule(bc + (x, y, -0.5), bc + (x * 0.8, y + (1.6 if y < 0 else 0), 6.6), 0.3, 0.3, S["metal"], k=0.05)
        for (x0, y0), (x1, y1) in zip(cage, cage[1:] + cage[:1]):
            sc.capsule(bc + (x0 * 0.8, y0 + (1.6 if y0 < 0 else 0), 6.6), bc + (x1 * 0.8, y1 + (1.6 if y1 < 0 else 0), 6.6),
                       0.3, 0.3, S["metal"], k=0.05)
        for x in (-1, 1):
            for y in WY:
                spike_row(sc, (x * 8.0, y - 0.6, wheel_z(r)), (x * 8.0, y + 0.6, wheel_z(r)), 2, (x, 0, 0), S["metal"],
                          1.2, 0.25)  # hub spikes
        spike_row(sc, bc + (-4, -13.2, 0.6), bc + (4, -13.2, 0.6), 5, (0, -1, 0.2), S["metal"], 1.6)
        for y in (-1.2, 3.0):
            sc.box(bc + (0, y, 0.2), (1.4, 1.2, 0.4), 0.3, "#4a3022", k=0.1)
        g = bc + (0, 3.0, 7.2)  # harpoon gun on a post
        sc.capsule(bc + (0, 3.0, -0.4), g, 0.3, 0.3, S["metal"], k=0.05)
        d = aim(0.5, 0.12)
        v = np.cross(d, (0, 0, 1))
        sc.box(g, (0.6, 1.6, 0.5), 0.2, S["dark"], axes=(v, d), k=0.05)
        sc.capsule(g + d * 1.0, g + d * 5.0, 0.12, None, S["metal"], k=0.02)
        sc.octa(g + d * 5.4, 0.45, 2.0, S["metal"], k=0.03)
        for s_ in (-1, 1):
            sc.chain([g + d * 1.2, g + d * 0.4 + v * s_ * 2.0, g - d * 0.6 + v * s_ * 2.6], [0.15, 0.12, 0.08],
                     "#6a4a2e", k=0.04)
        lamp(sc, bc + (-3.2, -3.4, 6.6), (0, -1, 0), 0.5, S)
        lamp(sc, bc + (3.2, -3.4, 6.6), (0, -1, 0), 0.5, S)
        rust_patches(sc, bc, 10, 14, 4)
        head = bc + (0, -9.0, 1.8)
    ground_cut(sc)
    return _beast_fig({"head": head})


# ---------------------------------------------------------------- APC
def _lg_apc_kit(sc, S):
    """The Legion armoured lorry's detail: running boards with jerrycans and a tool box, louvred radiator armour,
    bumper and tow hooks, wire-guarded lamps, cab doors with visored vision slits, pioneer tools and a spare wheel
    on the troop box, a roof rack with bedroll and kit, roof hatches, a whip aerial, a riveted turret ring with
    slits and a hatch, rear step, hinges, ports and tail lamps; on the front, a riveted frame round the nose plate,
    hinged louvred radiator doors with a hasp, split visors propped up over the vision slit, a starting crank, a
    wire-cutter post braced to the nose, a tow chain, a number plate and wing marker lamps; then mud, rust and dents."""
    A, D, M = S["body"], S["dark"], S["metal"]
    IRON, MUD, CANVAS, WOOD, JERRY = "#4a4640", "#4a3a26", "#8a7a5a", "#6e4524", "#4f5a46"
    Z = np.array([0, 0, 1.0])
    for s in (-1, 1):
        sc.box((s * 6.4, -0.5, 5.55), (1.2, 7.7, 0.15), 0.05, D, k=0.05)                                     # running board
        # cab door seams, handle, a vision slit under a hinged visor, riveted lower edge
        for y in (-12.6, -7.4):
            sc.box((s * 5.62, y, 7.4), (0.05, 0.06, 2.0), 0.02, D, k=0.01)
        sc.capsule((s * 5.68, -8.2, 7.6), (s * 5.68, -9.0, 7.6), 0.1, None, M, k=0.02)
        slit(sc, (s * 5.62, -10.0, 9.3), (s, 0, 0), 0.9, S)
        sc.box((s * 5.68, -10.0, 9.8), (0.08, 1.05, 0.3), 0.04, A, k=0.03)
        sc.capsule((s * 5.66, -11.0, 10.05), (s * 5.66, -9.0, 10.05), 0.08, None, M, k=0.02)
        rivet_line(sc, (s * 5.65, -15.2, 5.4), (s * 5.65, -3.2, 5.4), 9, IRON)
        # lamp guards
        lc = np.array([s * 4.0, -16.3, 8.2])
        for dx in (-0.3, 0.3):
            sc.capsule(lc + (dx, -0.66, -0.7), lc + (dx, -0.66, 0.7), 0.07, None, M, k=0.02)
        sc.capsule(lc + (-0.75, -0.66, 0), lc + (0.75, -0.66, 0), 0.07, None, M, k=0.02)
        sc.torus((s * 2.6, -19.75, 5.0), X, 0.42, 0.12, colour=IRON, k=0.03)                                  # tow hooks
        sc.box((s * 5.4, 15.45, 8.0), (0.5, 0.1, 0.25), 0.04, "#ff3a1a", k=0.02, mat="glow")                  # tail lamps
        for z in (8.6, 11.0, 13.4):  # rear door hinges, a pistol port in each door
            sc.box((s * 3.0, 15.65, z), (0.18, 0.12, 0.35), 0.03, IRON, k=0.02)
        sc.cylinder((s * 1.5, 15.65, 12.0), (0, 1, 0), 0.32, 0.1, 0.04, D, k=0.02)
        sc.capsule((s * 0.4, 15.75, 10.2), (s * 0.4, 15.75, 11.4), 0.09, None, M, k=0.02)                    # handles
        sc.cylinder((s * 2.8, 12.0, 15.25), Z, 1.1, 0.12, 0.05, D, k=0.04)                                    # roof hatches
        sc.capsule((s * 2.8 - 0.9, 12.9, 15.4), (s * 2.8 + 0.9, 12.9, 15.4), 0.08, None, M, k=0.02)
    # louvred armour over the radiator below the nose, bumper across the chassis horns
    for z in np.linspace(5.5, 6.9, 5):
        sc.box((0, -16.1, z), (3.4, 0.12, 0.08), 0.03, D, axes=(X, unit((0, 1, 0.5))), k=0.02)
    sc.capsule((-6.0, -19.3, 5.2), (6.0, -19.3, 5.2), 0.4, None, M, k=0.05)
    # right board: two jerrycans; left board: a tool box
    for y in (-6.4, -4.0):
        jerrycan(sc, (6.9, y, 7.1), JERRY)
    sc.box((6.9, -5.2, 6.3), (0.08, 2.4, 0.08), 0.02, IRON, k=0.01)
    sc.box((-6.6, -5.5, 6.2), (0.9, 1.4, 0.6), 0.1, D, k=0.04)
    sc.capsule((-6.6, -6.2, 7.0), (-6.6, -4.8, 7.0), 0.1, None, M, k=0.02)
    # pioneer tools clamped to the left of the troop box, a spare wheel on the right
    sc.capsule((-6.75, 1.0, 9.0), (-6.75, 8.0, 9.0), 0.17, None, WOOD, k=0.03)
    sc.box((-6.75, 0.0, 9.0), (0.07, 0.9, 0.6), 0.04, M, k=0.03)
    sc.capsule((-6.75, 2.5, 10.6), (-6.75, 9.5, 10.6), 0.17, None, WOOD, k=0.03)
    sc.capsule((-6.75, 9.5, 9.5), (-6.75, 9.5, 11.7), 0.22, 0.08, M, k=0.03)
    for y in (3.0, 7.0):
        sc.box((-6.55, y, 9.8), (0.2, 0.12, 1.1), 0.03, D, k=0.02)
    spare(sc, (6.85, 4.0, 9.6), 2.2, 1.0, S, n=(1, 0, 0))
    # roof rack at the front of the troop box: rails, a rolled bedroll, kit bags; whip aerial at the back
    sc.chain([(-5.2, -2.6, 15.28), (-5.2, 1.2, 15.28), (5.2, 1.2, 15.28), (5.2, -2.6, 15.28)], [0.1] * 4, M, k=0.03)
    sc.capsule((-4.4, -1.4, 15.85), (4.4, -1.4, 15.85), 0.7, None, CANVAS, k=0.1, noise=(0.04, 6, 1))
    for x in (-2.8, 2.8):
        sc.torus((x, -1.4, 15.85), X, 0.75, 0.08, colour="#2a1a10", k=0.02)
    for x, c_ in ((-3.4, "#5a5440"), (3.2, CANVAS)):
        sc.ellipsoid((x, 0.6, 15.75), (1.1, 0.7, 0.6), c_, k=0.15, noise=(0.04, 5, 1))
    sc.cylinder((-5.2, 14.2, 15.3), Z, 0.3, 0.2, 0.06, D, k=0.03)
    sc.capsule((-5.2, 14.2, 15.4), (-5.6, 15.4, 24.0), 0.1, 0.05, M, k=0.02)
    # turret: riveted ring, vision slits, a hatch on the dome
    tc = np.array([0, 5.0, 16.0])
    for a in np.linspace(0, 2 * np.pi, 16, endpoint=False):
        sc.sphere(tc + np.array([np.cos(a), np.sin(a), 0]) * 2.42 - Z * 0.65, 0.14, IRON, k=0.02, sharp=1.0)
    for a in (2.4, 3.6, 5.2):
        o = np.array([np.cos(a), np.sin(a), 0])
        slit(sc, tc + o * 2.4 + Z * 0.45, o, 0.5, S)
    sc.cylinder(tc + Z * 2.15, Z, 1.0, 0.1, 0.05, D, k=0.04)
    sc.capsule(tc + (-0.8, 0.9, 2.25), tc + (0.8, 0.9, 2.25), 0.08, None, M, k=0.02)
    # rear step and tow hitch
    sc.box((0, 15.8, 5.9), (3.0, 0.7, 0.2), 0.05, M, k=0.03)
    sc.capsule((0, 15.0, 5.0), (0, 17.0, 5.0), 0.3, None, M, k=0.04)
    sc.torus((0, 17.3, 5.0), Z, 0.45, 0.12, colour=IRON, k=0.03)
    # the front, face by face: probed onto the nose so each piece sits on the real plate
    def front(x, z):
        q = sc.surface((x, -24.0, z), (0, 1, 0), reach=10)
        return None if q is None else q
    for s in (-1, 1):  # a riveted armour frame round the nose plate
        for z in np.linspace(6.9, 10.4, 5):
            q = front(s * 5.0, z)
            if q is not None:
                sc.sphere(q, 0.15, IRON, k=0.02, sharp=1.0)
    for x in np.linspace(-4.4, 4.4, 9):
        q = front(x, 10.5)
        if q is not None:
            sc.sphere(q, 0.15, IRON, k=0.02, sharp=1.0)
    # armoured radiator doors: two hinged leaves of vertical louvres between the lamps, a centre seam and a hasp
    for s in (-1, 1):
        q0 = front(s * 1.45, 7.9)
        if q0 is None:
            continue
        sc.box(q0 + (0, -0.1, 0), (1.25, 0.12, 1.05), 0.06, D, k=0.03)
        for x in np.linspace(0.45, 2.45, 6):
            q = front(s * x, 7.9)
            if q is not None:
                sc.box(q + (0, -0.06, 0), (0.07, 0.14, 0.9), 0.03, D, k=0.01)   # q is on the door leaf
        for z in (7.2, 8.6):  # strap hinges on the outer edge
            q = front(s * 2.6, z)
            if q is not None:
                sc.box(q + (-s * 0.25, -0.05, 0), (0.55, 0.1, 0.13), 0.03, IRON, k=0.01)
                sc.capsule(q + (0, -0.12, -0.2), q + (0, -0.12, 0.2), 0.12, None, IRON, k=0.01)
    q = front(0.0, 7.9)
    if q is not None:
        sc.box(q + (0, -0.12, 0), (0.08, 0.14, 1.1), 0.02, IRON, k=0.01)                         # centre seam
        sc.box(q + (0, -0.3, 0.1), (0.3, 0.1, 0.18), 0.03, M, k=0.01)                            # hasp
    # the vision slit gets split visors: two hinged flaps propped half open on struts
    for s in (-1, 1):
        q = front(s * 1.3, 10.0)
        if q is not None:
            pin = q + (0, -0.08, 0.42)
            sc.capsule(pin - X * 1.1, pin + X * 1.1, 0.13, None, IRON, k=0.02)                      # hinge pin
            e = unit((0, -1, 0.3))                       # the flap swung up and out like a sun visor
            sc.box(pin + e * 0.42, (1.15, 0.42, 0.08), 0.04, A, axes=(X, e), k=0.03)
            sc.capsule(q + (s * 0.9, -0.05, -0.1), pin + e * 0.7 + X * s * 0.9, 0.1, None, M, k=0.02)  # prop
    # starting crank through the bumper, a wire-cutter post bolted to it, a chain slung between the tow hooks
    sc.capsule((0, -17.0, 5.6), (0, -20.0, 5.6), 0.14, None, M, k=0.02)
    sc.capsule((0, -20.0, 5.6), (0.0, -20.0, 4.6), 0.12, None, M, k=0.02)
    sc.capsule((0, -20.0, 4.6), (0, -20.6, 4.6), 0.14, None, "#2a1a10", k=0.02)
    cut_b, cut_t = np.array([-1.2, -19.6, 5.5]), np.array([-1.2, -16.6, 13.2])
    cd = unit(cut_t - cut_b)
    sc.box((cut_b + cut_t) / 2, (0.12, 0.3, np.linalg.norm(cut_t - cut_b) / 2), 0.03, M,
           axes=(X, unit(np.cross(X, cd))), k=0.02)
    for t in np.linspace(0.25, 0.9, 7):                                                          # saw teeth
        p_ = cut_b + (cut_t - cut_b) * t + unit(np.cross(X, cd)) * 0.3
        sc.capsule(p_, p_ + unit(np.cross(X, cd)) * 0.35 - cd * 0.25, 0.08, 0.04, M, k=0.01)
    sc.box(cut_b + (0, 0.1, 0.4), (0.35, 0.2, 0.35), 0.04, IRON, k=0.02)                          # foot clamp
    q = front(-1.2, 10.4)
    if q is not None:
        sc.capsule(cut_b + cd * 5.8, q, 0.1, None, M, k=0.02)                                     # brace to the nose
    sag = [np.array([s * 2.6, -20.0, 4.6]) for s in (-1, 1)]
    links = [sag[0] + (sag[1] - sag[0]) * t + np.array([0, 0, -1.1 * 4 * t * (1 - t)]) for t in np.linspace(0, 1, 11)]
    for i, p_ in enumerate(links):
        nrm = X if i % 2 else np.array([0, 1.0, 0])
        sc.torus(p_, nrm, 0.24, 0.07, colour=IRON, k=0.01)
    # a blank number plate on the bumper, and convoy marker lamps on the wings
    sc.box((3.6, -19.75, 5.2), (1.0, 0.08, 0.42), 0.04, "#e8e4d8", k=0.02)
    for s in (-1, 1):
        sc.cylinder((s * 7.7, -12.6, wheel_z(3.4) + 4.2), Z, 0.32, 0.25, 0.05, M, k=0.03)
        sc.sphere((s * 7.7, -12.6, wheel_z(3.4) + 4.55), 0.26, "#d88a2a", k=0.02)
    # the cab roof (the top of the front part), probed so each piece sits on the plate: a louvred engine-deck
    # grille in two hinged leaves, a radiator filler cap, the driver's hatch with a periscope block ahead of it, a
    # mushroom ventilator, lifting eyes at the corners and a riveted seam round the edge
    def roof(x, y):
        q = sc.surface((x, y, 16.0), (0, 0, -1), reach=8)
        return np.array([x, y, 10.8]) if q is None else q
    for s in (-1, 1):
        g0 = roof(s * 1.85, -12.6)
        for y in np.linspace(-14.3, -10.9, 7):
            q = g0 + (0, y + 12.6, 0)
            sc.box(q + Z * 0.12, (1.45, 0.15, 0.13), 0.03, A, axes=(X, unit((0, 1, 0.5))), k=0.01, sharp=1.0)  # louvres
        sc.box(g0 + Z * 0.06, (1.65, 2.2, 0.08), 0.05, D, k=0.03, sharp=1.0)                           # grille leaf
        for y in (-14.2, -11.0):                                                                          # hinges
            q = roof(s * 3.6, y)
            sc.box(q + Z * 0.08 + X * s * 0.2, (0.45, 0.16, 0.08), 0.03, IRON, k=0.01)
        for y in (-15.7, -4.0):                                                                           # lifting eyes
            q = roof(s * 4.9, y)
            sc.torus(q + Z * 0.3, X, 0.3, 0.09, colour=IRON, k=0.02)
        rivet_line(sc, roof(s * 5.15, -15.6) + Z * 0.02, roof(s * 5.15, -3.9) + Z * 0.02, 10, IRON)
    sc.capsule(roof(0, -14.8) + Z * 0.2, roof(0, -10.4) + Z * 0.2, 0.12, None, IRON, k=0.02)              # centre hinge
    rivet_line(sc, roof(-4.6, -15.85) + Z * 0.02, roof(4.6, -15.85) + Z * 0.02, 9, IRON)
    q = roof(4.0, -15.0)
    sc.cylinder(q + Z * 0.15, Z, 0.42, 0.18, 0.05, M, k=0.02)                                             # filler cap
    sc.capsule(q + Z * 0.38 - X * 0.3, q + Z * 0.38 + X * 0.3, 0.08, None, M, k=0.01)
    q = roof(-2.6, -6.6)                                                                                  # driver's hatch
    sc.cylinder(q + Z * 0.1, Z, 1.25, 0.16, 0.06, D, k=0.04)
    sc.torus(q + Z * 0.18, Z, 1.25, 0.1, colour=IRON, k=0.02)
    sc.capsule(q + (-0.6, 0.35, 0.32), q + (0.6, 0.35, 0.32), 0.08, None, M, k=0.02)                      # handle
    sc.capsule(q + (-0.8, 1.3, 0.25), q + (0.8, 1.3, 0.25), 0.16, None, IRON, k=0.02)                     # hinge
    q = roof(-2.6, -8.6)                                                                                  # periscope
    sc.box(q + Z * 0.3, (0.8, 0.35, 0.3), 0.06, D, k=0.03)
    sc.box(q + Z * 0.38 + (0, -0.36, 0), (0.6, 0.05, 0.12), 0.02, S["glass"], k=0.01)
    q = roof(2.6, -6.4)                                                                                   # ventilator
    sc.cylinder(q + Z * 0.3, Z, 0.45, 0.35, 0.05, A, k=0.03)
    sc.ellipsoid(q + Z * 0.75, (0.8, 0.8, 0.35), A, k=0.06)
    sc.cylinder(q + Z * 0.55, Z, 0.5, 0.05, 0.02, D, k=0.01)
    # wear
    rust_patches(sc, (0, 0, 10.0), 14, 24, 41, zmin=6.0, size=0.8)
    dents(sc, [(-6.4, 9.0, 12.0), (5.6, -13.0, 9.6), (6.4, 12.4, 7.4)], r=0.55)
    rng_ = np.random.default_rng(17)
    with sc.detail(0.08):
        for _ in range(80):
            x = rng_.choice((-1, 1)) * 13.0
            q = sc.surface((x, rng_.uniform(-17, 15), rng_.uniform(0.6, 6.6)), (-np.sign(x), 0, 0), reach=6)
            if q is not None:
                sc.ellipsoid(q, (0.12, rng_.uniform(0.3, 0.7), rng_.uniform(0.2, 0.45)), MUD, k=0.1)


def apc(sc, f):
    S = STYLE[f]
    materials(sc, S)
    r, w = 3.4, 2.6
    WY = (-12.5, 0.0, 12.5) if f != "lg" else (-12.0, 11.0)
    for x in (-8.0, 8.0):
        for y in WY:
            tyre(sc, (x, y, wheel_z(r)), r, w, S, spokes=False)
    running_gear(sc, 7.0, WY, wheel_z(r), 5.6, S)
    hc = np.array([0, 0, 9.4])
    if f == "lg":  # armoured lorry: square riveted box body, slit windows, a small MG turret
        body_box(sc, (0, -9.0, 7.8), (5.6, 7.0, 3.0), 0.4, S["body"], k=0.15)                                  # cab
        body_box(sc, (0, -14.8, 8.6), (5.4, 1.6, 2.2), 0.3, S["body"], slope=-0.5, k=0.15)
        body_box(sc, (0, 6.0, 10.6), (6.4, 9.4, 4.6), 0.4, S["body"], k=0.15)                                  # troop box
        sc.box((0, -2.0, 5.2), (5.4, 17.0, 0.6), 0.2, S["dark"], k=0.1)                                        # chassis
        for x in (-1, 1):
            for y in WY:
                fender(sc, (x * 8.0, y, wheel_z(r)), r, w, S["dark"])
            for y in np.linspace(-1.5, 13.5, 6):
                rivet_line(sc, (x * 6.45, y, 6.6), (x * 6.45, y, 14.6), 5, "#4a4640")  # iron, like the tank's
            for y in (0.5, 5.5, 10.5):
                slit(sc, (x * 6.45, y, 13.0), (x, 0, 0), 1.2, S)
            lamp(sc, (x * 4.0, -16.3, 8.2), (0, -1, 0), 0.6, S, S["metal"])
        slit(sc, (0, -16.0, 10.0), (0, -1, 0.3), 2.6, S)
        _lg_apc_kit(sc, S)
        tc = np.array([0, 5.0, 16.0])
        sc.cylinder(tc, (0, 0, 1), 2.4, 1.0, 0.4, S["body"], k=0.15)
        sc.ellipsoid(tc + (0, 0, 1.0), (2.4, 2.4, 1.2), S["body"], k=0.3)
        d = aim()
        sc.capsule(tc + d * 2.0 + (0, 0, 0.3), tc + d * 6.5 + (0, 0, 0.3), 0.3, 0.28, S["metal"], k=0.03)
        sc.cylinder(tc + d * 2.6 + (0, 0, 0.3), d, 0.5, 0.8, 0.1, S["metal"], k=0.04)                         # water jacket
        sc.box((0, 15.5, 11.0), (3.0, 0.2, 3.2), 0.1, S["dark"], k=0.05)                                       # rear doors
        sc.box((0, 15.75, 11.0), (0.05, 0.1, 3.0), 0.02, S["metal"], k=0.02)
        sc.box((-4.4, 15.4, 14.0), (1.2, 0.08, 0.8), 0.04, S["mark"], k=0.02)
        head = tc + (0, 0, 2.0)
    elif f == "sq":  # angular six-wheeler: stepped hull, raked glacis, sloped side armour on fender shelves, RWS
        A, D = S["body"], S["dark"]
        Z = np.array([0, 0, 1.0])
        body_box(sc, (0, 0.5, 7.6), (6.4, 16.2, 2.6), 0.25, D, k=0.12)                                        # lower hull
        body_box(sc, (0, 1.0, 11.0), (6.8, 14.8, 2.4), 0.3, A, k=0.12)                                        # crew box
        sc.box((0, -15.6, 8.4), (6.8, 2.0, 1.8), 0.2, A, k=0.12)                                               # nose filler
        gn = slab(sc, (0, -19.6, 9.8), (0, -13.8, 13.4), 7.4, 0.35, A, k=0.12)                                # upper glacis
        slab(sc, (0, -19.6, 9.8), (0, -17.0, 5.2), 6.6, 0.35, D, k=0.12)                                       # lower nose
        body_box(sc, (0, 1.0, 13.6), (6.6, 14.6, 0.35), 0.15, A, k=0.1)                                       # roof
        body_box(sc, (0, 7.0, 14.3), (5.4, 7.6, 0.5), 0.2, D, k=0.08)                                         # raised rear roof
        for s in (-1, 1):
            sc.box((s * 8.2, 0.5, 8.4), (2.0, 17.0, 0.3), 0.12, D, k=0.1)                                      # fender shelf
            sc.box((s * 10.25, 0.5, 8.4), (0.07, 16.4, 0.12), 0.03, S["trim"], k=0.02)
            a, b = np.array((s * 9.8, 1.0, 8.6)), np.array((s * 6.8, 1.0, 13.2))
            n = slab(sc, a, b, 14.6, 0.3, A, lat=(0, s, 0), inset=1.4, k=0.1)                                  # sloped sides
            v = unit(b - a)
            for y in (-8.0, -2.0, 4.0, 10.0):                                                                  # vision blocks
                sc.box(a + v * 3.6 + n * 0.32 + (0, y - 1.0, 0), (0.8, 0.35, 0.1), 0.05, S["glass"],
                       axes=((0, 1, 0), v), k=0.02)
            for y in (-6.25, 6.25):                                                                            # skirts
                sc.box((s * 9.9, y, 6.9), (0.22, 2.4, 1.3), 0.1, A, k=0.06)
            for y in (-16.4, 16.4):                                                                            # mud flaps
                sc.box((s * 8.4, y, 6.8), (1.4, 0.15, 1.5), 0.05, "#1a1b1e", k=0.04)
            sc.box((s * 8.4, -14.6, 9.5), (1.3, 1.6, 0.85), 0.12, D, k=0.06)                                   # stowage
            sc.box((s * 8.4, 14.8, 9.5), (1.3, 1.6, 0.85), 0.12, D, k=0.06)
            for y in (-14.6, 14.8):
                sc.box((s * 8.4, y, 10.37), (1.35, 0.12, 0.05), 0.02, S["metal"], k=0.01)
            sc.box((s * 5.0, -18.3, 10.75), (1.2, 0.6, 0.4), 0.1, D, k=0.06)                                  # headlamp pods
            sc.box((s * 5.0, -18.92, 10.75), (0.85, 0.08, 0.2), 0.04, S["light"], k=0.02, mat="glow")
            sc.capsule((s * 4.0, -17.9, 6.4), (s * 4.0, -19.0, 6.4), 0.32, None, S["metal"], k=0.04)            # tow hooks
            smoke_rack(sc, (s * 5.4, -12.0, 13.9), (s * 0.5, -0.7, 0.6), (0, 1, 0), 3, S)
            sc.box((s * 5.6, 15.85, 12.2), (0.7, 0.1, 0.3), 0.04, "#ff3a1a", k=0.02, mat="glow")              # tail lights
            sc.cylinder((s * 4.8, 13.4, 14.9), Z, 0.35, 0.25, 0.08, D, k=0.04)                                 # antennas
            sc.capsule((s * 4.8, 13.4, 15.0), (s * 5.0, 14.0, 22.0 if s < 0 else 19.0), 0.12, 0.05, S["metal"],
                       k=0.03)
            sc.box((s * 2.6, 10.6, 14.88), (1.6, 1.8, 0.12), 0.06, A, k=0.04)                                  # roof hatches
        sc.box((-3.0, -13.9, 13.85), (1.8, 0.7, 0.45), 0.12, D, k=0.06)                                       # driver's periscopes
        for x in (-4.0, -3.0, -2.0):
            sc.box((x, -14.62, 13.95), (0.35, 0.06, 0.16), 0.03, S["glass"], k=0.02)
        cu = np.array([-3.4, -6.0, 14.6])
        sc.cylinder(cu, Z, 1.5, 0.9, 0.15, D, k=0.08)                                                          # cupola
        sc.cylinder(cu + Z * 1.0, Z, 1.2, 0.15, 0.08, A, k=0.04)
        for a_ in np.linspace(-np.pi * 0.8, np.pi * 0.8, 6):
            rr = np.array([np.sin(a_), -np.cos(a_), 0])
            sc.box(cu + rr * 1.48 + Z * 0.35, (0.4, 0.08, 0.2), 0.03, S["glass"], axes=(np.cross(Z, rr), rr), k=0.02)
        sc.box((0, 12.6, 15.2), (3.0, 1.2, 0.5), 0.12, shade(D, 1.4), k=0.05)                                 # roof stowage
        sc.box((0, 16.85, 9.6), (4.0, 0.25, 3.4), 0.15, D, k=0.05)                                            # ramp
        sc.capsule((-3.8, 17.1, 6.5), (3.8, 17.1, 6.5), 0.3, None, S["metal"], k=0.04)
        sc.box((-1.8, 17.12, 10.0), (1.1, 0.08, 2.0), 0.06, A, k=0.02)                                        # door
        sc.box((0, -16.0, 12.03) + gn * 0.3, (4.6, 0.08, 0.06), 0.02, S["trim"], axes=(X, unit((0, 5.8, 3.6))),
               k=0.02)
        rc = np.array([2.6, -2.0, 15.6])                                                                       # weapon station
        sc.cylinder(rc + (0, 0, -1.2), Z, 1.8, 0.5, 0.15, D, k=0.08)
        d = aim(0.55)
        fw = unit((d[0], d[1], 0))
        v = np.cross(d, Z)
        sc.box(rc, (1.3, 1.6, 0.8), 0.2, A, axes=(unit(v), fw), k=0.08)
        sc.box(rc + d * 1.8, (0.5, 1.2, 0.45), 0.1, S["metal"], axes=(unit(v), d), k=0.04)
        sc.capsule(rc + d * 1.6, rc + d * 7.5, 0.3, None, S["metal"], k=0.03)
        sc.cylinder(rc + d * 7.4, d, 0.42, 0.35, 0.06, S["metal"], k=0.03)
        sc.box(rc + v * 1.6, (0.45, 1.0, 0.6), 0.1, D, axes=(unit(v), fw), k=0.04)                             # ammo box
        eye = rc - v * 1.6 + Z * 0.5
        sc.box(eye, (0.45, 0.7, 0.5), 0.1, D, axes=(unit(v), fw), k=0.04)                                    # optics
        sc.sphere(eye + fw * 0.7, 0.28, S["light"], k=0.02, mat="glow")
        head = eye + fw * 0.7
    else:  # raider battle-truck: welded plates, cage windows, a ram and spikes
        body_box(sc, (0, -9.5, 8.0), (5.8, 6.0, 3.2), 0.3, S["body"], k=0.15, noise=(0.05, 4, 0))              # cab
        body_box(sc, (0, 6.0, 9.6), (6.6, 10.0, 3.8), 0.3, S["trim"], k=0.15, noise=(0.05, 4, 0))              # box
        sc.box((0, -2.0, 4.8), (5.4, 17.0, 0.6), 0.2, S["dark"], k=0.1)
        rng = np.random.default_rng(5)
        for x in (-1, 1):
            for i, y in enumerate(np.linspace(-1, 13, 4)):
                c = (x * 6.75, y + rng.uniform(-0.5, 0.5), 9.0 + rng.uniform(-1, 1.5))
                plate(sc, c, (1.7, 1.5), (x, 0, 0), (S["body"], shade(S["trim"], 1.2), "#5a6a3a", RUSTS[2])[i],
                      rivets=S["dark"], noise=(0.04, 4, i))
            for y in (-11.5, -8.0):  # cage over the cab windows
                sc.box((x * 5.85, y, 9.8), (0.1, 1.4, 1.0), 0.05, S["glass"], k=0.02)
            for z in (9.2, 10.4):
                sc.capsule((x * 6.0, -12.8, z), (x * 6.0, -6.8, z), 0.12, None, S["metal"], k=0.02)
            spike_row(sc, (x * 6.8, -2.0, 13.2), (x * 6.8, 14.0, 13.2), 6, (x, 0, 0.4), S["metal"], 1.4)
            lamp(sc, (x * 3.6, -15.6, 7.4), (0, -1, 0), 0.55, S)
        sc.box((0, -15.6, 8.6), (5.4, 0.4, 2.0), 0.3, S["dark"], k=0.1)                                        # grille plate
        for x in np.linspace(-4.5, 4.5, 7):
            sc.box((x, -15.95, 8.6), (0.2, 0.1, 1.6), 0.05, S["metal"], k=0.02)
        for x in np.linspace(-6, 6, 7):  # cowcatcher ram
            sc.capsule((x * 0.9, -16.0, 6.0), (x, -20.0, 1.2), 0.35, 0.3, S["dark"], k=0.05)
        sc.capsule((-6.5, -20.0, 1.2), (6.5, -20.0, 1.2), 0.45, 0.45, S["dark"], k=0.05)
        spike_row(sc, (-6, -20.2, 1.6), (6, -20.2, 1.6), 5, (0, -1, 0.2), S["metal"], 1.6)
        for x in (-1, 1):
            sc.capsule((x * 5.4, -5.0, 11.2), (x * 5.6, -4.6, 17.0), 0.5, 0.45, S["dark"], k=0.05)             # stacks
        sc.box((0, 6.0, 13.9), (5.6, 8.0, 0.5), 0.2, S["dark"], k=0.05)                                       # roof deck
        sc.cylinder((0, 9.0, 15.2), (0, 0, 1), 2.0, 0.9, 0.3, S["body"], k=0.1)                                # gun ring
        d = aim()
        sc.capsule((0, 9.0, 16.4) + d * 1.2, (0, 9.0, 16.4) + d * 6.5, 0.35, None, S["metal"], k=0.03)
        sc.box((0, 9.0, 16.6) + d * 1.4, (1.2, 0.15, 0.8), 0.05, S["trim"], axes=(np.cross(d, (0, 0, 1)), d), k=0.03)
        rust_patches(sc, (0, 0, 9), 14, 26, 6)
        head = np.array([0, -15.95, 8.6])
    ground_cut(sc)
    return _beast_fig({"head": head})


# ---------------------------------------------------------------- car (slightly worn)
def car(sc, f):
    S = STYLE[f]
    materials(sc, S)
    r, w = 2.7, 2.0
    WY = (-11.0, 10.5)
    for x in (-6.4, 6.4):
        for y in WY:
            tyre(sc, (x, y, wheel_z(r)), r, w, S, spokes=S["spokes"], hub="#c9ccd1" if f != "sq" else None)
    running_gear(sc, 5.6, WY, wheel_z(r), 4.2, S)
    paint = {"lg": "#2e3a4e", "sq": S["body"], "rd": "#7a2a1e"}[f]
    sc.material("satin", paint)
    if f == "lg":  # 1930s sedan: tall cabin, separate sweeping fenders, running boards, upright grille
        body_box(sc, (0, -1.0, 5.6), (4.6, 14.6, 1.8), 0.9, paint, k=0.2)
        body_box(sc, (0, 3.0, 9.6), (4.4, 6.6, 2.6), 1.2, paint, k=0.3)                                      # cabin
        body_box(sc, (0, -10.0, 7.0), (3.0, 5.0, 1.2), 1.0, paint, k=0.3)                                    # bonnet
        sc.box((0, -15.1, 6.8), (2.6, 0.3, 2.2), 0.4, "#c9ccd1", k=0.05)                                       # grille
        for x in np.linspace(-2.1, 2.1, 8):
            sc.box((x, -15.4, 6.8), (0.08, 0.06, 1.9), 0.02, S["dark"], k=0.01)
        for x in (-1, 1):
            for y in WY:
                fender(sc, (x * 6.4, y, wheel_z(r)), r, w, "#1a1a1e")
            sc.box((x * 5.6, -0.2, 3.9), (1.3, 6.6, 0.18), 0.1, "#1a1a1e", k=0.08)                             # running board
            lamp(sc, (x * 4.6, -13.6, 7.6), (0, -1, 0), 0.75, S, "#c9ccd1")
            for y, h in ((-0.6, 2.4), (5.2, 2.4)):
                sc.box((x * 4.42, y, 10.0), (0.1, h, 1.4), 0.2, S["glass"], k=0.03)                           # windows
        sc.box((0, -3.6, 10.1), (3.8, 0.1, 1.5), 0.2, S["glass"], k=0.03)
        sc.box((0, 9.7, 10.1), (3.0, 0.1, 1.2), 0.2, S["glass"], k=0.03)
        sc.box((0, -15.4, 3.8), (5.0, 0.4, 0.35), 0.2, "#c9ccd1", k=0.04)                                    # bumper
        spare(sc, (0, 14.2, 6.2), r, w, S)
        sc.sphere((0, -13.8, 8.4), 0.45, S["trim"], k=0.03)                                                     # mascot
        sc.capsule((-4.0, -3.8, 10.2), (-3.0, -3.75, 11.0), 0.04, None, "#101010", k=0.01)                      # windscreen crack
        dents(sc, [(5.0, 6.5, 6.2), (-4.6, -6.0, 5.4)], 0.8)
        head = np.array([0, -13.8, 8.4])
    elif f == "sq":  # armoured recon car: faceted crew cell, slit armour-glass screen, pintle gun, bull bar, stowage
        A, D = paint, S["dark"]
        Z = np.array([0, 0, 1.0])
        body_box(sc, (0, 0, 5.0), (5.0, 14.2, 1.6), 0.2, D, k=0.12)                                           # lower tub
        body_box(sc, (0, -10.4, 6.8), (4.8, 3.8, 0.5), 0.15, A, k=0.1)                                        # bonnet core
        hn = slab(sc, (0, -15.0, 7.0), (0, -6.6, 8.3), 4.9, 0.3, A, k=0.1)                                    # bonnet
        slab(sc, (0, -12.0, 7.46) + hn * 0.3, (0, -9.0, 7.93) + hn * 0.3, 2.0, 0.1, D, k=0.03)              # vent
        for x in (-1.3, 0.0, 1.3):
            slab(sc, (x, -11.8, 7.49) + hn * 0.42, (x, -9.2, 7.9) + hn * 0.42, 0.3, 0.07, S["metal"], k=0.02)
        body_box(sc, (0, 2.6, 8.6), (4.2, 5.6, 2.0), 0.2, A, k=0.1)                                           # crew cell
        wa, wb = np.array((0, -6.6, 8.0)), np.array((0, -3.0, 10.8))
        wn = slab(sc, wa, wb, 4.4, 0.3, A, inset=1.4, k=0.1)                                                   # screen plate
        wv = unit(wb - wa)
        for s in (-1, 1):
            sc.box((wa + wb) / 2 + wn * 0.33 + X * s * 2.0, (1.6, 0.65, 0.08), 0.06, S["glass"], axes=(X, wv),
                   k=0.02)                                                                                     # armour glass
            ca, cb = np.array((s * 5.0, 2.6, 6.7)), np.array((s * 4.0, 2.6, 10.8))
            cn = slab(sc, ca, cb, 5.6, 0.3, A, lat=(0, s, 0), inset=0.6, k=0.1)                               # cell sides
            for y in (0.0, 5.0):
                slit(sc, (s * 4.62, y, 9.4), cn, 1.1, S)
            for y in WY:                                                                                       # angular arches
                sc.box((s * 6.3, y, 6.9), (1.5, 3.3, 0.22), 0.08, A, k=0.08)
                for e in (-1, 1):
                    slab(sc, (s * 6.3, y + e * 3.3, 6.9), (s * 6.3, y + e * 4.5, 5.6), 1.5, 0.22, A, k=0.06)
            sc.box((s * 5.6, -0.3, 4.0), (0.6, 4.0, 0.15), 0.05, S["metal"], k=0.04)                           # step
            sc.box((s * 5.05, 0.0, 6.4), (0.06, 12.5, 0.1), 0.03, S["trim"], k=0.02)
            sc.box((s * 3.6, -14.4, 6.3), (0.9, 0.4, 0.5), 0.1, D, k=0.05)                                    # lamp pods
            sc.box((s * 3.6, -14.85, 6.3), (0.7, 0.08, 0.3), 0.04, S["light"], k=0.02, mat="glow")
            sc.box((s * 4.2, 14.25, 5.8), (0.6, 0.1, 0.25), 0.04, "#ff3a1a", k=0.02, mat="glow")
            smoke_rack(sc, (s * 3.3, -2.6, 11.0), (s * 0.4, -0.8, 0.45), X, 2, S)
            jerrycan(sc, (s * 3.3, 12.2, 8.7), shade(D, 1.5))
            for x in (s * 3.4, s * 1.2):                                                                       # bull bar
                sc.capsule((x, -16.0, 4.6), (x, -16.0, 7.2), 0.26, None, S["metal"], k=0.04)
            sc.capsule((s * 3.0, -16.0, 4.6), (s * 3.0, -14.0, 4.6), 0.3, None, S["metal"], k=0.04)
            sc.cylinder((s * 3.6, 7.4, 11.1), Z, 0.3, 0.2, 0.06, D, k=0.04)                                     # antennas
            sc.capsule((s * 3.6, 7.4, 11.2), (s * 3.8, 8.0, 19.0 if s < 0 else 15.5), 0.1, 0.05, S["metal"], k=0.03)
        sc.capsule((-4.4, -16.0, 4.6), (4.4, -16.0, 4.6), 0.3, None, S["metal"], k=0.04)
        sc.capsule((-3.4, -16.0, 7.2), (3.4, -16.0, 7.2), 0.26, None, S["metal"], k=0.04)
        sc.box((0, -14.3, 5.4), (2.0, 0.1, 0.7), 0.05, D, k=0.03)                                             # grille
        for x in np.linspace(-1.6, 1.6, 5):
            sc.box((x, -14.42, 5.4), (0.1, 0.06, 0.55), 0.02, S["metal"], k=0.01)
        body_box(sc, (0, 2.8, 10.85), (4.0, 5.2, 0.3), 0.12, D, k=0.06)                                      # roof
        body_box(sc, (0, 11.4, 6.9), (4.6, 2.8, 0.35), 0.1, D, k=0.06)                                       # cargo deck
        sc.box((0, 12.0, 8.2), (1.5, 1.3, 1.0), 0.12, shade(D, 1.3), k=0.04)                                  # crate
        sc.box((0, 12.0, 8.2), (1.55, 0.12, 1.05), 0.02, S["metal"], k=0.01)
        spare(sc, (0, 14.9, 6.6), 2.0, 1.4, S)
        rc = np.array([0, 5.0, 11.4])                                                                          # pintle mount
        sc.cylinder(rc, Z, 1.8, 0.35, 0.12, S["metal"], k=0.06)
        d = aim(0.5)
        fw = unit((d[0], d[1], 0))
        lt = np.cross(Z, fw)
        sc.capsule(rc, rc + Z * 1.8, 0.25, None, S["metal"], k=0.04)
        sc.box(rc + fw * 1.2 + Z * 1.25, (1.4, 0.12, 0.9), 0.06, A, axes=(lt, fw), k=0.04)                     # gun shield
        g = rc + Z * 1.9
        sc.box(g, (0.35, 0.9, 0.35), 0.08, D, axes=(lt, fw), k=0.04)
        sc.capsule(g - d * 0.6, g + d * 5.5, 0.22, None, S["metal"], k=0.03)
        sc.box(g + lt * 0.55 + fw * 0.1, (0.3, 0.5, 0.35), 0.05, shade(D, 1.5), axes=(lt, fw), k=0.03)         # ammo can
        dents(sc, [(5.2, -6.0, 5.2)], 0.8)
        sc.box((-5.02, 10.5, 5.0), (0.7, 1.0, 0.06), 0.03, "#5a5650", axes=((0.2, 0, 1), (0, 1, 0)), k=0.02)  # scuffed panel
        head = g + Z * 0.4
    else:  # raider muscle car: blower through the bonnet, side pipes, mismatched panel
        body_box(sc, (0, 0, 5.0), (5.4, 15.6, 1.8), 0.7, paint, k=0.2, noise=(0.03, 4, 0))
        body_box(sc, (0, 4.0, 8.2), (4.4, 5.6, 1.6), 0.8, paint, k=0.3)
        sc.box((0, -1.6, 8.3), (3.8, 0.1, 1.2), 0.2, S["glass"], axes=(X, unit((0, 1, 0.8))), k=0.03)
        for x in (-1, 1):
            sc.box((x * 4.45, 4.0, 8.4), (0.1, 3.8, 0.9), 0.2, S["glass"], k=0.03)
            sc.capsule((x * 5.4, -6.0, 3.6), (x * 5.4, 7.0, 3.6), 0.45, 0.45, "#c9ccd1", k=0.05)              # side pipes
            for y in WY:
                sc.box((x * 6.4, y, 5.6), (0.8, r + 0.3, 0.25), 0.1, paint, k=0.1)
            lamp(sc, (x * 3.8, -15.6, 5.2), (0, -1, 0), 0.5, S)
        sc.box((0, -9.0, 7.4), (1.6, 2.2, 1.2), 0.3, "#c9ccd1", k=0.05)                                       # blower
        sc.box((0, -9.0, 8.9), (1.2, 1.6, 0.4), 0.1, S["dark"], k=0.03)
        for y in (-10.0, -8.0):
            sc.cylinder((0, y, 9.6), (0, 0, 1), 0.55, 0.4, 0.05, "#c9ccd1", k=0.03)
        plate(sc, (-5.4, 7.0, 5.0), (2.4, 1.4), (-1, 0, 0), "#5a6a3a", rivets=S["dark"])                       # mismatched door
        sc.box((0, -16.0, 4.0), (5.4, 0.5, 0.5), 0.2, S["dark"], k=0.05)
        spike_row(sc, (-4.5, -16.4, 4.0), (4.5, -16.4, 4.0), 4, (0, -1, 0), S["metal"], 1.3)
        sc.box((0, 15.6, 6.6), (4.0, 0.6, 0.15), 0.05, S["dark"], k=0.03)                                      # spoiler
        for x in (-3, 3):
            sc.box((x, 15.6, 6.0), (0.15, 0.3, 0.6), 0.05, S["dark"], k=0.03)
        rust_patches(sc, (0, 0, 5), 10, 16, 8)
        head = np.array([0, -9.0, 9.6])
    ground_cut(sc)
    return _beast_fig({"head": head})


# ---------------------------------------------------------------- fuel tanker
def tanker(sc, f):
    S = STYLE[f]
    materials(sc, S)
    r, w = 3.2, 2.4
    for x in (-7.2, 7.2):
        for y in (-15.5, 8.5, 14.0):
            tyre(sc, (x, y, wheel_z(r)), r, w, S, spokes=S["spokes"])
    running_gear(sc, 6.2, (-15.5, 8.5, 14.0), wheel_z(r), 4.6, S)
    sc.box((0, -1.0, 4.6), (4.6, 19.5, 0.6), 0.2, S["dark"], k=0.1)                                            # chassis
    tank_c, tank_r = np.array([0, 6.0, 10.4]), 5.0
    tank_col = {"lg": "#8a7a52", "sq": "#c8ccd4", "rd": RUSTS[0]}[f]
    # the pale squad tank goes matte: satin on near-white mirrored the dark backdrop as black blotches
    sc.material("matte" if f == "sq" else "satin", tank_col)
    if f == "sq":
        half = np.array([tank_r, 10.5, tank_r * 0.85])
        sc.box(tank_c, half, tank_r * 0.7, tank_col, k=0.2)
        # a box's paint samples sit on its sharp faces, so the big rounded corners and end caps got none and took
        # their colour from the dark fittings nearby: black blotches. Paint the real skin, probed, before any
        # fittings exist (hits outside the tank's own bounds, e.g. the chassis, are skipped)
        lo, hi = tank_c - half - 0.1, tank_c + half + 0.1
        own = lambda q: bool(np.all(q >= lo) and np.all(q <= hi))
        for a in np.arange(0, 2 * np.pi, 0.07):
            d = np.array([np.cos(a), 0, np.sin(a)])
            for y in np.arange(-half[1], half[1] + 0.01, 0.35):
                q = sc.surface(tank_c + (0, y, 0) + d * 7.0, -d, reach=7.0, step=0.03)
                if q is not None and own(q):
                    sc.point(q + d * 0.02, tank_col)
        for s in (-1, 1):  # end caps
            d = np.array([0, s, 0.0])
            for x in np.arange(-half[0], half[0] + 0.01, 0.35):
                for z in np.arange(-half[2], half[2] + 0.01, 0.35):
                    q = sc.surface(tank_c + (x, s * (half[1] + 2.0), z), -d, reach=6.0, step=0.03)
                    if q is not None and own(q):
                        sc.point(q + d * 0.02, tank_col)
    else:
        sc.capsule(tank_c + (0, -9.0, 0), tank_c + (0, 9.0, 0), tank_r, tank_r, tank_col, k=0.2,
                   noise=(0.05, 3, 0) if f == "rd" else None)
    # the dark fittings on the big pale squad tank go in dense: on its broad smooth faces the mesh decimates to big
    # triangles, and a dark vertex there smears into a blotch across the silver
    with sc.dense(1.8 if f == "sq" else 1.0):
        _tanker_fittings(sc, f, S, tank_c, tank_r)
    # cab
    cab = np.array([0, -14.0, 8.4])
    return _tanker_cab(sc, f, S, r, w, tank_c, tank_r, cab)


def _tanker_fittings(sc, f, S, tank_c, tank_r):
    if f == "sq":  # bands probed round the squared-off tank, so they hug it instead of hovering over its flats
        for y in (-5.0, 5.0):
            pts = []
            for a in np.linspace(0, 2 * np.pi, 56, endpoint=False):
                d = np.array([np.cos(a), 0, np.sin(a)])
                q = sc.surface(tank_c + (0, y, 0) + d * 8.0, -d, reach=8.0, step=0.03)
                if q is not None:
                    pts.append(q + d * 0.08)
            if len(pts) > 8:
                pts.append(pts[0])
                sc.chain(pts, [0.2] * len(pts), S["dark"], k=0.04)
    else:
        for y in (-6.0, 0.0, 6.0):
            sc.torus(tank_c + (0, y, 0), (0, 1, 0), tank_r + 0.05, 0.2, colour=S["dark"], k=0.04)
    zt = tank_r * 0.85 if f == "sq" else tank_r  # the squad tank is a flattened box: its roof sits lower
    for y in (-4.0, 4.0):  # hatches and catwalk
        sc.cylinder(tank_c + (0, y, zt - 0.1), (0, 0, 1), 1.1, 0.35, 0.15, S["dark"], k=0.05)
    sc.box(tank_c + (0, 0, zt + 0.05), (0.9, 9.0, 0.15), 0.03, S["metal"], k=0.02)
    for x in (-0.9, 0.9):
        sc.capsule(tank_c + (x, -8.5, zt + 1.4), tank_c + (x, 8.5, zt + 1.4), 0.1, None, S["metal"], k=0.02)
        for y in (-8.5, 0, 8.5):
            sc.capsule(tank_c + (x, y, zt - 0.1), tank_c + (x, y, zt + 1.4), 0.09, None, S["metal"], k=0.02)
    for z in np.linspace(5.5, 14.5, 7):  # ladder at the back
        sc.capsule((-1.0, 16.6, z), (1.0, 16.6, z), 0.1, None, S["metal"], k=0.02)
    for x in (-1.0, 1.0):
        sc.capsule((x, 16.6, 5.0), (x, 16.2, 15.6), 0.12, None, S["metal"], k=0.02)
    # placards: a flame diamond on each side
    for x in (-1, 1):
        p = tank_c + (x * (tank_r + 0.05), 2.0, 0)
        sc.box(p, (0.08, 1.0, 1.0), 0.04, S["mark"], axes=((1, 0, 0), unit((0, 1, 1))), k=0.02)
        sc.box(p + (x * 0.06, 0, 0), (0.05, 0.6, 0.6), 0.03, "#ff7a1a", axes=((1, 0, 0), unit((0, 1, 1))), k=0.02)


def _lg_tanker_kit(sc, S, tank_c, tank_r, cab):
    """The Legion fuel bowser's detail, in line with its worn tank: an armoured radiator grille with a starting
    handle, bumper and tow shackles, wire-guarded lamps, bonnet louvres, riveted cab and tank bands, door steps and
    the regimental square, roof hatch and aerial, side lockers, jerrycans, a hose reel and valve, mud and rust.
    Iron fittings, no brass. Returns the grille centre."""
    A, D, M = S["body"], S["dark"], S["metal"]
    IRON, MUD, CANVAS, JERRY = "#4a4640", "#4a3a26", "#8a7a5a", "#4f5a46"
    Z = np.array([0, 0, 1.0])
    g = cab + (0, -7.9, -1.6)
    # armoured radiator: dark frame, upright iron bars, a starting handle through the bottom
    sc.box(g, (2.6, 0.25, 1.7), 0.15, D, k=0.04)
    for x in np.linspace(-2.1, 2.1, 9):
        sc.box(g + (x, -0.28, 0), (0.1, 0.1, 1.45), 0.03, M, k=0.02)
    rivet_line(sc, g + (-2.45, -0.3, 1.55), g + (2.45, -0.3, 1.55), 7, IRON)
    sc.capsule(g + (0, -0.2, -1.5), g + (0, -1.2, -1.5), 0.13, None, M, k=0.03)
    sc.capsule(g + (0, -1.2, -1.5), g + (0.7, -1.2, -1.9), 0.11, None, M, k=0.03)
    # bumper on brackets, tow shackles
    sc.capsule((-5.4, -22.7, 4.7), (5.4, -22.7, 4.7), 0.38, None, M, k=0.05)
    for s in (-1, 1):
        sc.box((s * 3.0, -21.6, 4.7), (0.3, 1.2, 0.3), 0.08, D, k=0.04)
        sc.torus((s * 2.2, -23.2, 4.6), X, 0.42, 0.12, colour=IRON, k=0.03)
        # headlamps in iron rims behind wire guards
        lc = cab + (s * 3.4, -7.4, -0.6)
        lamp(sc, lc, (0, -1, 0), 0.6, S, IRON)
        for dx in (-0.3, 0.3):
            sc.capsule(lc + (dx, -0.68, -0.7), lc + (dx, -0.68, 0.7), 0.07, None, M, k=0.02)
        sc.capsule(lc + (-0.75, -0.68, 0), lc + (0.75, -0.68, 0), 0.07, None, M, k=0.02)
        # bonnet louvres and latches
        for y in np.linspace(-20.8, -17.6, 6):
            sc.box((s * 3.45, y, 7.0), (0.08, 0.14, 0.7), 0.03, D, axes=(X, unit((0, 1, 0.35))), k=0.02)
        sc.box((s * 3.5, -19.2, 7.6), (0.1, 0.3, 0.15), 0.03, M, k=0.02)
        # cab: riveted lower edge and corner seams, a door handle and step, the regimental square
        rivet_line(sc, (s * 5.05, -17.0, 5.7), (s * 5.05, -11.0, 5.7), 7, IRON)
        rivet_line(sc, (s * 5.05, -11.2, 5.8), (s * 5.05, -11.2, 11.0), 6, IRON)
        sc.capsule((s * 5.06, -11.6, 8.0), (s * 5.06, -12.5, 8.0), 0.1, None, M, k=0.02)
        sc.box((s * 5.2, -13.6, 4.95), (0.8, 1.3, 0.12), 0.04, M, k=0.03)
        sc.box((s * 5.04, -14.0, 6.9), (0.06, 0.8, 0.6), 0.03, S["mark"], k=0.02)
        # side lockers under the tank, hinged at the top, and a jerrycan in a cage by each back wheel
        sc.box((s * 5.0, -3.0, 3.9), (0.65, 3.6, 0.95), 0.12, D, k=0.06)
        sc.capsule((s * 5.68, -6.4, 4.7), (s * 5.68, 0.4, 4.7), 0.08, None, M, k=0.02)
        for y in (-4.6, -1.4):
            sc.box((s * 5.7, y, 3.9), (0.06, 0.18, 0.28), 0.02, M, k=0.01)
        jerrycan(sc, (s * 4.95, 3.6, 4.5), JERRY)
        for z in (3.6, 5.4):
            sc.box((s * 5.5, 3.6, z), (0.05, 1.2, 0.07), 0.02, IRON, k=0.01)
        # rivets round the tank bands' upper halves, and a riveted seam along each shoulder
        for y in (-6.0, 0.0, 6.0):  # this side's half of each band
            for a in np.linspace(0.12, 1.35, 5) * s:
                p = tank_c + (0, y + 0.32, 0) + np.array([np.sin(a), 0, np.cos(a)]) * (tank_r + 0.05)
                sc.sphere(p, 0.13, IRON, k=0.02, sharp=1.0)
        a = s * 0.9
        rivet_line(sc, tank_c + (np.sin(a) * (tank_r + 0.03), -8.4, np.cos(a) * (tank_r + 0.03)),
                   tank_c + (np.sin(a) * (tank_r + 0.03), 8.4, np.cos(a) * (tank_r + 0.03)), 15, IRON, r=0.13)
    # roof hatch, a rolled tarpaulin, the wireless aerial
    sc.cylinder(cab + (-1.6, 0.6, 3.45), Z, 1.0, 0.12, 0.05, D, k=0.04)
    sc.capsule(cab + (-3.6, 2.6, 3.7), cab + (3.6, 2.6, 3.7), 0.5, None, CANVAS, k=0.1, noise=(0.04, 6, 1))
    for x in (-2.4, 2.4):
        sc.torus(cab + (x, 2.6, 3.7), X, 0.55, 0.07, colour="#2a1a10", k=0.02)
    sc.cylinder(cab + (3.8, 2.4, 3.35), Z, 0.3, 0.2, 0.06, D, k=0.03)
    sc.capsule(cab + (3.8, 2.4, 3.4), cab + (4.2, 3.4, 10.0), 0.1, 0.05, M, k=0.02)
    # hose reel and discharge valve at the back of the chassis
    hr = np.array([3.0, 17.4, 6.4])
    sc.cylinder(hr, X, 1.0, 0.75, 0.1, D, k=0.04)
    for dx in (-0.6, -0.2, 0.2, 0.6):
        sc.torus(hr + X * dx, X, 1.05, 0.2, colour="#1a1a1a", k=0.05)
    sc.box(hr - Z * 1.05, (0.9, 0.5, 0.3), 0.05, IRON, k=0.03)
    sc.capsule((0, 15.2, 6.0), (0, 17.6, 5.6), 0.32, None, M, k=0.04)
    sc.torus((0, 17.8, 5.6), (0, 1, 0), 0.5, 0.09, colour=S["mark"], k=0.02)  # the valve's handwheel
    for e in ((1, 0, 0), (0, 0, 1)):
        sc.capsule(np.array((0, 17.8, 5.6)) - np.array(e) * 0.5, np.array((0, 17.8, 5.6)) + np.array(e) * 0.5, 0.07,
                   None, S["mark"], k=0.02)
    # wear: rust on the tank and cab, dents in the wings, mud thrown up along the sides
    rust_patches(sc, tank_c, 8, 16, 31, zmin=6.0, size=0.8)
    rust_patches(sc, cab, 7, 8, 32, zmin=5.6, size=0.7)
    dents(sc, [(-7.2, -18.2, 6.7), (7.6, -13.4, 6.5)], r=0.55)
    rng_ = np.random.default_rng(13)
    with sc.detail(0.08):
        for _ in range(70):
            x = rng_.choice((-1, 1)) * 12.0
            q = sc.surface((x, rng_.uniform(-19, 16), rng_.uniform(0.6, 5.6)), (-np.sign(x), 0, 0), reach=6)
            if q is not None:
                sc.ellipsoid(q, (0.12, rng_.uniform(0.3, 0.7), rng_.uniform(0.2, 0.45)), MUD, k=0.1)
    return g


def _tanker_cab(sc, f, S, r, w, tank_c, tank_r, cab):
    if f == "lg":
        body_box(sc, cab, (5.0, 3.6, 3.4), 0.8, S["body"], k=0.2)
        body_box(sc, cab + (0, -5.2, -1.6), (3.4, 2.6, 1.6), 0.8, S["body"], k=0.3)
        for x in (-1, 1):
            fender(sc, (x * 7.2, -15.5, wheel_z(r)), r, w, S["dark"])
            sc.box(cab + (x * 5.0, 0, 1.2), (0.1, 2.2, 1.2), 0.2, S["glass"], k=0.03)
        sc.box(cab + (0, -3.6, 1.4), (4.0, 0.1, 1.2), 0.2, S["glass"], k=0.03)
        head = _lg_tanker_kit(sc, S, tank_c, tank_r, cab)
    elif f == "sq":  # armoured forward-control cab: raked split screen, two-plane nose with grille, bull bar, light bar
        A, D = S["body"], S["dark"]
        body_box(sc, cab + (0, 1.6, 0.4), (5.2, 3.0, 3.6), 0.25, A, k=0.15)                                # cab box
        sc.box((0, -17.6, 6.55), (5.0, 2.4, 1.35), 0.2, A, k=0.12)                                           # nose core
        wa, wb = np.array((0, -18.4, 8.8)), np.array((0, -15.4, 12.4))
        wn = slab(sc, wa, wb, 5.0, 0.3, A, inset=1.8, k=0.12)                                               # screen frame
        wv = unit(wb - wa)
        na, nb = np.array((0, -20.8, 7.4)), np.array((0, -18.4, 8.8))
        nn = slab(sc, na, nb, 5.0, 0.35, A, k=0.1)                                                          # upper nose
        slab(sc, (0, -20.8, 7.4), (0, -19.6, 4.4), 5.2, 0.4, D, k=0.1)                                      # lower nose
        ga, gb = na + (nb - na) * 0.15 + nn * 0.3, na + (nb - na) * 0.85 + nn * 0.3
        slab(sc, ga, gb, 3.2, 0.1, D, k=0.03)                                                              # grille
        for x in np.linspace(-2.6, 2.6, 7):
            slab(sc, ga + X * x + nn * 0.12, gb + X * x + nn * 0.12, 0.13, 0.07, S["metal"], k=0.02)
        sc.box((0, -20.62, 6.2), (1.6, 0.1, 0.12), 0.04, S["light"], k=0.02, mat="glow")                   # light strip
        for s in (-1, 1):
            sc.box((wa + wb) / 2 + wn * 0.33 + X * s * 2.35, (2.0, 1.3, 0.08), 0.06, S["glass"], axes=(X, wv),
                   k=0.02)                                                                                   # split screen
            sc.box((s * 4.6, -19.2, 7.0), (1.4, 1.7, 0.25), 0.1, A, axes=(unit((s * 0.55, 0.835, 0)), (0, 0, 1)),
                   k=0.08)                                                                                   # corner bevels
            sc.box((s * 3.4, -20.4, 6.4), (1.1, 0.5, 0.5), 0.1, D, k=0.05)                                  # lamp pods
            sc.box((s * 3.4, -20.95, 6.4), (0.8, 0.08, 0.3), 0.04, S["light"], k=0.02, mat="glow")
            sc.box((s * 7.1, -15.5, 7.3), (1.9, 3.8, 0.25), 0.08, D, k=0.08)                                # angular fenders
            for e in (-1, 1):
                slab(sc, (s * 7.1, -15.5 + e * 3.8, 7.3), (s * 7.1, -15.5 + e * 4.8, 5.8), 1.9, 0.22, D, k=0.06)
            sc.box((s * 5.25, -12.6, 10.4), (0.08, 1.5, 1.1), 0.05, S["glass"], k=0.02)                      # side window
            sc.box((s * 5.28, -12.4, 7.6), (0.1, 2.2, 1.4), 0.06, shade(A, 1.15), k=0.03)                   # door plate
            sc.box((s * 5.22, -12.4, 6.0), (0.08, 2.6, 0.1), 0.03, S["trim"], k=0.02)
            for z in (5.6, 7.0):
                sc.box((s * 5.6, -9.8, z), (0.6, 0.6, 0.12), 0.04, S["metal"], k=0.03)                       # steps
            for x in (s * 5.2, s * 2.0):                                                                     # bull bar
                sc.capsule((x, -22.4, 4.6), (x, -22.4, 7.0), 0.26, None, S["metal"], k=0.04)
            sc.capsule((s * 3.6, -22.4, 4.6), (s * 3.6, -20.0, 4.8), 0.3, None, S["metal"], k=0.04)
            sc.box((s * 2.8, -12.3, 12.95), (0.7, 0.25, 0.15), 0.04, S["light"], k=0.02, mat="glow")         # roof lamps
        sc.capsule((-5.2, -22.4, 4.6), (5.2, -22.4, 4.6), 0.3, None, S["metal"], k=0.04)
        sc.capsule((-5.2, -22.4, 7.0), (5.2, -22.4, 7.0), 0.26, None, S["metal"], k=0.04)
        body_box(sc, (0, -12.2, 12.5), (4.4, 1.0, 0.35), 0.1, D, k=0.06)                                    # light bar
        for x in (-1.2, 0.0, 1.2):
            sc.box((x, -13.22, 12.5), (0.45, 0.06, 0.15), 0.03, S["light"], k=0.02, mat="glow")
        sc.cylinder((3.8, -10.4, 12.5), (0, 0, 1), 0.3, 0.2, 0.06, D, k=0.04)                               # antenna
        sc.capsule((3.8, -10.4, 12.6), (4.0, -10.0, 19.0), 0.1, 0.05, S["metal"], k=0.03)
        # hazard plate across the back of the chassis: black with yellow diagonal stripes (off the silver tank, where
        # stripes floated off its rounded corners and smeared)
        sc.box((0, 18.75, 4.3), (4.4, 0.25, 0.75), 0.06, "#1a1a1a", k=0.04)
        dg = unit((1, 0, 1))
        for x in np.arange(-3.6, 3.61, 0.9):
            sc.box((x, 19.02, 4.3), (0.22, 0.05, 0.62), 0.02, "#e0b020", axes=(dg, (0, 1, 0)), k=0.01)
        head = np.array((0, -20.62, 6.2))
    else:
        body_box(sc, cab, (5.0, 3.8, 3.4), 0.4, S["body"], k=0.2, noise=(0.05, 4, 0))
        sc.box(cab + (0, -3.85, 1.3), (4.0, 0.1, 1.2), 0.2, S["glass"], k=0.03)
        for z in (0.8, 1.8):
            sc.capsule(cab + (-4.2, -4.0, z), cab + (4.2, -4.0, z), 0.12, None, S["metal"], k=0.02)          # bars
        sc.box(cab + (0, -4.2, -2.6), (5.2, 0.5, 1.6), 0.3, S["dark"], k=0.1)
        spike_row(sc, cab + (-4.5, -4.8, -3.0), cab + (4.5, -4.8, -3.0), 5, (0, -1, 0.1), S["metal"], 1.8)
        for x in (-1, 1):
            sc.capsule(cab + (x * 4.6, 3.0, 2.0), cab + (x * 4.8, 3.2, 8.0), 0.5, 0.45, S["dark"], k=0.05)
        plate(sc, tank_c + (5.1, -4.0, 0), (2.0, 1.8), (1, 0, 0), S["trim"], rivets=S["dark"])                # patch
        sc.chain([tank_c + (-3.0, 10.4, -2.0), tank_c + (-3.6, 11.5, -4.0), tank_c + (-3.0, 12.0, -5.2)],
                 [0.3, 0.3, 0.3], "#1a1a1a", k=0.05)  # hose
        rust_patches(sc, tank_c, 8, 22, 9)
        head = cab + (0, -3.85, 1.3)
    for x in (-1, 1):  # mirrors
        sc.capsule(cab + (x * 5.0, -2.5, 2.0), cab + (x * 6.2, -2.8, 2.2), 0.1, None, S["metal"], k=0.02)
        sc.box(cab + (x * 6.3, -2.8, 1.8), (0.15, 0.4, 0.7), 0.1, S["dark"], k=0.02)
    ground_cut(sc)
    return _beast_fig({"head": head})


# ---------------------------------------------------------------- bus and catapult
def bus(sc):
    """A barely-running post-apocalyptic bus: rust, boarded windows, one flat tyre, a roof rack of junk, smoke."""
    S = STYLE["rd"]
    materials(sc, S)
    PAINT = "#c8a43a"  # faded school-bus yellow
    sc.material("satin", PAINT)
    r, w = 3.6, 2.4
    c = np.array([0, 0, 14.0])
    body_box(sc, c, (8.6, 34.0, 9.2), 2.2, PAINT, k=0.3, noise=(0.04, 3, 0))
    for x in (-1, 1):
        for y in (-26.0, 22.0):
            sc.cylinder((x * 8.7, y, wheel_z(r)), X, r + 0.6, 0.5, 0.1, None, op="s", k=0.1)                 # wheel arches
    for x, y, flat in ((-8.4, -26.0, False), (8.4, -26.0, True), (-8.4, 22.0, False), (8.4, 22.0, False)):
        tyre(sc, (x, y, wheel_z(r, flat)), r, w, S, flat=flat)
    running_gear(sc, 7.4, (-26.0, 22.0), wheel_z(r), 6.0, S)
    for x in (-1, 1):
        sc.box((x * 8.65, 0, 8.4), (0.1, 33.0, 0.25), 0.05, "#1a1a1a", k=0.02)                                   # stripe
        for i, y in enumerate(np.arange(-22, 31, 6.0)):  # windows: glass, broken, or boarded
            p = np.array([x * 8.62, y, 17.6])
            kind = (i * 7 + (x > 0) * 3) % 4
            sc.box(p, (0.12, 2.5, 2.4), 0.3, S["glass"] if kind != 2 else "#151515", k=0.03)
            if kind == 1:  # planks nailed across
                for z, a in ((16.7, 0.25), (18.3, -0.2)):
                    sc.box(p + (x * 0.2, 0, z - 17.6), (0.15, 2.9, 0.45), 0.1, "#7a5a34", axes=((1, 0, 0), (0, np.cos(a), np.sin(a))),
                           k=0.03)
            if kind == 3:  # scrap sheet riveted over
                plate(sc, p + (x * 0.2, 0, 0), (2.6, 2.4), (x, 0, 0), S["trim"], rivets=S["dark"])
    sc.box((0, -33.95, 17.4), (7.0, 0.2, 3.0), 0.4, S["glass"], k=0.03)                                       # windscreen
    sc.capsule((-5.0, -34.4, 16.0), (-2.0, -34.4, 18.4), 0.05, None, "#101010", k=0.01)                        # cracks
    sc.capsule((-2.0, -34.4, 18.4), (1.0, -34.4, 17.6), 0.05, None, "#101010", k=0.01)
    sc.box((0, -34.4, 8.6), (6.0, 0.3, 1.4), 0.2, S["dark"], k=0.05)                                           # grille
    for x in (-1, 1):
        lamp(sc, (x * 6.6, -34.3, 9.0), (0, -1, 0), 0.8, S)
    sc.sphere((6.6, -35.0, 9.0), 0.75, None, op="s", k=0.05)                                                   # one smashed lamp
    sc.box((0, -34.4, 6.2), (8.4, 0.6, 0.7), 0.3, S["dark"], k=0.05)                                           # bumper
    sc.box((5.0, -34.8, 3.6), (1.4, 0.2, 0.08), 0.03, S["dark"], axes=(X, unit((0, 0.3, 1))), k=0.02)          # dangling plate
    sc.box((8.65, -27.5 + 9.0, 15.0), (0.12, 2.0, 5.6), 0.2, S["dark"], k=0.03)                                # door
    for x in np.linspace(-6, 6, 4):  # roof rack of junk
        sc.capsule((x, -24.0, 23.4), (x, 24.0, 23.4), 0.25, None, S["metal"], k=0.02)
    for y in (-24, -8, 8, 24):
        sc.capsule((-7.0, y, 23.0), (7.0, y, 23.4), 0.25, None, S["metal"], k=0.02)
    spare(sc, (-3.0, -14.0, 24.6), r, w, S, n=(0, 0, 1))
    spare(sc, (-3.0, -14.0, 27.0), r * 0.9, w, S, n=(0, 0.2, 1))
    for i, y in enumerate((-2.0, 1.0)):
        jerrycan(sc, (3.5, y, 24.6), ("#5a6a3a", "#8a2a1e")[i])
    sc.cylinder((4.0, 14.0, 24.8), (1, 0, 0), 1.6, 2.4, 0.3, RUSTS[0], k=0.1)                                 # oil drum on its side
    sc.box((-3.0, 15.0, 24.6), (2.2, 3.0, 0.8), 0.6, "#6a5a48", k=0.2, noise=(0.1, 4, 1))                     # tarp bundle
    sc.capsule((-7.6, 30.0, 6.0), (-7.8, 32.0, 25.0), 0.7, 0.6, S["dark"], k=0.05)                             # exhaust stack
    sc.chain([(-7.8, 32.0, 25.5), (-7.6, 33.0, 27.5), (-7.0, 34.5, 29.5), (-6.0, 36.5, 31.0)], [0.8, 1.3, 1.8, 2.3],
             "#4a4644", k=0.6, noise=(0.25, 2, 3))  # black smoke
    sc.sphere((-5.6, 37.5, 32.0), 2.6, "#5a5654", k=0.6, noise=(0.3, 2, 4))
    rust_patches(sc, c, 18, 50, 12, size=1.4)
    dents(sc, [(8.8, -10.0, 10.0), (-8.8, 12.0, 9.5), (6.0, -34.6, 12.0)], 1.2)
    ground_cut(sc)
    return _beast_fig({"head": np.array([0, -34.2, 17.4])})


def catapult(sc):
    """A wooden siege catapult on four wheels: torsion-sprung throwing arm cocked back, a boulder in the cup."""
    std_material(sc)
    WOOD, WOOD_DK, ROPE, IRON = "#7a5432", "#4a3320", "#c8b080", "#45403c"
    sc.material("satin", WOOD, WOOD_DK); sc.material("matte", ROPE); sc.material("metal", IRON)
    for x in (-5.6, 5.6):
        for y in (-9.0, 9.0):  # solid wooden wheels with iron tyres
            c = np.array([x, y, 3.2])
            sc.cylinder(c, X, 3.0, 0.55, 0.2, WOOD_DK, k=0.05)
            sc.torus(c, X, 3.0, 0.3, colour=IRON, k=0.03)
            sc.cylinder(c + X * np.sign(x) * 0.6, X, 0.8, 0.3, 0.1, IRON, k=0.03)
            for a in np.linspace(0, np.pi, 4, endpoint=False):
                sc.box(c + X * np.sign(x) * 0.5, (0.1, 2.6, 0.25), 0.04, WOOD, axes=(X, (0, np.cos(a), np.sin(a))), k=0.02)
    for x in (-4.4, 4.4):  # side beams
        sc.box((x, 0, 4.4), (0.7, 12.0, 0.7), 0.15, WOOD, k=0.05, noise=(0.03, 6, 0))
    for y in (-9.0, 9.0):
        sc.capsule((-5.8, y, 3.2), (5.8, y, 3.2), 0.4, 0.4, IRON, k=0.03)                                        # axles
        sc.box((0, y, 4.4), (4.4, 0.6, 0.6), 0.15, WOOD, k=0.05)
    sc.box((0, -3.0, 4.4), (4.4, 0.6, 0.6), 0.15, WOOD, k=0.05)
    for x in (-3.8, 3.8):  # A-frame uprights and the crossbar the arm strikes
        sc.box((x, -4.6, 9.0), (0.55, 0.55, 4.6), 0.12, WOOD, axes=(X, unit((0, 1, 0.25))), k=0.05)
        sc.box((x, -1.0, 8.0), (0.5, 0.5, 4.2), 0.12, WOOD, axes=(X, unit((0, 1, -0.6))), k=0.05)
    sc.box((0, -5.6, 13.0), (4.4, 0.7, 0.7), 0.15, WOOD, k=0.05)
    sc.box((0, -6.1, 13.0), (1.2, 0.3, 0.8), 0.2, "#6a5a3a", k=0.05)                                           # padding
    tc = np.array([0, 2.0, 5.4])  # torsion bundle across the frame
    sc.cylinder(tc, X, 1.5, 4.0, 0.3, ROPE, k=0.1, noise=(0.05, 10, 2))
    for x in (-3.0, -1.5, 1.5, 3.0):
        sc.torus(tc + (x, 0, 0), X, 1.5, 0.18, colour=shade(ROPE, 0.85), k=0.03)
    for x in (-4.6, 4.6):  # ratchet wheels
        sc.cylinder(tc + (x, 0, 0), X, 1.6, 0.25, 0.05, IRON, k=0.03)
        for a in np.linspace(0, 2 * np.pi, 8, endpoint=False):
            sc.capsule(tc + (x, 1.6 * np.cos(a), 1.6 * np.sin(a)), tc + (x * 1.05, 2.3 * np.cos(a), 2.3 * np.sin(a)),
                       0.15, 0.08, WOOD_DK, k=0.02)
    arm_d = unit((0, 1, 0.35))  # cocked back, low
    a0 = tc
    a1 = tc + arm_d * 13.0
    sc.capsule(a0 - arm_d * 0.6, a1, 0.75, 0.6, WOOD, k=0.05, noise=(0.03, 6, 1))
    for t in (2.5, 6.0, 9.5):
        sc.torus(a0 + arm_d * t, arm_d, 0.72, 0.12, colour=IRON, k=0.02)
    cup = a1 + arm_d * 0.6 + (0, 0, 0.6)
    sc.ellipsoid(cup, (1.7, 1.7, 0.9), WOOD_DK, shell=0.3, k=0.1, clip=((0, 0, 1), cup + (0, 0, 0.3)), clipk=0.05)
    sc.sphere(cup + (0, 0, 0.9), 1.4, "#7a756d", k=0.1, noise=(0.12, 3, 2))                                    # boulder
    sc.box((0, 11.2, 5.4), (3.4, 0.5, 0.5), 0.1, WOOD, k=0.03)                                                   # winch
    sc.cylinder((0, 11.2, 6.4), X, 0.6, 3.7, 0.1, WOOD_DK, k=0.03)
    for x in (-3.6, 3.6):
        sc.box((x, 11.2, 5.6), (0.3, 0.3, 1.2), 0.08, WOOD, k=0.03)
        sc.capsule((x * 1.05, 11.2, 6.4), (x * 1.12, 11.2 + 1.2, 6.4 + 1.2), 0.18, None, WOOD_DK, k=0.02)    # handles
    sc.chain([(0, 11.0, 6.9), (0, 12.6, 9.6), a1 - arm_d * 0.8], [0.12, 0.12, 0.12], ROPE, k=0.03)            # rope to the arm
    ground_cut(sc)
    return _beast_fig({"head": cup + (0, 0, 1.0)})


# ================================================================ marines, cult and fae: shared bits
ZUP = np.array([0, 0, 1.0])
CAMO = (MRM["BROWN"], MRM["BLACK"], MRM["TAN"])
SANDS = ("#8a7c58", "#7a6c4a", "#958763")
NET, NET_DK, NET_LEAF, CAN = "#4a5530", "#3a4426", "#5d6e34", "#45502c"


def turret_frame(tb, d):
    """Frame of a turret swung toward d: L(x, y, z) with x across, y back, z up, plus the across/back axes."""
    fw = unit((d[0], d[1], 0))
    lt = np.cross(ZUP, fw)
    bk = -fw
    tb = np.asarray(tb, float)

    def L(x, y, z):
        return tb + lt * x + bk * y + ZUP * z
    return L, lt, bk


def sandbag_row(sc, a, b, n, up=(0, 0, 1), seed=0, sink=0.15):
    """n plump sandbags lying end to end from a to b on a surface whose outward normal is up."""
    a, b, up = np.asarray(a, float), np.asarray(b, float), unit(up)
    along = unit(b - a)
    side = np.cross(up, along)
    rng = np.random.default_rng(seed)
    hl = np.linalg.norm(b - a) / n / 2 * 1.06
    for i in range(n):
        c = a + (b - a) * (i + 0.5) / n + up * (0.45 - sink)
        col = SANDS[rng.integers(3)]
        tw = rng.uniform(-0.15, 0.15)
        al = unit(along + side * tw)
        sc.box(c, (hl, 0.78, 0.45), 0.42, col, axes=(al, np.cross(up, al)), k=0.12, noise=(0.03, 6, 1))
        sc.box(c + al * hl * 0.6, (0.06, 0.8, 0.47), 0.04, shade(col, 0.75), axes=(al, np.cross(up, al)), k=0.03)


def leaf_tufts(sc, c, reach, n, seed, cols, size=0.55, down=(0, 0, -1)):
    """Small flat leaves dropped onto whatever lies below a disc of radius `reach` around c."""
    rng = np.random.default_rng(seed)
    c, down = np.asarray(c, float), unit(down)
    u, v = perp_frame(down)
    for _ in range(n):
        a, rr = rng.uniform(0, 2 * np.pi), reach * np.sqrt(rng.uniform())
        q = sc.surface(c + (u * np.cos(a) + v * np.sin(a)) * rr - down * 4, down, reach=12)
        if q is None:
            continue
        t1 = unit(u * np.cos(a * 3) + v * np.sin(a * 3))
        sc.ellipsoid(q, (size, size * 0.55, 0.1), cols[rng.integers(len(cols))], axes=(t1, np.cross(-down, t1)),
                     k=0.05)


def net_roll(sc, a, b, r, seed=0):
    """A rolled camouflage net strapped down, scraps of foliage caught in it."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ax = unit(b - a)
    sc.capsule(a, b, r, r * 0.92, NET, k=0.15, noise=(0.1, 4, 1))
    for t in (0.18, 0.82):
        sc.torus(a + (b - a) * t, ax, r * 1.0, 0.13, colour=MRM["WEB"], k=0.04)
    u, v = perp_frame(ax)
    rng = np.random.default_rng(seed)
    for _ in range(int(np.linalg.norm(b - a) * 1.6)):
        th = rng.uniform(0, 2 * np.pi)
        o = u * np.cos(th) + v * np.sin(th)
        if o[2] < -0.2:
            continue
        p = a + (b - a) * rng.uniform(0.05, 0.95) + o * r * 0.97
        t1 = unit(ax * np.cos(th * 2) + np.cross(o, ax) * np.sin(th * 2))
        sc.ellipsoid(p, (0.6, 0.32, 0.1), (NET_LEAF, NET_DK, "#6a6a3a")[rng.integers(3)], axes=(t1, np.cross(o, t1)),
                     k=0.05)


def camo_net(sc, c, half, seed=0):
    """A camouflage net thrown over something: a lumpy draped mass with foliage tufts."""
    sc.box(c, half, min(half) * 0.9, NET, k=0.35, noise=(0.14, 3, 1))
    leaf_tufts(sc, c, max(half[:2]) * 0.9, int(half[0] * half[1] * 1.2) + 4, seed, (NET_LEAF, NET_DK, "#6a6a3a"))


def can_rack(sc, cs, colour, out):
    """Jerrycans in a row, broad face toward `out` (a unit X or Y vector pointing away from the vehicle), held by a
    webbing strap across their outer faces."""
    cs = [np.asarray(c, float) for c in cs]
    out = np.asarray(out, float)
    thin_y = abs(out[1]) > 0.5
    for i, c in enumerate(cs):
        jerrycan(sc, c, colour if i % 2 else shade(colour, 1.15),
                 axes=((0, 1, 0), (1, 0, 0)) if thin_y else ((1, 0, 0), (0, 1, 0)))
    s = unit(cs[-1] - cs[0]) if len(cs) > 1 else (np.array((1.0, 0, 0)) if thin_y else np.array((0, 1.0, 0)))
    sc.capsule(cs[0] - s * 0.8 + out * 0.6 + (0, 0, 0.3), cs[-1] + s * 0.8 + out * 0.6 + (0, 0, 0.3), 0.13, None,
               MRM["WEB"], k=0.03)


def searchlight(sc, c, d, S, s=1.0):
    """1960s xenon searchlight: a drum along d with a glowing lens behind a cross guard."""
    d = unit(d)
    sc.cylinder(c, d, 0.95 * s, 0.75 * s, 0.2, S["dark"], k=0.06)
    sc.cylinder(c + d * 0.7 * s, d, 0.75 * s, 0.1, 0.05, S["light"], k=0.02, mat="glow")
    u, v = perp_frame(d)
    for e in (u, v):
        sc.capsule(c + d * 0.85 * s - e * 0.9 * s, c + d * 0.85 * s + e * 0.9 * s, 0.07, None, S["metal"], k=0.02)
    sc.torus(c + d * 0.78 * s, d, 0.92 * s, 0.1, colour=S["metal"], k=0.02)


def mr_materials(sc):
    materials(sc, STYLE["mr"])
    sc.material("satin", *CAMO, NET, NET_DK, NET_LEAF, CAN, "#6a6a3a")
    sc.material("matte", *SANDS, MRM["WEB"])


def paint_blotches(sc, c, reach, n, seed, cols, size=2.0, zmin=3.0, step=0.08):
    """Irregular paint-only blotches (no relief) on whatever faces the probes from a sphere round c hit squarely."""
    rng = np.random.default_rng(seed)
    c = np.asarray(c, float)
    axes_ = [np.array(a, float) for a in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, 1))]
    for i in range(n):
        d = axes_[i % len(axes_)]  # cast straight in at the sides, ends and top so the big flat panels get hit
        u0, v0 = perp_frame(d)
        st = c + d * reach + (u0 * rng.uniform(-1, 1) + v0 * rng.uniform(-1, 1)) * reach * 0.85
        if st[2] < zmin and d[2] == 0:
            st[2] = rng.uniform(zmin, c[2] + reach * 0.5)
        q = sc.surface(st, -d, reach=2 * reach)
        if q is None or q[2] < zmin:
            continue
        u, v = perp_frame(d)
        q1, q2 = sc.surface(st + u * 0.4, -d, reach=2 * reach), sc.surface(st + v * 0.4, -d, reach=2 * reach)
        if q1 is None or q2 is None:
            continue
        nr = np.cross(q1 - q, q2 - q)
        if np.linalg.norm(nr) < 1e-6:
            continue
        nr = unit(nr) * (1 if np.dot(np.cross(q1 - q, q2 - q), d) > 0 else -1)
        if np.dot(nr, d) < 0.35:
            continue  # glancing or on an edge
        e1, e2 = perp_frame(nr)
        a = rng.uniform(0, np.pi)
        e1, e2 = e1 * np.cos(a) + e2 * np.sin(a), -e1 * np.sin(a) + e2 * np.cos(a)
        col = cols[i % len(cols)]
        for k_ in range(3):  # a few overlapping wafer-thin lobes, each kept only where it lies flat on the face
            rx, ry = size * rng.uniform(0.45, 0.8), size * rng.uniform(0.25, 0.45)
            b = rng.uniform(0, np.pi)
            f1, f2 = e1 * np.cos(b) + e2 * np.sin(b), -e1 * np.sin(b) + e2 * np.cos(b)
            cc = q + (e1 * rng.uniform(-0.6, 0.6) + e2 * rng.uniform(-0.4, 0.4)) * size * (k_ > 0)
            ok = True
            for ext in (f1 * 0, f1 * rx, -f1 * rx, f2 * ry, -f2 * ry):
                h = sc.surface(cc + ext + nr * 0.6, -nr, reach=1.2)
                if h is None or abs(np.dot(h - (cc + ext), nr)) > 0.13:
                    ok = False
                    break
            if ok:
                sc.ellipsoid(cc, (rx, ry, 0.09), col, axes=(f1, f2), k=0.02, sharp=0.97)


def mr_camo(sc, c, reach, n, seed, zmin=3.0):
    paint_blotches(sc, c, max(reach, 17.0), int(n * 4.5), seed, CAMO, size=3.0, zmin=zmin)


# ---------------------------------------------------------------- marines
def ma_tank(sc):
    """Marine tank: boxy riveted hull, sandbagged glacis, xenon searchlight on the mantlet, rangefinder ears,
    a jerrycan rack on the turret bustle and a rolled camo net."""
    S = STYLE["mr"]
    mr_materials(sc)
    A, D = S["body"], S["dark"]
    r, w = 3.4, 3.2
    for x in (-8.6, 8.6):
        track(sc, x, -15.0, 15.5, r, w, S, n=6)
    body_box(sc, (0, 0.3, 7.6), (7.2, 15.6, 2.6), 0.25, A, k=0.12)                                      # hull
    sc.box((0, -16.6, 5.8), (6.9, 1.7, 1.8), 0.2, A, k=0.12)                                            # nose filler
    gn = slab(sc, (0, -19.4, 7.0), (0, -15.0, 10.2), 7.0, 0.4, A, inset=2.4, k=0.12)                    # glacis
    slab(sc, (0, -16.2, 3.6), (0, -19.4, 7.0), 6.8, 0.4, D, inset=1.6, k=0.12)                          # lower nose
    gv = unit(np.array((0, 4.4, 3.2)))
    for i, t in enumerate((1.0, 2.9)):                                                                  # sandbagged glacis
        p = np.array((0, -19.4, 7.0)) + gv * t + gn * 0.4
        sandbag_row(sc, p - X * (6.0 - i), p + X * (6.0 - i), 6 - i, up=gn, seed=3 + i)
    for s in (-1, 1):
        sc.box((s * 9.0, 0.3, 7.5), (2.3, 16.2, 0.2), 0.12, D, k=0.1)                                   # fenders
        for i, y in enumerate(np.linspace(-12.0, 12.6, 5)):                                             # skirt plates
            sc.box((s * 10.9, y, 5.9), (0.2, 2.9, 1.6), 0.1, D if i % 2 else shade(D, 1.25), k=0.06)
            rivet_line(sc, (s * 11.12, y - 2.4, 7.0), (s * 11.12, y + 2.4, 7.0), 4, S["metal"])
        rivet_line(sc, (s * 7.28, -14.5, 9.5), (s * 7.28, 15.2, 9.5), 18, S["metal"])                  # hull seams
        for y in (-8.0, 1.0, 10.0):
            rivet_line(sc, (s * 7.28, y, 7.9), (s * 7.28, y, 9.3), 3, S["metal"])
        plate(sc, (s * 7.3, -4.0, 8.7), (2.2, 1.0), (s, 0, 0), D, rivets=S["metal"])                     # armour pads
        plate(sc, (s * 7.3, 5.5, 8.7), (2.2, 1.0), (s, 0, 0), D, rivets=S["metal"])
        lamp(sc, (s * 9.0, -15.8, 8.25), (0, -1, 0), 0.55, S)                                           # headlamps
        sc.capsule((s * 8.0, -15.6, 7.7), (s * 8.2, -16.9, 9.4), 0.09, None, S["metal"], k=0.02)        # brush guards
        sc.capsule((s * 10.0, -15.6, 7.7), (s * 9.8, -16.9, 9.4), 0.09, None, S["metal"], k=0.02)
        sc.capsule((s * 8.2, -16.9, 9.4), (s * 9.8, -16.9, 9.4), 0.09, None, S["metal"], k=0.02)
        sc.cylinder((s * 4.6, 14.2, 10.4), ZUP, 0.8, 0.45, 0.1, D, k=0.05)                              # exhaust caps
        sc.box((s * 5.8, 15.95, 8.8), (0.7, 0.1, 0.25), 0.04, S["accent"], k=0.02, mat="glow")         # tail lights
    for y in np.linspace(9.0, 15.0, 7):
        sc.box((0, y, 10.25), (3.0, 0.14, 0.1), 0.03, D, k=0.02)                                        # engine grille
    net_roll(sc, (-6.0, 13.0, 11.0), (6.0, 13.0, 11.0), 1.0, seed=4)
    d = aim(0.45)
    L, lt, bk = turret_frame((0, 1.5, 9.8), d)
    ax = (lt, bk)
    sc.cylinder(L(0, 0.8, 0.4), ZUP, 4.6, 0.6, 0.2, D, k=0.1)                                           # turret ring
    sc.box(L(0, 0.9, 2.4), (4.8, 5.5, 2.3), 0.35, A, axes=ax, k=0.15)                                   # turret
    slab(sc, L(0, -6.6, 0.6), L(0, -4.6, 4.7), 4.4, 0.35, A, lat=lt, inset=1.6, k=0.12)                 # sloped front
    for s in (-1, 1):
        sc.cylinder(L(s * 5.0, -1.0, 3.6), lt, 0.8, 0.55, 0.2, D, k=0.12)                               # rangefinder ends
        sc.cylinder(L(s * 5.0, -1.75, 3.6), bk, 0.38, 0.12, 0.04, S["glass"], k=0.03, mat="gloss")
        rivet_line(sc, L(s * 4.86, -3.5, 0.6), L(s * 4.86, 5.6, 0.6), 10, S["metal"])
        sc.cylinder(L(s * 3.4, 5.4, 4.7), ZUP, 0.35, 0.25, 0.08, D, k=0.04)                             # antennas
        sc.capsule(L(s * 3.4, 5.4, 4.8), L(s * 3.6, 6.0, 12.8 if s < 0 else 9.8), 0.12, 0.05, S["metal"], k=0.03)
    sc.box(L(4.86, 1.8, 2.4), (0.08, 1.2, 0.5), 0.03, S["mark"], axes=ax, k=0.02)                     # stencil
    cu = L(-2.2, 2.4, 5.1)                                                                             # cupola + HMG
    sc.cylinder(cu, ZUP, 1.6, 0.6, 0.15, D, k=0.08)
    for a_ in np.linspace(-np.pi * 0.7, np.pi * 0.7, 5):
        rr = -bk * np.cos(a_) + lt * np.sin(a_)
        sc.box(cu + rr * 1.58 + ZUP * 0.2, (0.35, 0.08, 0.18), 0.03, S["glass"], axes=(np.cross(ZUP, rr), rr), k=0.02)
    g = cu + ZUP * 1.4
    sc.capsule(cu, g, 0.3, None, S["metal"], k=0.04)
    dv = np.cross(d, ZUP)
    sc.box(g, (0.5, 1.4, 0.52), 0.1, S["metal"], axes=(dv, d), k=0.04)
    sc.capsule(g + d * 0.8, g + d * 6.6, 0.3, None, S["metal"], k=0.03)
    sc.cylinder(g + d * 2.3, d, 0.44, 1.0, 0.05, S["metal"], k=0.03)
    sc.cylinder(g + d * 6.6, d, 0.42, 0.3, 0.05, S["metal"], k=0.03)
    sc.box(g + dv * 0.75, (0.36, 0.6, 0.44), 0.05, CAN, axes=(dv, d), k=0.03)                            # ammo can
    m = L(0, -6.5, 2.2)
    sc.box(m, (2.1, 0.9, 1.4), 0.25, D, axes=(dv, d), k=0.1)                                           # mantlet
    sc.capsule(m, m + d * 12.0, 0.66, 0.56, S["metal"], k=0.04)
    sc.cylinder(m + d * 6.8, d, 0.9, 1.0, 0.25, S["metal"], k=0.04)                                    # bore evacuator
    sc.cylinder(m + d * 12.1, d, 0.72, 0.4, 0.1, S["metal"], k=0.03)
    sc.cylinder(m + d * 12.4, d, 0.36, 0.6, 0.05, None, op="s", k=0.02)
    sc.capsule(m + dv * 1.4, m + dv * 1.4 + d * 2.4, 0.2, None, S["metal"], k=0.03)                     # coax
    sl = m + ZUP * 2.05 + d * 0.2
    sc.box(m + ZUP * 1.4, (0.5, 0.5, 0.4), 0.1, D, axes=(dv, d), k=0.05)
    searchlight(sc, sl, d, S, 1.15)
    sc.box(L(0, 7.4, 1.2), (4.2, 1.1, 0.12), 0.05, S["metal"], axes=ax, k=0.04)                       # bustle rack
    for x in (-4.2, 4.2):
        sc.capsule(L(x, 6.4, 1.2), L(x, 8.5, 1.2), 0.1, None, S["metal"], k=0.02)
        sc.capsule(L(x, 8.5, 1.2), L(x, 8.5, 3.2), 0.1, None, S["metal"], k=0.02)
    for i, x in enumerate((-2.6, -1.3, 0.0, 1.3, 2.6)):
        p = L(x, 7.35, 2.7)
        sc.box(p, (0.55, 1.1, 1.5), 0.2, CAN if i % 2 else shade(CAN, 1.15), axes=ax, k=0.05)
        sc.capsule(p + bk * -0.5 + ZUP * 1.55, p + bk * 0.5 + ZUP * 1.55, 0.15, None, CAN, k=0.04)
    sc.capsule(L(-4.2, 8.5, 3.0), L(4.2, 8.5, 3.0), 0.1, None, MRM["WEB"], k=0.02)                    # strap
    camo_net(sc, L(2.4, 4.2, 4.9), (1.8, 1.4, 0.55), seed=8)                                           # net on the roof
    _ma_tank_kit(sc, S, L, lt, bk, d, m)
    mr_camo(sc, (0, 0, 9), 14, 44, 7, zmin=5.0)
    ground_cut(sc)
    return _beast_fig({"head": sl + d * 0.8})


def _ma_tank_kit(sc, S, L, lt, bk, d, m):
    """The Marine tank's relief, face by face: a driver's hatch with periscopes, lifting eyes and tow cables along
    the hull, stowage bins and pioneer tools on the fenders, ribbed and bolted skirts with mud flaps, tow hooks and
    spare track on the nose, a tow pintle, phone box and track on the rear plate; on the turret smoke dischargers,
    side bins, a loader's hatch, grab rails, a wind sensor and clamp bands on the gun; then mud."""
    A, D, M = S["body"], S["dark"], S["metal"]
    MUD, WOOD, TRK = "#4a3a26", "#6e4524", S["tyre"]
    Z = ZUP
    # ---- hull top: driver's hatch and periscopes, lifting eyes
    hc = np.array((3.4, -12.4, 10.3))
    sc.cylinder(hc, Z, 1.35, 0.2, 0.08, D, k=0.05)
    sc.cylinder(hc + Z * 0.25, Z, 1.0, 0.1, 0.05, A, k=0.03)
    sc.capsule(hc + (-0.5, 0.2, 0.42), hc + (0.5, 0.2, 0.42), 0.1, None, M, k=0.02)                     # handle
    for x in (-0.9, 0.0, 0.9):
        p = hc + (x, -1.7, 0.25)
        sc.box(p, (0.36, 0.3, 0.32), 0.06, D, k=0.03)
        sc.box(p + (0, -0.31, 0.05), (0.28, 0.04, 0.16), 0.02, S["glass"], k=0.01, mat="gloss")
    for s in (-1, 1):
        for y in (-14.4, 14.8):
            sc.torus((s * 6.3, y, 10.45), X, 0.38, 0.13, colour=M, k=0.03)                             # lifting eyes
        # tow cable along the top edge of each flank, its eyes looped over pegs at the ends
        sc.capsule((s * 7.45, -12.6, 9.85), (s * 7.45, 12.0, 9.85), 0.2, None, shade(M, 0.8), k=0.04,
                   noise=(0.03, 10, 2))
        for y in (-13.3, 12.7):
            sc.torus((s * 7.45, y, 9.85), X, 0.55, 0.16, colour=shade(M, 0.8), k=0.04)
            sc.capsule((s * 7.2, y, 9.85), (s * 7.75, y, 9.85), 0.16, None, M, k=0.02)
        for y in (-6.0, 4.0):
            sc.box((s * 7.4, y, 9.85), (0.2, 0.15, 0.35), 0.04, D, k=0.02)                             # cable clips
        # ---- fenders: a stowage bin and kit on each
        for y, hw in ((-7.6, 2.4), (6.2, 2.0)):
            c = np.array((s * 9.3, y, 8.6))
            sc.box(c, (1.45, hw, 0.9), 0.12, D if y < 0 else A, k=0.06)
            sc.box(c + Z * 0.95, (1.55, hw + 0.1, 0.1), 0.05, D, k=0.03)                               # lid lip
            sc.capsule(c + (-s * 1.5, -hw + 0.4, 0.85), c + (-s * 1.5, hw - 0.4, 0.85), 0.09, None, M, k=0.02)
            for e in (-0.5, 0.5):
                sc.box(c + (s * 1.48, e * hw, 0.3), (0.06, 0.18, 0.28), 0.02, M, k=0.01)                 # latches
        sc.box((s * 9.3, -2.6, 8.15), (1.0, 1.2, 0.45), 0.1, CAN, k=0.04)                               # ammo can
        sc.box((s * 9.3, -2.6, 8.65), (0.25, 0.7, 0.08), 0.03, M, k=0.01)
        # skirts: a stiffening rib and bolts on each plate, rubber mud flaps at both ends
        for y in np.linspace(-12.0, 12.6, 5):
            sc.box((s * 11.15, y, 6.1), (0.1, 2.6, 0.16), 0.05, D, k=0.03)
            rivet_line(sc, (s * 11.18, y - 2.4, 4.9), (s * 11.18, y + 2.4, 4.9), 4, S["metal"])
        for y in (-15.6, 16.2):
            sc.box((s * 9.0, y, 6.3), (2.1, 0.12, 1.2), 0.06, TRK, k=0.04)
            rivet_line(sc, (s * 7.6, y - 0.13 * np.sign(y), 7.25), (s * 10.4, y - 0.13 * np.sign(y), 7.25), 4, M)
        # ---- nose: tow hooks, shackles and a block of spare track links on the lower nose
        sc.capsule((s * 4.6, -17.2, 4.9), (s * 4.6, -18.8, 4.6), 0.38, None, M, k=0.04)
        sc.torus((s * 4.6, -18.95, 4.55), X, 0.5, 0.14, colour=M, k=0.03)
        nv, nn = unit((0, -3.2, 3.4)), unit((0, -3.4, -3.2))  # the lower nose: up its face, and out of it
        for i in range(3):
            p = np.array((s * (1.0 + i * 1.0), -17.8, 5.3)) + nn * 0.5
            sc.box(p, (0.45, 0.9, 0.2), 0.06, TRK, axes=(X, nv), k=0.03)
            sc.box(p + nn * 0.2, (0.12, 0.25, 0.08), 0.02, M, axes=(X, nv), k=0.01)
        # ---- rear plate: tow hooks, spare links, exhaust deflectors over the caps
        sc.capsule((s * 3.8, 15.8, 6.2), (s * 3.8, 16.9, 6.2), 0.36, None, M, k=0.04)
        sc.torus((s * 3.8, 17.05, 6.2), X, 0.45, 0.13, colour=M, k=0.03)
        for i in range(3):
            sc.box((s * (0.9 + i * 0.95), 16.0, 8.4), (0.42, 0.2, 0.85), 0.06, TRK, k=0.03)
        sc.box((s * 4.6, 14.9, 10.95), (0.95, 0.8, 0.2), 0.1, D, axes=(X, unit((0, 1, 0.5))), k=0.04)
        for y in (14.6, 15.2):
            sc.box((s * 4.6, y, 11.2), (0.85, 0.06, 0.06), 0.02, M, k=0.01)
    sc.box((0, 16.15, 5.8), (0.6, 0.35, 0.5), 0.08, D, k=0.03)                                           # pintle
    sc.torus((0, 16.7, 5.8), Z, 0.45, 0.14, colour=M, k=0.03)
    pb = np.array((5.6, 16.15, 7.0))                                                                     # phone box
    sc.box(pb, (0.7, 0.3, 0.6), 0.08, D, k=0.03)
    sc.box(pb + (0, 0.32, 0.1), (0.5, 0.05, 0.35), 0.03, M, k=0.01)
    # pioneer tools on the left fender: shovel, pick and crowbar in clamps
    sc.capsule((7.6, -14.6, 7.85), (7.6, -11.2, 7.85), 0.15, None, WOOD, k=0.03)
    sc.box((7.6, -15.4, 7.8), (0.55, 0.8, 0.07), 0.05, M, k=0.03)
    sc.capsule((-7.6, 9.4, 7.85), (-7.6, 14.0, 7.85), 0.15, None, WOOD, k=0.03)
    sc.capsule((-7.6, 14.0, 7.85), (-7.6, 14.8, 8.5), 0.13, 0.08, M, k=0.03)
    sc.capsule((-7.6, 14.0, 7.85), (-7.6, 14.8, 7.4), 0.13, 0.08, M, k=0.03)
    sc.capsule((-8.4, 9.0, 7.8), (-8.4, 14.6, 7.8), 0.12, None, M, k=0.02)                             # crowbar
    for c in ((7.6, -12.0), (-7.95, 10.4), (-7.95, 13.2)):                                              # clamps
        sc.box((c[0], c[1], 7.95), (0.9, 0.12, 0.12), 0.04, D, k=0.02)
    # ---- turret: smoke dischargers on the cheeks, bins on the flanks, loader's hatch, rails, wind sensor
    for s in (-1, 1):
        smoke_rack(sc, L(s * 4.5, -3.4, 4.75), unit(-bk * 0.7 + lt * s * 0.45 + Z * 0.55), bk, 3, S)
        bc_ = L(s * 5.25, 4.6, 1.7)
        sc.box(bc_, (0.5, 1.5, 1.05), 0.1, D, axes=(lt, bk), k=0.05)
        sc.box(bc_ + lt * s * 0.52, (0.05, 1.3, 0.12), 0.02, M, axes=(lt, bk), k=0.01)
        sc.chain([L(s * 4.1, -1.8, 4.5), L(s * 4.1, -1.6, 5.05), L(s * 4.1, 1.6, 5.05), L(s * 4.1, 1.8, 4.5)],
                 [0.1] * 4, M, k=0.03)                                                                  # grab rails
        rivet_line(sc, L(s * 4.5, -3.8, 4.72), L(s * 4.5, 6.0, 4.72), 9, M)
    lh = L(2.3, 0.6, 4.75)
    sc.cylinder(lh, Z, 1.15, 0.12, 0.05, D, k=0.04)
    sc.cylinder(lh + Z * 0.15, Z, 0.85, 0.08, 0.03, A, k=0.02)
    sc.box(lh + (-bk * 1.4) + Z * 0.15, (0.4, 0.3, 0.3), 0.05, D, axes=(lt, bk), k=0.02)
    sc.box(lh - bk * 1.72 + Z * 0.2, (0.3, 0.04, 0.14), 0.02, S["glass"], axes=(lt, bk), k=0.01, mat="gloss")
    ws = L(-0.6, 5.8, 4.7)
    sc.capsule(ws, ws + Z * 2.6, 0.12, 0.1, M, k=0.02)
    sc.cylinder(ws + Z * 2.7, Z, 0.32, 0.12, 0.04, D, k=0.02)
    sc.capsule(ws + Z * 2.85, ws + Z * 2.85 + lt * 0.8, 0.07, None, M, k=0.01)
    for t in (3.6, 9.4):                                                                                 # clamp bands
        sc.torus(m + d * t, d, 0.68, 0.13, colour=D, k=0.02)
    # ---- mud thrown up over the skirts and the nose
    rng_ = np.random.default_rng(17)
    with sc.detail(0.08):
        for _ in range(70):
            x = rng_.choice((-1, 1)) * 14.0
            q = sc.surface((x, rng_.uniform(-15, 15.5), rng_.uniform(3.6, 6.2)), (-np.sign(x), 0, 0), reach=5)
            if q is not None:
                sc.ellipsoid(q, (0.12, rng_.uniform(0.3, 0.8), rng_.uniform(0.2, 0.5)), MUD, k=0.1)
        for _ in range(20):
            q = sc.surface((rng_.uniform(-6, 6), -23.0, rng_.uniform(3.8, 5.6)), (0, 1, 0), reach=8)
            if q is not None:
                sc.ellipsoid(q, (rng_.uniform(0.3, 0.7), 0.12, rng_.uniform(0.2, 0.4)), MUD, k=0.1)


def ma_jeep(sc):
    """Marine utility truck: flat slab-sided tub, flat fenders sandbagged against mines, a pedestal machine gun
    with a smart sight, radio, rolled net on the bonnet, jerrycans and a spare on the tailgate."""
    S = STYLE["mr"]
    mr_materials(sc)
    A, D = S["body"], S["dark"]
    r, w = 3.0, 2.2
    WY = (-10.5, 9.5)
    for x in (-6.6, 6.6):
        for y in WY:
            tyre(sc, (x, y, wheel_z(r)), r, w, S)
    running_gear(sc, 5.8, WY, wheel_z(r), 4.4, S)
    body_box(sc, (0, 0, 5.6), (5.0, 13.0, 1.8), 0.2, A, k=0.12)                                        # tub
    body_box(sc, (0, -9.2, 7.6), (4.6, 3.8, 0.35), 0.12, A, k=0.1)                                     # flat bonnet
    # footwells: the tub is hollowed down to a floor in front of each seat (the front one running on under the
    # dash), so seated legs drop into the truck instead of sinking into a solid deck
    for c, h in (((0, -4.2, 6.6), (4.3, 1.5, 1.4)),          # front: open between dash and seats
                 ((0, -6.3, 5.9), (4.2, 1.0, 0.7)),          # front: on under the dash
                 ((0, 2.3, 6.6), (4.3, 1.4, 1.4))):          # rear: in front of the gunner's stool
        sc.box(c, h, 0.25, None, op="s", k=0.1)
    for y0, y1 in ((-7.1, -2.9), (1.0, 3.6)):                                                           # rubber mats
        sc.box((0, (y0 + y1) / 2, 5.27), (4.15, (y1 - y0) / 2, 0.08), 0.05, D, k=0.05)
    sc.box((0, -5.75, 7.75), (4.6, 0.22, 0.45), 0.1, D, k=0.05)                                         # dash panel
    sc.box((0, -13.1, 5.9), (4.2, 0.2, 1.4), 0.1, D, k=0.06)                                           # grille
    for x in np.linspace(-3.6, 3.6, 9):
        if abs(x) < 2.8:
            sc.box((x, -13.3, 5.9), (0.12, 0.08, 1.1), 0.03, S["metal"], k=0.02)
    for s in (-1, 1):
        lamp(sc, (s * 3.4, -13.25, 6.3), (0, -1, 0), 0.5, S)
        for y in WY:
            sc.box((s * 6.5, y, 6.4), (1.7, 3.5, 0.18), 0.08, A, k=0.08)                                # flat fenders
        sandbag_row(sc, (s * 6.5, -13.4, 6.58), (s * 6.5, -7.6, 6.58), 2, seed=10 + s)                  # mine sandbags
        sc.box((s * 5.04, -1.0, 5.6), (0.06, 1.8, 1.2), 0.03, D, k=0.02)                                 # door-gap panel
        rivet_line(sc, (s * 5.06, -12.4, 7.0), (s * 5.06, 12.4, 7.0), 14, S["metal"])
        sc.box((s * 2.4, -1.6, 7.7), (1.5, 1.4, 0.4), 0.3, MRM["WEB"], k=0.1)                            # seats
        sc.box((s * 2.4, -0.3, 8.9), (1.5, 0.35, 1.3), 0.3, MRM["WEB"], k=0.1)
        sc.capsule((s * 4.6, 3.6, 7.2), (s * 4.2, 3.6, 12.4), 0.26, None, S["metal"], k=0.05)            # roll bar
        sc.box((s * 4.4, 13.05, 6.4), (0.6, 0.08, 0.2), 0.03, S["accent"], k=0.02, mat="glow")         # tail lights
    sc.capsule((-4.2, 3.6, 12.4), (4.2, 3.6, 12.4), 0.26, None, S["metal"], k=0.05)
    sc.box((0, -5.9, 9.3), (4.6, 0.18, 1.5), 0.08, A, k=0.06)                                         # windscreen frame
    for s in (-1, 1):
        sc.box((s * 2.15, -6.1, 9.5), (1.85, 0.06, 1.0), 0.05, S["glass"], k=0.02)
    net_roll(sc, (-3.6, -10.4, 8.6), (3.6, -10.4, 8.6), 0.85, seed=2)
    sc.box((0, 3.6, 7.6), (4.4, 3.4, 0.4), 0.3, MRM["WEB"], k=0.1)                                     # rear bench
    rc = np.array((2.8, 9.6, 8.4))                                                                      # radio + whip
    sc.box(rc, (1.3, 1.1, 1.1), 0.15, D, k=0.06)
    sc.box(rc + (0, -1.12, 0.3), (0.9, 0.06, 0.4), 0.03, S["metal"], k=0.02)
    sc.sphere(rc + (-0.7, -1.12, -0.4), 0.16, S["accent"], k=0.02, mat="glow")
    sc.capsule(rc + (0.9, 0.6, 1.0), rc + (1.2, 1.6, 14.0), 0.13, 0.05, S["metal"], k=0.03)
    post = np.array((-1.0, 6.4, 7.2))                                                                   # pedestal gun
    g = post + (0, 0, 5.0)
    sc.capsule(post, g - (0, 0, 0.3), 0.36, 0.3, S["metal"], k=0.05)
    sc.cylinder(post + (0, 0, 0.2), ZUP, 1.0, 0.2, 0.08, S["metal"], k=0.04)
    d = aim(0.6, 0.06)
    dv = np.cross(d, ZUP)
    sc.box(g, (0.5, 1.6, 0.55), 0.1, S["metal"], axes=(dv, d), k=0.05)                                  # receiver
    sc.box(g - d * 2.2 - ZUP * 0.15, (0.36, 0.9, 0.5), 0.1, D, axes=(dv, d), k=0.04)                   # stock
    sc.capsule(g + d * 1.4, g + d * 7.4, 0.32, None, S["metal"], k=0.03)
    sc.cylinder(g + d * 3.2, d, 0.46, 1.2, 0.05, S["metal"], k=0.03)                                   # barrel jacket
    sc.cylinder(g + d * 7.4, d, 0.44, 0.4, 0.05, S["metal"], k=0.03)
    sc.box(g + dv * 0.8 - ZUP * 0.1, (0.38, 0.6, 0.46), 0.05, CAN, axes=(dv, d), k=0.03)                 # ammo can
    sg = g + ZUP * 0.7 + d * 0.3
    sc.box(sg, (0.25, 0.55, 0.25), 0.06, D, axes=(dv, d), k=0.03)                                      # smart sight
    sc.sphere(sg + d * 0.58, 0.17, S["accent"], k=0.02, mat="glow")
    spare(sc, (-2.8, 13.65, 5.8), 2.4, 1.6, S)
    can_rack(sc, [(0.9, 13.45, 5.6), (3.1, 13.45, 5.6)], CAN, (0, 1, 0))
    mr_camo(sc, (0, 0, 6), 11, 26, 12)
    ground_cut(sc)
    return _beast_fig({"head": sg + d * 0.58})


def ma_apc(sc):
    """Marine tracked carrier: a riveted aluminium box with a trim vane on the glacis, sandbagged roof, a shielded
    cupola gun, jerrycans either side of the ramp and a rolled net."""
    S = STYLE["mr"]
    mr_materials(sc)
    A, D = S["body"], S["dark"]
    r, w = 3.0, 2.8
    for x in (-7.2, 7.2):
        track(sc, x, -14.0, 14.0, r, w, S, n=5)
    body_box(sc, (0, 1.0, 9.0), (6.6, 14.6, 3.8), 0.25, A, k=0.12)                                    # box hull
    sc.box((0, -15.6, 6.6), (6.5, 1.8, 2.2), 0.2, A, k=0.12)                                           # nose filler
    ga, gb = np.array((0, -18.0, 6.0)), np.array((0, -13.4, 12.8))
    gn = slab(sc, ga, gb, 6.6, 0.4, A, inset=3.0, k=0.12)                                              # glacis
    slab(sc, (0, -15.6, 4.0), (0, -18.0, 6.0), 6.4, 0.4, D, inset=2.0, k=0.12)                          # lower nose
    gv = unit(gb - ga)
    slab(sc, ga + gv * 1.2 + gn * 0.45, ga + gv * 6.0 + gn * 0.45, 6.0, 0.16, D, k=0.04)               # trim vane
    for t in (1.6, 5.6):
        rivet_line(sc, ga + gv * t + gn * 0.66 - X * 5.6, ga + gv * t + gn * 0.66 + X * 5.6, 9, S["metal"])
    for s in (-1, 1):
        lamp(sc, ga + gv * 0.6 + gn * 0.5 + X * s * 5.0, gn, 0.45, S)
        sc.box((s * 7.2, 0.0, 6.45), (1.6, 15.0, 0.18), 0.08, D, k=0.08)                               # track shelves
        for i, y in enumerate((-8.0, -2.5, 3.0, 8.5)):
            plate(sc, (s * 6.65, y, 9.6), (2.3, 1.8), (s, 0, 0), D, rivets=S["metal"])                  # armour pads
        rivet_line(sc, (s * 6.68, -12.6, 12.2), (s * 6.68, 15.0, 12.2), 18, S["metal"])
        rivet_line(sc, (s * 6.68, -12.6, 6.4 + 0.6), (s * 6.68, 15.0, 7.0), 18, S["metal"])
        sandbag_row(sc, (s * 5.3, 1.0, 12.8), (s * 5.3, 14.4, 12.8), 6, seed=20 + s)                    # roof sandbags
        can_rack(sc, [(s * 5.6, 16.0, 8.4)], CAN, (0, 1, 0))                                           # cans by the ramp
        sc.box((s * 5.6, 16.0, 6.85), (1.3, 0.7, 0.15), 0.04, S["metal"], k=0.03)
        sc.box((s * 5.8, 15.65, 11.6), (0.5, 0.1, 0.25), 0.03, S["accent"], k=0.02, mat="glow")
        sc.cylinder((s * 5.4, 15.0, 13.1), ZUP, 0.35, 0.3, 0.08, D, k=0.04)                             # antennas
        sc.capsule((s * 5.4, 15.0, 13.3), (s * 5.6, 15.4, 22.0 if s < 0 else 18.0), 0.13, 0.05, S["metal"], k=0.03)
    sc.box((0, 15.8, 8.6), (4.6, 0.25, 3.4), 0.12, D, k=0.06)                                         # ramp
    sc.capsule((-4.4, 16.0, 5.4), (4.4, 16.0, 5.4), 0.3, None, S["metal"], k=0.04)
    sc.box((-1.6, 16.05, 9.0), (1.2, 0.08, 2.2), 0.05, A, k=0.02)                                     # door
    sc.box((0, 7.6, 12.95), (3.6, 4.4, 0.2), 0.08, D, k=0.04)                                         # cargo hatch
    net_roll(sc, (-5.2, -12.0, 13.6), (5.2, -12.0, 13.6), 0.95, seed=6)
    sc.capsule((5.6, -15.8, 9.0), (5.6, -12.6, 12.8), 0.55, 0.55, D, k=0.08)                          # exhaust run
    sc.box((-3.2, -9.0, 13.1), (1.4, 1.0, 0.4), 0.1, D, k=0.05)                                        # driver's hatch
    sc.box((-3.2, -10.02, 13.2), (1.0, 0.06, 0.15), 0.03, S["glass"], k=0.02)
    sd = np.array((3.6, -4.0, 13.2))                                                                    # sensor dome
    sc.sphere(sd, 1.0, D, k=0.1)
    sc.sphere(sd + (0, -0.85, 0.3), 0.25, S["accent"], k=0.02, mat="glow")
    d = aim(0.5)
    cu = np.array((-1.4, -3.0, 13.3))                                                                  # shielded cupola
    sc.cylinder(cu, ZUP, 1.9, 0.6, 0.15, D, k=0.08)
    fw = unit((d[0], d[1], 0))
    lt = np.cross(ZUP, fw)
    sc.box(cu + fw * 1.75 + ZUP * 1.7, (1.9, 0.12, 1.3), 0.06, A, axes=(lt, fw), k=0.05)               # gun shield
    for s in (-1, 1):
        dn = unit(-fw * 0.7 + lt * s * 0.7)
        sc.box(cu + fw * 1.75 + lt * s * 1.8 + ZUP * 1.7 + dn * 0.95, (1.0, 0.12, 1.1), 0.06, A,
               axes=(dn, np.cross(ZUP, dn)), k=0.05)
    g = cu + ZUP * 2.0
    sc.capsule(cu, g, 0.3, None, S["metal"], k=0.04)
    dv = np.cross(d, ZUP)
    sc.box(g, (0.55, 1.5, 0.55), 0.1, S["metal"], axes=(dv, d), k=0.04)
    sc.capsule(g + d * 0.9, g + d * 7.2, 0.32, None, S["metal"], k=0.03)
    sc.cylinder(g + d * 2.6, d, 0.46, 1.1, 0.05, S["metal"], k=0.03)
    sc.cylinder(g + d * 7.2, d, 0.44, 0.35, 0.05, S["metal"], k=0.03)
    sc.box(g + dv * 0.85, (0.38, 0.6, 0.46), 0.05, CAN, axes=(dv, d), k=0.03)
    mr_camo(sc, (0, 0, 9), 14, 40, 13, zmin=5.0)
    ground_cut(sc)
    return _beast_fig({"head": g + d * 1.0 + ZUP * 0.5})


def ma_car(sc):
    """Marine command car: flat-panel 4x4 with a canvas tilt over the cab and bed, spare wheel on the bonnet,
    sandbagged wings, pioneer tools on the flank, a camo net on the roof and a telescopic sensor mast."""
    S = STYLE["mr"]
    mr_materials(sc)
    A, D = S["body"], S["dark"]
    TILT = MRM["WEB"]
    r, w = 2.8, 2.0
    WY = (-10.5, 9.5)
    for x in (-6.0, 6.0):
        for y in WY:
            tyre(sc, (x, y, wheel_z(r)), r, w, S)
    running_gear(sc, 5.2, WY, wheel_z(r), 4.2, S)
    body_box(sc, (0, 0, 5.4), (4.9, 13.6, 1.6), 0.15, A, k=0.12)                                       # lower body
    body_box(sc, (0, 4.0, 7.6), (4.9, 9.6, 0.8), 0.12, A, k=0.1)                                       # waist
    body_box(sc, (0, -9.4, 7.4), (3.4, 4.0, 0.5), 0.12, A, k=0.1)                                       # bonnet
    sc.box((0, -13.75, 5.6), (3.2, 0.25, 1.4), 0.08, D, k=0.05)                                        # mesh grille
    for x in np.linspace(-2.7, 2.7, 7):
        sc.box((x, -13.98, 5.6), (0.07, 0.06, 1.25), 0.02, S["metal"], k=0.01)
    for z in np.linspace(4.5, 6.7, 4):
        sc.box((0, -13.98, z), (3.0, 0.06, 0.07), 0.02, S["metal"], k=0.01)
    sc.box((0, -13.9, 3.9), (5.4, 0.45, 0.55), 0.12, S["metal"], k=0.05)                                # bumper
    for s in (-1, 1):
        sc.box((s * 5.6, -9.6, 7.0), (1.6, 4.2, 0.6), 0.15, A, k=0.1)                                   # front wings
        sc.box((s * 5.6, 9.5, 6.55), (1.3, 3.4, 0.3), 0.1, A, k=0.08)                                   # rear arches
        lamp(sc, (s * 5.4, -13.7, 6.6), (0, -1, 0), 0.55, S)
        sandbag_row(sc, (s * 5.6, -13.2, 7.6), (s * 5.6, -6.6, 7.6), 2, seed=30 + s)
        sc.box((s * 4.93, -2.6, 5.4), (0.06, 2.0, 1.3), 0.03, D, k=0.02)                                 # door panel
        rivet_line(sc, (s * 4.98, -4.4, 6.9), (s * 4.98, 13.0, 6.9), 12, S["metal"])
        sc.box((s * 4.75, -2.4, 10.6), (0.08, 1.6, 1.0), 0.05, S["glass"], k=0.02)                        # side screens
        sc.box((s * 4.4, 13.65, 6.5), (0.5, 0.08, 0.2), 0.03, S["accent"], k=0.02, mat="glow")
    sc.box((0, -5.0, 9.4), (4.6, 0.2, 1.8), 0.08, A, k=0.06)                                           # windscreen frame
    for s in (-1, 1):
        sc.box((s * 2.15, -5.22, 9.6), (1.85, 0.06, 1.2), 0.05, S["glass"], k=0.02)
    body_box(sc, (0, 4.2, 10.6), (4.7, 9.2, 2.8), 0.8, TILT, k=0.15, noise=(0.03, 5, 1))               # canvas tilt
    sc.box((0, 10.2, 10.6), (4.05, 3.9, 2.2), 0.35, None, op="s", k=0.1)                               # open rear of the tilt
    for c_, h_ in (((1.6, 10.6, 9.3), (1.3, 1.1, 0.9)), ((-1.5, 11.6, 9.1), (1.1, 0.9, 0.7)),
                   ((-1.3, 9.0, 9.0), (0.9, 1.0, 0.6))):  # cargo in the bed
        sc.box(c_, h_, 0.1, MRM["OLIVE"] if c_[0] > 0 else S["dark"], k=0.06)
    for y in (-1.2, 3.2, 7.6, 12.0):
        sc.box((0, y, 13.38), (3.9, 0.16, 0.1), 0.05, shade(TILT, 0.8), k=0.03)                         # hoops
        for s in (-1, 1):
            sc.box((s * 4.7, y, 10.8), (0.1, 0.16, 2.0), 0.05, shade(TILT, 0.8), k=0.03)
    spare(sc, (0, -9.2, 8.25), 2.3, 1.2, S, n=(0, 0.12, 1))                                           # spare on the bonnet
    camo_net(sc, (0.8, 5.2, 13.8), (3.0, 4.6, 0.6), seed=5)
    sc.capsule((-4.95, -4.0, 6.4), (-4.95, 4.0, 5.6), 0.16, None, "#6e4524", k=0.03)                  # pick handle
    sc.box((-5.0, 4.4, 6.0), (0.14, 0.35, 1.0), 0.05, S["metal"], k=0.03)
    sc.capsule((-4.95, -4.0, 4.7), (-4.95, 3.0, 4.7), 0.16, None, "#6e4524", k=0.03)                  # shovel
    sc.box((-5.0, -5.0, 4.7), (0.12, 1.0, 0.55), 0.1, S["metal"], k=0.03)
    for y in (-1.0, 3.0):
        sc.box((-4.97, y, 5.6), (0.14, 0.2, 1.1), 0.03, S["metal"], k=0.02)                            # clamps
    mast = np.array((-3.2, 11.0, 13.2))                                                                 # sensor mast
    sc.cylinder(mast, ZUP, 0.55, 0.4, 0.1, D, k=0.05)
    sc.capsule(mast, mast + ZUP * 5.0, 0.3, 0.22, S["metal"], k=0.04)
    sc.capsule(mast + ZUP * 5.0, mast + ZUP * 8.0, 0.2, 0.16, S["metal"], k=0.03)
    hd = mast + ZUP * 8.6
    sc.box(hd, (1.0, 0.55, 0.55), 0.15, D, k=0.05)
    sc.sphere(hd + (-0.4, -0.55, 0), 0.22, S["accent"], k=0.02, mat="glow")
    sc.sphere(hd + (0.4, -0.55, 0), 0.22, S["glass"], k=0.02, mat="gloss")
    can_rack(sc, [(-2.6, 14.0, 5.6), (-0.4, 14.0, 5.6)], CAN, (0, 1, 0))
    sc.box((2.8, 14.0, 5.0), (1.4, 0.5, 1.4), 0.12, D, k=0.05)                                         # tool locker
    mr_camo(sc, (0, 0, 6), 12, 30, 14, zmin=3.0)
    ground_cut(sc)
    return _beast_fig({"head": hd})


def ma_tanker(sc):
    """Marine 6x6 fuel truck: slab-sided elliptical tank with ribs, hard cab with a canvas roof, flat fenders with
    sandbags, a jerrycan rack and spare behind the cab, a rolled net on the roof."""
    S = STYLE["mr"]
    mr_materials(sc)
    A, D = S["body"], S["dark"]
    r, w = 3.2, 2.4
    WY = (-15.5, 8.5, 14.0)
    for x in (-7.0, 7.0):
        for y in WY:
            tyre(sc, (x, y, wheel_z(r)), r, w, S)
    running_gear(sc, 6.0, WY, wheel_z(r), 4.6, S)
    sc.box((0, -2.0, 4.6), (4.4, 20.5, 0.6), 0.2, D, k=0.1)                                            # chassis
    tc = np.array((0, 6.2, 10.4))
    sc.box(tc, (5.2, 10.0, 4.0), 1.8, A, k=0.15)                                                      # tank
    for y in (-2.0, 3.0, 9.0, 14.6):
        sc.box((0, y, 5.6), (4.6, 0.5, 1.0), 0.1, D, k=0.08)                                           # cradles
    for y in (0.0, 6.2, 12.4):
        sc.box(tc + (0, y - 6.2, 0), (5.35, 0.25, 4.15), 1.9, D, k=0.05)                                # ribs
    for s in (-1, 1):
        rivet_line(sc, tc + (s * 5.25, -9.0, -2.0), tc + (s * 5.25, 9.0, -2.0), 16, S["metal"])
        p = tc + (s * 5.22, -4.0, 0.4)
        sc.box(p, (0.08, 1.1, 1.1), 0.04, S["mark"], axes=(X, unit((0, 1, 1))), k=0.02)              # flammable diamond
        sc.box(p + (s * 0.06, 0, 0), (0.05, 0.7, 0.7), 0.03, S["accent"], axes=(X, unit((0, 1, 1))), k=0.02)
    for y in (-2.0, 3.0, 9.0):
        sc.cylinder(tc + (0, y, 4.05), ZUP, 1.0, 0.3, 0.12, D, k=0.05)                                  # manholes
    sc.box(tc + (0, 0, 4.1), (0.9, 9.2, 0.14), 0.03, S["metal"], k=0.02)                              # catwalk
    sc.box((-0.6, 16.5, 9.0), (2.2, 0.5, 2.0), 0.15, D, k=0.06)                                       # valve cabinet
    sc.box((-0.6, 17.02, 9.0), (0.05, 0.06, 1.8), 0.02, S["metal"], k=0.01)
    for z in np.linspace(7.0, 13.0, 5):
        sc.capsule((2.4, 16.6, z), (3.6, 16.6, z), 0.1, None, S["metal"], k=0.02)                    # ladder
    for x in (2.4, 3.6):
        sc.capsule((x, 16.7, 6.4), (x, 16.6, 13.6), 0.12, None, S["metal"], k=0.02)
        for z in (8.0, 12.0):
            sc.capsule((x, 16.7, z), (x, 15.8, z), 0.11, None, S["metal"], k=0.02)
    cab = np.array((0, -13.4, 9.8))
    sc.box((0, -14.5, 5.6), (4.6, 5.5, 0.6), 0.1, D, k=0.08)                                          # cab sub-frame
    body_box(sc, cab, (5.0, 2.8, 3.6), 0.25, A, k=0.12)                                               # cab
    body_box(sc, cab + (0, 0, 3.75), (5.15, 2.95, 0.45), 0.35, MRM["WEB"], k=0.1, noise=(0.03, 5, 1))  # canvas roof
    body_box(sc, (0, -19.6, 7.6), (3.8, 3.6, 1.6), 0.3, A, k=0.12)                                    # bonnet
    sc.box((0, -23.3, 7.4), (3.4, 0.2, 1.5), 0.08, D, k=0.05)                                         # grille
    for x in np.linspace(-2.8, 2.8, 8):
        sc.box((x, -23.55, 7.4), (0.1, 0.08, 1.3), 0.02, S["metal"], k=0.01)
    sc.box((0, -23.6, 5.4), (5.6, 0.5, 0.6), 0.12, S["metal"], k=0.05)                                 # bumper
    for s in (-1, 1):
        sc.box((s * 3.5, -22.0, 5.2), (0.4, 1.8, 0.5), 0.1, D, k=0.05)
        wz = wheel_z(r)  # curved mudguard hugging the front wheel, bracketed to the cab sub-frame
        Rg = r + 0.55
        for ang in np.linspace(-1.05, 1.05, 13):  # overlapping plates laid round the top of the tyre
            tg = np.array([0, np.cos(ang), -np.sin(ang)])
            sc.box((s * 7.0, -15.5 + Rg * np.sin(ang), wz + Rg * np.cos(ang)), (w / 2 + 0.3, 0.5, 0.14), 0.06, A,
                   axes=(X, tg), k=0.06)
        sc.box((s * 5.0, -15.5, wz + r + 0.25), (1.4, 0.8, 0.22), 0.08, D, k=0.06)                      # guard bracket
        lamp(sc, (s * 3.0, -23.3, 8.4), (0, -1, 0), 0.6, S)
        sc.box((s * 2.3, -16.2, 11.4), (1.9, 0.08, 1.2), 0.05, S["glass"], k=0.02)                      # split screen
        sc.box((s * 5.02, -13.6, 11.2), (0.08, 1.6, 1.0), 0.05, S["glass"], k=0.02)                     # side windows
        sc.box((s * 5.03, -13.0, 8.2), (0.06, 2.0, 1.4), 0.03, D, k=0.02)                                # door outline
        sc.box((s * 5.45, -12.0, 6.2), (0.6, 0.6, 0.12), 0.04, S["metal"], k=0.03)                      # step
        sc.capsule(cab + (s * 5.0, -2.5, 1.2), cab + (s * 6.2, -2.8, 1.4), 0.1, None, S["metal"], k=0.02)  # mirrors
        sc.box(cab + (s * 6.3, -2.8, 1.0), (0.15, 0.4, 0.7), 0.1, D, k=0.02)
        can_rack(sc, [(s * 3.3, -8.6, 6.8), (s * 3.3, -6.4, 6.8)], CAN, (s, 0, 0))  # cans on the deck behind the cab
        sc.box((s * 3.8, 18.5, 4.8), (0.6, 0.1, 0.25), 0.03, S["accent"], k=0.02, mat="glow")
    spare(sc, (0, -9.9, 8.8), 2.6, 1.6, S)
    net_roll(sc, (-4.0, -13.0, 14.4), (4.0, -13.0, 14.4), 0.9, seed=9)
    sc.cylinder((3.6, -12.0, 13.95), ZUP, 0.3, 0.2, 0.06, D, k=0.04)                                   # whip antenna
    sc.capsule((3.6, -12.0, 14.0), (3.9, -11.4, 22.0), 0.12, 0.05, S["metal"], k=0.03)
    _ma_tanker_kit(sc, S, cab)
    mr_camo(sc, (0, -2, 9), 16, 46, 15, zmin=4.0)
    ground_cut(sc)
    return _beast_fig({"head": np.array((0, -23.6, 7.6))})


def _ma_tanker_kit(sc, S, cab):
    """The Marine fuel truck's relief, mostly at the front: a tubular brush guard over the grille and wire cages
    on the lamps, a winch with its cable and hook on the bumper, tow shackles, a number plate and convoy markers,
    bonnet hinge, louvres and latches, armoured visors propped open over the split screen with wipers below, a
    searchlight on the cab roof; along the sides, lockers and extinguishers under the tank, then mud."""
    A, D, M = S["body"], S["dark"], S["metal"]
    MUD = "#4a3a26"
    Z = ZUP
    # brush guard: uprights from the bumper to a top rail ahead of the grille, a mid rail, braces back
    yb = -24.35
    for x in (-4.3, -1.9, 1.9, 4.3):
        sc.capsule((x, -23.9, 5.6), (x, yb, 9.4), 0.2, None, M, k=0.04)
    sc.capsule((-4.3, yb, 9.4), (4.3, yb, 9.4), 0.2, None, M, k=0.04)
    sc.capsule((-4.3, yb + 0.15, 7.9), (4.3, yb + 0.15, 7.9), 0.16, None, M, k=0.04)
    for s in (-1, 1):
        sc.capsule((s * 4.3, yb, 9.4), (s * 3.4, -22.6, 9.1), 0.16, None, M, k=0.04)                     # braces
        # wire cage over each headlamp
        lc = np.array((s * 3.0, -23.3, 8.4))
        for dx in (-0.35, 0.35):
            sc.capsule(lc + (dx, -0.55, -0.75), lc + (dx, -0.55, 0.75), 0.07, None, M, k=0.02)
        sc.capsule(lc + (-0.8, -0.55, 0), lc + (0.8, -0.55, 0), 0.07, None, M, k=0.02)
        sc.torus((s * 4.7, -24.2, 4.95), X, 0.45, 0.14, colour=M, k=0.03)                                # shackles
        sc.box((s * 3.6, -22.95, 9.3), (0.35, 0.2, 0.18), 0.05, D, k=0.02)                              # convoy markers
        sc.box((s * 3.6, -23.16, 9.3), (0.22, 0.04, 0.08), 0.02, S["accent"], k=0.01, mat="glow")
        for y in np.linspace(-21.6, -17.4, 6):                                                          # bonnet louvres
            sc.box((s * 3.85, y, 8.0), (0.08, 0.16, 0.75), 0.03, D, axes=(X, unit((0, 1, 0.35))), k=0.02)
        sc.box((s * 3.9, -19.6, 8.95), (0.1, 0.35, 0.18), 0.03, M, k=0.02)                               # latches
        # armoured visor propped open over each half of the split screen, a wiper on the glass below
        hg = np.array((s * 2.3, -16.3, 12.75))
        v = unit((0, -1, 0.45))
        sc.capsule(hg - X * 1.95, hg + X * 1.95, 0.14, None, M, k=0.03)                                 # hinge
        sc.box(hg + v * 0.95, (1.95, 0.95, 0.09), 0.05, A, axes=(X, v), k=0.03)
        sc.capsule((s * 2.3 - s * 0.2, -16.3, 10.3), (s * 2.3 + s * 1.2, -16.3, 11.6), 0.06, None, D, k=0.02)
        # lockers slung under the tank between the axles, an extinguisher strapped to the front of each
        lk = np.array((s * 4.9, 0.5, 4.9))
        sc.box(lk, (0.7, 3.0, 0.9), 0.1, D, k=0.05)
        sc.capsule(lk + (s * 0.72, -2.6, 0.75), lk + (s * 0.72, 2.6, 0.75), 0.08, None, M, k=0.02)
        for y in (-1.4, 1.4):
            sc.box(lk + (s * 0.72, y, 0.0), (0.06, 0.18, 0.28), 0.02, M, k=0.01)
        ex = lk + (0, -3.25, 0.3)
        sc.capsule(ex - Z * 0.7, ex + Z * 0.6, 0.38, None, S["mark"], k=0.04)
        sc.capsule(ex + Z * 0.7, ex + Z * 1.0 + (0, -0.3, 0), 0.12, None, M, k=0.02)
        for z in (-0.3, 0.3):
            sc.torus(ex + Z * z, Z, 0.4, 0.06, colour=M, k=0.01)
    # winch on the bumper: drum between the inner uprights, cable to a fairlead, hook hung on the guard
    wd = np.array((0, -24.4, 5.4))
    sc.box(wd + (0, 0.25, -0.2), (1.6, 0.4, 0.45), 0.08, D, k=0.03)
    sc.cylinder(wd, X, 0.55, 1.1, 0.08, M, k=0.03)
    for dx in (-1.25, 1.25):
        sc.cylinder(wd + X * dx, X, 0.75, 0.12, 0.04, D, k=0.02)
    for dx in np.linspace(-0.9, 0.9, 6):
        sc.torus(wd + X * dx, X, 0.58, 0.1, colour=shade(M, 0.75), k=0.02)
    sc.chain([wd + (0.3, -0.5, 0.2), wd + (0.4, -0.9, 0.9), wd + (0.6, -0.95, 2.4)], [0.1] * 3, shade(M, 0.75),
             k=0.02)
    sc.torus(wd + (0.6, -0.95, 2.7), X, 0.3, 0.09, colour=M, k=0.02)                                    # hook
    sc.box((0, -23.7, 6.3), (1.2, 0.06, 0.32), 0.03, S["mark"], k=0.01)                                # number plate
    for x in np.linspace(-0.8, 0.8, 5):
        sc.box((x, -23.77, 6.3), (0.07, 0.03, 0.18), 0.01, D, k=0.005)
    sc.box((0, -19.6, 9.25), (0.18, 3.5, 0.1), 0.05, D, k=0.02)                                        # bonnet hinge
    sc.capsule((-1.0, -22.8, 9.2), (-1.0, -22.8, 9.6), 0.25, 0.32, D, k=0.04)                         # horn
    # searchlight on the cab roof, front left
    sp = cab + (-4.0, -2.0, 4.2)
    sc.cylinder(sp, Z, 0.45, 0.25, 0.08, D, k=0.04)
    sc.capsule(sp, sp + Z * 1.0, 0.18, None, M, k=0.03)
    searchlight(sc, sp + Z * 1.6, unit((0.1, -1, -0.05)), S, 0.8)
    rng_ = np.random.default_rng(19)
    with sc.detail(0.08):
        for _ in range(40):  # mud up the bumper, guard and the lower cab
            q = sc.surface((rng_.uniform(-6, 6), -28.0, rng_.uniform(3.8, 6.4)), (0, 1, 0), reach=8)
            if q is not None:
                sc.ellipsoid(q, (rng_.uniform(0.3, 0.7), 0.12, rng_.uniform(0.2, 0.4)), MUD, k=0.1)
        for _ in range(60):
            x = rng_.choice((-1, 1)) * 12.0
            q = sc.surface((x, rng_.uniform(-19, 16), rng_.uniform(3.6, 6.0)), (-np.sign(x), 0, 0), reach=6)
            if q is not None:
                sc.ellipsoid(q, (0.12, rng_.uniform(0.3, 0.7), rng_.uniform(0.2, 0.45)), MUD, k=0.1)


# ---------------------------------------------------------------- cult helpers
BANNER, INK = "#5e1b20", "#3a2a20"


def ct_materials(sc):
    materials(sc, STYLE["ct"])
    sc.material("metal", CTC["BRASS"], CTC["BRASS_DK"], CTC["IRON"])
    sc.material("glow", CTC["FLAME"], CTC["SIGIL"])
    sc.material("gloss", CTC["MASK"], CTC["SEAL"], shade(CTC["SEAL"], 0.7))
    sc.material("satin", CTC["WAX"], CTC["UNDER"], CTC["ROBE"])
    sc.material("matte", BANNER, CTC["PARCH"], "#8a8480")


def candle(sc, p, h=1.0, r=0.38, seed=0, dish=True):
    """A lit wax candle standing on p (a point on a flat top), dribbles of wax down its side, in a brass dish."""
    p = np.asarray(p, float)
    rng = np.random.default_rng(seed)
    if dish:
        sc.cylinder(p + (0, 0, 0.02), ZUP, r * 1.8, 0.12, 0.05, CTC["BRASS"], k=0.04)
    sc.cylinder(p + (0, 0, 0.1 + h / 2), ZUP, r, h / 2, 0.08, CTC["WAX"], k=0.05)
    for a in rng.uniform(0, 2 * np.pi, 2):
        o = np.array((np.cos(a), np.sin(a), 0))
        sc.capsule(p + o * r * 0.9 + (0, 0, 0.1 + h * 0.95), p + o * r * 1.02 + (0, 0, 0.1 + h * rng.uniform(0.2, 0.6)),
                   0.1, 0.13, CTC["WAX"], k=0.04)
    sc.capsule(p + (0, 0, 0.05 + h), p + (0, 0, 0.2 + h + 0.75), 0.18, 0.03, CTC["FLAME"], k=0.05, mat="glow")


def candles(sc, p, n, seed=0, spread=0.9):
    """A cluster of candles of mixed heights standing in a shared puddle of wax."""
    p = np.asarray(p, float)
    rng = np.random.default_rng(seed)
    sc.ellipsoid(p, (spread + 0.5, spread + 0.5, 0.22), CTC["WAX"], k=0.1)
    for i in range(n):
        a = i * 2.4 + seed
        q = p + np.array((np.cos(a), np.sin(a), 0)) * spread * (0.0 if i == 0 else rng.uniform(0.5, 1.0))
        candle(sc, q, rng.uniform(0.7, 1.9), rng.uniform(0.28, 0.4), seed + i, dish=False)


def vseal(sc, start, d, seed=0, s=1.7):
    """Purity seal at vehicle scale: red wax pressed onto whatever the probe from start along d hits, parchment
    strips of script hanging from it."""
    d = unit(d)
    q = sc.surface(np.asarray(start, float), d, reach=8)
    if q is None:
        return
    side = unit(np.cross(d, ZUP)) if abs(d[2]) < 0.9 else X
    rng = np.random.default_rng(seed + 5)
    for s_ in (-0.22, 0.22):
        ln = rng.uniform(0.45, 0.75) * s
        top = q + side * s_ * s
        sc.box(top - ZUP * ln - d * 0.02, (0.15 * s, ln, 0.08), 0.03, CTC["PARCH"], axes=(side, ZUP), k=0.03)
        for z in np.arange(0.35 * s, 2 * ln - 0.15, 0.3):  # lines of tiny script
            sc.point(top - ZUP * z - d * 0.11, INK)
    sc.cylinder(q - d * 0.05 * s, d, 0.45 * s, 0.14 * s, 0.08, CTC["SEAL"], k=0.06, noise=(0.03, 6, 0))
    sc.torus(q - d * 0.2 * s, d, 0.24 * s, 0.06 * s, colour=shade(CTC["SEAL"], 0.7), k=0.02)


def eye_sigil(sc, start, d, s=1.0, up=ZUP):
    """The Ninth Eye painted on in bone and red: probed onto the surface hit from start along d."""
    d = unit(d)
    q = sc.surface(np.asarray(start, float), d, reach=8)
    if q is None:
        return
    n = -d
    u = np.cross(np.asarray(up, float), n)
    u = unit(u) if np.linalg.norm(u) > 0.1 else perp_frame(n)[0]
    v = np.cross(n, u)
    sc.ellipsoid(q, (1.0 * s, 0.48 * s, 0.1), CTC["MASK"], axes=(u, v), k=0.04)
    sc.ellipsoid(q + n * 0.05, (0.36 * s, 0.36 * s, 0.09), CTC["SIGIL"], axes=(u, v), k=0.02, mat="glow")
    sc.sphere(q + n * 0.06, 0.14 * s, "#120a0a", k=0.01)
    for t in (-1, 1):  # lashes, a weeping line
        sc.point(q + n * 0.11 + u * 0.55 * s * t + v * 0.38 * s, "#120a0a")
    sc.point(q + n * 0.11 - v * 0.62 * s, CTC["SIGIL"])


def bell(sc, c, r):
    """A bronze bell hung at c (its crown): open mouth, a lip, a clapper."""
    c = np.asarray(c, float)
    m = c - ZUP * r * 1.4
    sc.ellipsoid(m + ZUP * r * 0.75, (r, r, r * 1.3), CTC["BRASS"], shell=0.18, k=0.08,
                 clip=((0, 0, -1), m + ZUP * 0.35 * r), clipk=0.04)
    sc.torus(m + ZUP * 0.38 * r, ZUP, r * 0.97, 0.16, colour=CTC["BRASS_DK"], k=0.04)
    sc.capsule(c + ZUP * 0.3, m + ZUP * 0.2, 0.12, None, CTC["IRON"], k=0.03)
    sc.sphere(m + ZUP * 0.15, 0.26, CTC["IRON"], k=0.03)


def banner(sc, base, top, lat, w=1.5, L=2.4, seed=0, sigil=True):
    """A pole with a brass finial and a crossbar, an oxblood banner with a bone eye hanging from it, facing
    cross(lat, up)."""
    base, top, lat = np.asarray(base, float), np.asarray(top, float), unit(lat)
    n = unit(np.cross(lat, ZUP))
    sc.capsule(base, top, 0.2, 0.16, CTC["IRON"], k=0.05)
    sc.sphere(top + ZUP * 0.2, 0.32, CTC["BRASS"], k=0.04)
    sc.capsule(top + ZUP * 0.4, top + ZUP * 1.1, 0.14, 0.03, CTC["BRASS"], k=0.03)
    bar = top - ZUP * 0.5
    sc.capsule(bar - lat * (w + 0.25), bar + lat * (w + 0.25), 0.12, None, CTC["BRASS"], k=0.03)
    for e in (-1, 1):
        sc.sphere(bar + lat * e * (w + 0.3), 0.2, CTC["BRASS"], k=0.03)
    cc = bar - ZUP * L + n * 0.15
    sc.box(cc - n * 0.04, (w + 0.12, 0.06, L + 0.08), 0.04, CTC["UNDER"], axes=(lat, n), k=0.03)   # black border
    sc.box(cc, (w, 0.08, L), 0.06, BANNER, axes=(lat, n), k=0.05, noise=(0.04, 3, 1))
    for e in np.linspace(-w, w, 5):  # brass tassels on the hem
        sc.capsule(cc + lat * e - ZUP * (L - 0.1) + n * 0.05, cc + lat * e - ZUP * (L + 0.45) + n * 0.05, 0.1, 0.06,
                   CTC["BRASS"], k=0.03)
    if sigil:
        eye_sigil(sc, cc + n * 2 + ZUP * L * 0.25, -n, s=w * 0.6)


def reliquary(sc, c, s=1.0, yaw=0.0):
    """A brass casket with glowing panes, a gabled lid and an eye finial, standing on c."""
    c = np.asarray(c, float)
    u = np.array((np.cos(yaw), np.sin(yaw), 0))
    v = np.cross(ZUP, u)
    B = CTC["BRASS"]
    h = 0.95 * s
    sc.box(c + ZUP * (h - 0.15), (1.9 * s, 1.15 * s, h), 0.1, B, axes=(u, v), k=0.05)
    for e in (-1, 1):
        sc.box(c + ZUP * (h - 0.1) + v * e * 1.17 * s, (1.4 * s, 0.06, 0.55 * s), 0.04, CTC["FLAME"], axes=(u, v),
               k=0.02, mat="glow")
        for t in (-0.5, 0.0, 0.5):
            sc.box(c + ZUP * (h - 0.1) + v * e * 1.2 * s + u * t * 1.4 * s, (0.06, 0.06, 0.6 * s), 0.02,
                   CTC["BRASS_DK"], axes=(u, v), k=0.01)
    top = c + ZUP * (2 * h - 0.2)
    sc.box(top, (2.05 * s, 0.9 * s, 0.9 * s), 0.08, CTC["BRASS_DK"], axes=(u, unit(v + ZUP)), k=0.04,
           clip=((0, 0, -1), top + ZUP * 0.05), clipk=0.03)  # gabled lid
    for e in (-1, 1):
        sc.sphere(top + u * e * 1.9 * s + ZUP * 0.3, 0.28 * s, B, k=0.03)
    sc.sphere(top + ZUP * 1.45 * s, 0.45 * s, CTC["MASK"], k=0.05)
    sc.sphere(top + ZUP * 1.45 * s - v * 0.38 * s, 0.17 * s, CTC["SIGIL"], k=0.02, mat="glow")


# ---------------------------------------------------------------- cult
def ct_tank(sc):
    """Cult tank: an oxblood riveted hull with brass trim, a black domed turret carrying a belfry with a bronze
    bell, a bell-mouthed gun, a glowing reliquary on the engine deck, candles along the fenders, banners and
    purity seals."""
    S = STYLE["ct"]
    ct_materials(sc)
    A, D, B = S["body"], S["dark"], CTC["BRASS"]
    r, w = 3.2, 3.0
    for x in (-8.4, 8.4):
        track(sc, x, -14.0, 14.5, r, w, S, n=6)
    body_box(sc, (0, 0.3, 7.4), (7.0, 15.0, 2.6), 0.4, A, k=0.12)                                      # hull
    sc.box((0, 0.3, 5.6), (7.1, 15.1, 0.8), 0.2, D, k=0.06)                                            # black band
    sc.box((0, -16.0, 5.6), (6.7, 1.6, 1.6), 0.2, A, k=0.12)                                           # nose filler
    gn = slab(sc, (0, -18.6, 6.6), (0, -14.4, 10.0), 6.8, 0.4, A, inset=2.4, k=0.12)                   # glacis
    slab(sc, (0, -15.6, 3.6), (0, -18.6, 6.6), 6.6, 0.4, D, inset=1.6, k=0.12)
    gv = unit(np.array((0, 4.2, 3.4)))
    rivet_line(sc, np.array((-6.4, -18.6, 6.6)) + gn * 0.45 + gv * 4.9, np.array((6.4, -18.6, 6.6)) + gn * 0.45 + gv * 4.9,
               12, B)
    for s in (-1, 1):
        sc.box((s * 8.9, 0.3, 7.1), (2.2, 15.6, 0.2), 0.12, D, k=0.1)                                   # fenders
        for i, y in enumerate((-11.0, -5.4, 0.2, 5.8, 11.4)):                                          # skirts
            sc.box((s * 10.3, y, 5.4), (0.2, 2.7, 1.8), 0.12, A if i % 2 else D, k=0.06)
            rivet_line(sc, (s * 10.52, y - 2.2, 6.7), (s * 10.52, y + 2.2, 6.7), 4, B)
        sc.box((s * 7.02, 0.3, 9.95), (0.1, 14.8, 0.12), 0.04, B, k=0.02)                               # brass trim
        rivet_line(sc, (s * 7.08, -13.8, 9.3), (s * 7.08, 14.6, 9.3), 16, B)
        for j, y in enumerate((-12.5, -3.0, 6.5, 13.6)):
            candles(sc, (s * 9.9, y, 7.3), 2 + (j % 2), seed=j + (s > 0) * 7, spread=0.5)
        banner(sc, (s * 6.0, 14.2, 9.8), (s * 6.0, 14.2, 20.5), (1, 0, 0), w=1.3, L=2.6, seed=s)
        vseal(sc, (s * 3.2, -22.0, 9.0), (0, 1, -0.3), seed=4 + s)
        vseal(sc, (s * 12.0, -6.0 * s, 9.2), (-s, 0, 0), seed=6 + s)
        lamp(sc, (s * 8.9, -15.3, 7.8), (0, -1, 0), 0.5, S, B)
    eye_sigil(sc, (0, -22.0, 7.6), (0, 1, -0.25), s=1.8)
    tc = np.array((0, 1.5, 9.6))                                                                        # domed turret
    sc.cylinder(tc + ZUP * 1.2, ZUP, 4.6, 1.4, 0.3, D, k=0.12)
    sc.ellipsoid(tc + ZUP * 2.4, (4.6, 4.6, 2.6), D, k=0.2)
    sc.torus(tc + ZUP * 2.4, ZUP, 4.62, 0.2, colour=B, k=0.04)
    sc.torus(tc + ZUP * 0.4, ZUP, 4.66, 0.16, colour=B, k=0.04)
    d = aim(0.45, 0.08)
    fw = unit((d[0], d[1], 0))
    m = tc + fw * 4.3 + ZUP * 1.6
    sc.sphere(m, 1.5, D, k=0.15)                                                                        # mantlet boss
    sc.torus(m + d * 0.9, d, 1.0, 0.16, colour=B, k=0.03)
    sc.capsule(m, m + d * 9.0, 0.62, 0.55, CTC["IRON"], k=0.04)
    for t in (2.5, 4.5, 6.5):
        sc.torus(m + d * t, d, 0.6, 0.14, colour=B, k=0.02)
    sc.capsule(m + d * 8.6, m + d * 10.3, 0.55, 1.0, B, k=0.08)                                         # bell mouth
    sc.cylinder(m + d * 10.5, d, 1.08, 0.35, 0.12, B, k=0.05)
    sc.cylinder(m + d * 10.95, d, 0.62, 0.6, 0.05, None, op="s", k=0.03)
    eye_sigil(sc, tc + ZUP * 3.4 + fw * 9.0 + np.cross(ZUP, fw) * 2.4, -fw, s=1.0)
    vseal(sc, tc + ZUP * 3.2 + np.cross(ZUP, fw) * 8.0, -np.cross(ZUP, fw), seed=11)
    bt = tc + ZUP * 4.0                                                                                 # belfry
    for p in ((1.6, 0), (-1.6, 0), (0, 1.6), (0, -1.6)):
        sc.capsule(bt + (p[0], p[1], -0.3), bt + (p[0], p[1], 4.6), 0.24, 0.2, CTC["IRON"], k=0.05)
    sc.octa(bt + ZUP * 4.5, 2.4, 0.8, D, clip=((0, 0, -1), bt + ZUP * 4.5), clipk=0.03)               # pyramid roof
    sc.box(bt + ZUP * 4.45, (1.75, 1.75, 0.15), 0.05, B, axes=(unit((1, 1, 0)), unit((-1, 1, 0))), k=0.03)
    sc.sphere(bt + ZUP * 6.55, 0.3, B, k=0.04)
    sc.capsule(bt + ZUP * 6.6, bt + ZUP * 7.6, 0.12, 0.03, B, k=0.02)
    bell(sc, bt + ZUP * 4.4, 1.05)
    reliquary(sc, (0, 11.2, 9.95), 1.1)                                                                 # on the engine deck
    for x in (-3.4, 3.4):
        candles(sc, (x, 11.2, 10.0), 3, seed=int(x * 3) + 20, spread=0.6)
    for y in (7.0, 8.2, 14.0, 15.0):
        sc.box((0, y, 10.03), (1.6, 0.12, 0.08), 0.03, CTC["BRASS_DK"], k=0.02)                         # deck slats
    ground_cut(sc)
    return _beast_fig({"head": bt + ZUP * 3.2})


def ct_jeep(sc):
    """Cult procession car: an old open tourer, oxblood with a black bonnet and brass radiator, a bone mask on the
    cap, an iron gallows over the back hung with smoking censers, banners, candles everywhere, purity seals."""
    S = STYLE["ct"]
    ct_materials(sc)
    A, D, B = S["body"], S["dark"], CTC["BRASS"]
    r, w = 3.0, 2.0
    WY = (-10.5, 9.5)
    for x in (-6.6, 6.6):
        for y in WY:
            tyre(sc, (x, y, wheel_z(r)), r, w, S, spokes=True, hub=B)
    running_gear(sc, 5.8, WY, wheel_z(r), 4.4, S)
    body_box(sc, (0, 0.5, 5.6), (4.9, 12.6, 1.7), 1.0, A, k=0.2)                                      # tub
    body_box(sc, (0, -9.4, 7.0), (3.3, 3.6, 1.1), 0.9, D, k=0.25)                                      # bonnet
    # footwells: the tub is hollowed down to a floor in front of each bench, the front one running on under
    # the dash, so seated legs drop into the car instead of sinking into a solid deck
    for c, h in (((0, -4.7, 6.1), (4.0, 0.95, 1.9)),         # front: open between dash and front bench
                 ((0, -7.2, 5.3), (3.9, 1.7, 1.1)),          # front: on under the dash
                 ((0, 0.1, 6.1), (4.0, 2.3, 1.9))):          # rear: between the benches, under the front one
        sc.box(c, h, 0.25, None, op="s", k=0.1)
    for y0, y1 in ((-8.8, -3.8), (-2.1, 2.3)):                                                          # rubber mats
        sc.box((0, (y0 + y1) / 2, 4.25), (3.85, (y1 - y0) / 2, 0.08), 0.05, D, k=0.05)
    sc.box((0, -5.55, 6.95), (4.1, 0.18, 0.5), 0.1, D, k=0.05)                                         # dash panel
    sc.box((0, -13.2, 7.0), (2.6, 0.35, 1.7), 0.3, B, k=0.06)                                          # radiator
    for x in np.linspace(-2.0, 2.0, 7):
        sc.box((x, -13.5, 7.0), (0.08, 0.08, 1.4), 0.02, D, k=0.01)
    sc.ellipsoid((0, -13.1, 8.95), (0.9, 0.55, 1.1), CTC["MASK"], k=0.1)                               # bone mask cap
    sc.sphere((0, -13.62, 9.25), 0.2, CTC["SIGIL"], k=0.02, mat="glow")
    for e in (-1, 1):
        sc.box((e * 0.38, -13.6, 8.8), (0.2, 0.1, 0.06), 0.03, "#120a0a", k=0.02)
    for s in (-1, 1):
        for y in WY:
            fender(sc, (s * 6.6, y, wheel_z(r)), r, w, D)
        sc.box((s * 6.0, -0.5, 4.0), (1.3, 6.6, 0.18), 0.1, D, k=0.1)                                 # running boards
        lamp(sc, (s * 3.3, -12.6, 8.4), (0, -1, 0), 0.6, S, B)
        sc.capsule((s * 2.4, -12.6, 7.6), (s * 3.3, -12.4, 8.4), 0.2, None, B, k=0.04)
        sc.capsule((s * 4.3, -5.4, 7.0), (s * 4.3, -5.4, 10.6), 0.14, None, B, k=0.03)                 # screen posts
        vseal(sc, (s * 9.0, -2.0, 6.4), (-s, 0, 0), seed=30 + s)                                       # seals on the doors
        vseal(sc, (s * 9.0, 4.4, 6.0), (-s, 0, 0), seed=32 + s)
        sc.box((s * 4.9, 0.5, 5.6), (0.06, 11.0, 0.1), 0.03, B, k=0.02)                                 # brass coachline
        sc.capsule((s * 4.2, 10.6, 6.8), (s * 4.2, 10.6, 16.0), 0.24, 0.2, CTC["IRON"], k=0.05)          # gallows posts
        sc.capsule((s * 4.2, 10.6, 13.0), (s * 2.6, 10.6, 15.8), 0.14, None, CTC["IRON"], k=0.03)       # braces
        banner(sc, (s * 4.1, 12.8, 6.4), (s * 4.1, 12.8, 19.0), (1, 0, 0), w=1.3, L=2.4, seed=40 + s)
        candles(sc, (s * 1.9, -10.6, 8.05), 2 + (s > 0), seed=50 + s, spread=0.45)                     # on the bonnet
        candles(sc, (s * 3.4, 12.0, 7.25), 3, seed=52 + s, spread=0.55)                                 # on the rear deck
    sc.box((0, -5.4, 8.7), (4.2, 0.1, 1.55), 0.08, S["glass"], k=0.02)                                 # windscreen
    sc.capsule((-4.3, -5.4, 10.6), (4.3, -5.4, 10.6), 0.14, None, B, k=0.03)
    for y, z in ((-2.4, 7.4), (4.2, 7.4)):                                                              # black leather seats
        sc.box((0, y, z), (4.2, 1.6, 0.5), 0.4, D, k=0.1)
        sc.box((0, y + 1.5, z + 1.2), (4.2, 0.45, 1.3), 0.35, D, k=0.1)
    sc.capsule((-4.4, 10.6, 16.0), (4.4, 10.6, 16.0), 0.22, None, CTC["IRON"], k=0.04)                 # gallows beam
    for x in (-2.0, 2.0):
        censer(sc, np.array((x, 10.6, 15.8)), np.array((x, 10.6, 12.6)), chains=3)
    candles(sc, (0, 10.6, 16.2), 2, seed=60, spread=0.4)                                               # candles on the beam
    eye_sigil(sc, (0, 18.0, 5.6), (0, -1, 0), s=1.5)                                                    # on the boot
    ground_cut(sc)
    return _beast_fig({"head": np.array((0, -13.6, 9.2))})


def ct_car(sc):
    """Cult hearse: a long black coach on spoked wheels, oxblood mudguards, curtained side glass, brass carriage
    lanterns and landau bars, a candle-lit gallery on the roof around a glowing reliquary, seals and an eye on
    the rear door."""
    S = STYLE["ct"]
    ct_materials(sc)
    A, D, B = S["body"], S["dark"], CTC["BRASS"]
    r, w = 2.8, 1.9
    WY = (-12.0, 11.0)
    for x in (-6.0, 6.0):
        for y in WY:
            tyre(sc, (x, y, wheel_z(r)), r, w, S, spokes=True, hub=B)
    running_gear(sc, 5.2, WY, wheel_z(r), 4.2, S)
    body_box(sc, (0, 0, 5.6), (4.6, 15.6, 1.7), 0.8, D, k=0.2)                                         # chassis body
    body_box(sc, (0, -11.6, 7.5), (3.0, 4.0, 1.1), 0.9, D, k=0.25)                                      # long bonnet
    body_box(sc, (0, 3.8, 10.2), (4.4, 11.6, 3.2), 0.7, D, k=0.2)                                       # coach
    sc.box((0, -15.75, 7.0), (2.4, 0.3, 2.0), 0.3, B, k=0.06)                                           # grille
    for x in np.linspace(-1.8, 1.8, 7):
        sc.box((x, -16.05, 7.0), (0.07, 0.08, 1.7), 0.02, D, k=0.01)
    sc.box((0, -15.9, 4.9), (5.0, 0.4, 0.4), 0.2, B, k=0.05)                                             # bumper
    sc.ellipsoid((0, -15.2, 9.2), (0.7, 0.45, 0.85), CTC["MASK"], k=0.1)                                  # mask ornament
    sc.sphere((0, -15.62, 9.45), 0.16, CTC["SIGIL"], k=0.02, mat="glow")
    sc.box((0, -7.8, 11.2), (3.6, 0.1, 1.4), 0.08, S["glass"], k=0.03)                                   # windscreen
    for s in (-1, 1):
        for y in WY:
            fender(sc, (s * 6.0, y, wheel_z(r)), r, w, A)
        sc.box((s * 5.5, -0.5, 4.3), (1.2, 8.4, 0.16), 0.08, A, k=0.08)                                # running boards
        sc.box((s * 4.62, 0, 6.0), (0.06, 14.5, 0.12), 0.03, A, k=0.02)                                # coachline
        sc.box((s * 4.42, -5.4, 11.3), (0.08, 1.8, 1.3), 0.15, S["glass"], k=0.02)                      # door glass
        sc.box((s * 4.42, 6.0, 11.0), (0.08, 6.0, 1.7), 0.2, S["glass"], k=0.02)                        # coach glass
        sc.capsule((s * 4.5, 0.2, 12.6), (s * 4.5, 11.8, 12.6), 0.3, None, A, k=0.05)                  # curtain pelmet
        for y in (0.6, 11.4):
            sc.ellipsoid((s * 4.5, y, 11.3), (0.22, 0.6, 1.5), A, k=0.08)                                # tied curtains
        sc.chain([(s * 4.45, 12.6, 12.4), (s * 4.5, 13.4, 11.6), (s * 4.5, 14.1, 12.2), (s * 4.45, 14.9, 10.4)],
                 [0.17, 0.17, 0.17, 0.17], B, k=0.05)                                                   # landau bar
        sc.sphere((s * 4.5, 14.95, 10.3), 0.3, B, k=0.04)
        sc.capsule((s * 2.6, -14.0, 7.6), (s * 3.6, -14.0, 8.6), 0.2, None, B, k=0.04)                  # lamp stalks
        lamp(sc, (s * 3.6, -14.1, 8.8), (0, -1, 0), 0.75, S, B)
        lc = np.array((s * 4.75, -6.8, 12.0))                                                           # carriage lanterns
        sc.box(lc, (0.45, 0.45, 0.7), 0.08, B, k=0.04)
        sc.box(lc + (s * 0.2, -0.1, 0), (0.3, 0.38, 0.5), 0.05, CTC["FLAME"], k=0.02, mat="glow")
        sc.capsule(lc + (0, 0, 0.7), lc + (0, 0, 1.3), 0.18, 0.05, B, k=0.03)
        vseal(sc, (s * 9.0, -4.6, 8.8), (-s, 0, 0), seed=70 + s)
        vseal(sc, (s * 9.0, -11.0, 7.6), (-s, 0, 0.2), seed=72 + s)
        for y in np.linspace(-6.8, 14.4, 6):                                                            # roof gallery posts
            sc.capsule((s * 3.6, y, 13.2), (s * 3.6, y, 14.6), 0.12, None, B, k=0.03)
        sc.capsule((s * 3.6, -6.8, 14.6), (s * 3.6, 14.4, 14.6), 0.14, None, B, k=0.03)
        for y in (-6.8, 14.4):
            sc.capsule((-3.6, y, 14.6), (3.6, y, 14.6), 0.14, None, B, k=0.03)
            sc.sphere((s * 3.6, y, 14.75), 0.28, B, k=0.03)
        for y in (-5.4, 13.0):
            candles(sc, (s * 2.4, y, 13.4), 2 + (y > 0), seed=80 + int(y) + s, spread=0.45)
    reliquary(sc, (0, 4.0, 13.4), 1.25)
    eye_sigil(sc, (0, 22.0, 10.6), (0, -1, 0), s=1.6)
    vseal(sc, (1.8, 22.0, 8.6), (0, -1, 0), seed=77)
    sc.box((-2.2, 15.42, 9.6), (0.5, 0.12, 0.12), 0.04, B, k=0.02)                                     # door handle
    ground_cut(sc)
    return _beast_fig({"head": np.array((0, -15.6, 9.4))})


def ct_apc(sc):
    """Cult chapel lorry: an old lorry carrying a timber-framed oxblood chapel with lancet windows half shuttered
    in riveted iron, a pitched roof with a belfry and spire, a brass swivel gun on the cab, banners at the front
    corners, candles, seals and an eye on the doors."""
    S = STYLE["ct"]
    ct_materials(sc)
    A, D, B, I = S["body"], S["dark"], CTC["BRASS"], CTC["IRON"]
    r, w = 3.2, 2.4
    WY = (-13.5, 5.5, 12.5)
    for x in (-7.4, 7.4):
        for y in WY:
            tyre(sc, (x, y, wheel_z(r)), r, w, S)
    running_gear(sc, 6.4, WY, wheel_z(r), 5.0, S)
    sc.box((0, -1.0, 5.0), (4.6, 18.0, 0.6), 0.2, D, k=0.1)                                           # chassis
    sc.box((0, -14.0, 5.9), (4.4, 5.0, 0.5), 0.1, D, k=0.08)                                          # cab sub-frame
    body_box(sc, (0, -12.0, 9.2), (4.8, 2.6, 3.0), 0.6, D, k=0.2)                                     # cab
    body_box(sc, (0, -17.4, 7.6), (3.2, 3.2, 1.6), 0.9, A, k=0.25)                                     # bonnet
    sc.box((0, -20.6, 7.6), (2.4, 0.3, 1.6), 0.3, B, k=0.06)                                           # brass grille
    for x in np.linspace(-1.8, 1.8, 7):
        sc.box((x, -20.9, 7.6), (0.07, 0.08, 1.3), 0.02, D, k=0.01)
    sc.box((0, -14.62, 10.6), (3.8, 0.1, 1.2), 0.08, S["glass"], k=0.02)                                # windscreen
    sc.box((0, 4.0, 6.2), (5.8, 11.0, 0.8), 0.15, D, k=0.08)                                          # floor
    body_box(sc, (0, 4.0, 11.4), (6.0, 11.0, 4.6), 0.25, A, k=0.12)                                   # chapel
    sc.box((0, 4.0, 17.6), (6.0, 11.0, 1.6), 0.1, A, k=0.08,
           clip=(unit((3.2, 0, 6.0)), (6.0, 0, 16.0)), clip2=(unit((-3.2, 0, 6.0)), (-6.0, 0, 16.0)), clipk=0.02)  # gables
    for s in (-1, 1):
        slab(sc, (s * 6.7, 4.0, 15.65), (0, 4.0, 19.3), 11.6, 0.3, D, lat=(0, 1, 0), k=0.06)             # roof
        for y in WY:
            fender(sc, (s * 7.4, y, wheel_z(r)), r, w, D) if y < 0 else None
        sc.box((s * 5.8, -9.0, 5.6), (1.4, 4.4, 0.18), 0.08, D, k=0.06)                               # running board
        lamp(sc, (s * 3.3, -19.6, 9.4), (0, -1, 0), 0.6, S, B)
        sc.capsule((s * 2.4, -19.4, 8.6), (s * 3.3, -19.4, 9.3), 0.2, None, B, k=0.04)
        sc.box((s * 4.82, -12.0, 10.6), (0.08, 1.6, 1.1), 0.15, S["glass"], k=0.02)                    # cab side glass
        for y in (-7.0, -1.5, 4.0, 9.5, 15.0):                                                       # timber framing
            sc.box((s * 6.05, y, 11.4), (0.14, 0.3, 4.6), 0.05, D, k=0.03)
        sc.box((s * 6.05, 4.0, 8.9), (0.12, 11.0, 0.22), 0.04, D, k=0.03)
        for i, yc in enumerate((-4.25, 1.25, 6.75, 12.25)):                                           # lancet windows
            wc = np.array((s * 6.02, yc, 12.6))
            sc.box(wc, (0.1, 1.2, 1.7), 0.05, S["glass"], k=0.02)
            sc.cylinder(wc + (0, 0, 1.7), X, 1.2, 0.1, 0.05, S["glass"], k=0.02,
                        clip=((0, 0, -1), wc + (0, 0, 1.7)), clipk=0.02)
            sc.box(wc + (s * 0.08, 0, 0.4), (0.05, 0.08, 2.6), 0.02, D, k=0.01)                         # leading
            sc.box(wc + (s * 0.08, 0, 1.0), (0.05, 1.15, 0.08), 0.02, D, k=0.01)
            sc.box(wc + (s * 0.1, 0, -0.8), (0.14, 1.5, 1.2), 0.06, I, k=0.04)                         # iron shutter
            sc.box(wc + (s * 0.26, 0, -0.6), (0.05, 0.9, 0.12), 0.02, "#120a0a", k=0.01)               # firing slit
            rivet_line(sc, wc + (s * 0.24, -1.3, -1.85), wc + (s * 0.24, 1.3, -1.85), 4, B)
            if i % 2 == 0:
                vseal(sc, wc + (s * 4.0, 0.7, -0.4), (-s, 0, 0), seed=90 + i + s)
        banner(sc, (s * 4.6, -9.7, 8.0), (s * 4.6, -9.7, 20.5), (1, 0, 0), w=1.3, L=2.6, seed=92 + s)
        candles(sc, (s * 3.0, -12.0, 12.2), 2 + (s > 0), seed=94 + s, spread=0.5)                       # on the cab roof
    sc.capsule((0, -7.4, 19.25), (0, 15.4, 19.25), 0.3, None, D, k=0.05)                                # ridge
    tw = np.array((0, -3.6, 19.6))                                                                      # belfry tower
    sc.box(tw, (1.5, 1.5, 2.3), 0.1, D, k=0.06)
    for ax_ in ((2.0, 0.6, 0.85), (0.6, 2.0, 0.85)):
        sc.box(tw + (0, 0, 0.8), ax_, 0.15, None, op="s", k=0.03)
    bell(sc, tw + (0, 0, 1.9), 0.72)
    sc.capsule(tw + (0, 0, 1.9), tw + (0, 0, 6.4), 1.6, 0.06, D, k=0.04, clip=((0, 0, -1), tw + (0, 0, 2.2)),
               clipk=0.02)                                                                              # spire
    sc.sphere(tw + (0, 0, 6.5), 0.32, B, k=0.04)
    sc.capsule(tw + (0, 0, 6.6), tw + (0, 0, 7.6), 0.12, 0.03, B, k=0.02)
    sc.box((0, 15.05, 11.0), (3.2, 0.12, 3.6), 0.1, D, k=0.04)                                         # rear doors
    sc.cylinder((0, 15.05, 14.6), (0, 1, 0), 3.2, 0.12, 0.05, D, k=0.04, clip=((0, 0, -1), (0, 15.0, 14.6)),
                clipk=0.02)
    sc.box((0, 15.2, 11.6), (0.05, 0.06, 5.2), 0.02, B, k=0.01)
    eye_sigil(sc, (-1.6, 22.0, 13.0), (0, -1, 0), s=1.0)
    eye_sigil(sc, (1.6, 22.0, 13.0), (0, -1, 0), s=1.0)
    sc.box((0, 15.8, 6.0), (2.6, 1.0, 0.25), 0.06, I, k=0.04)                                          # step
    g0 = np.array((0, -12.0, 12.2))                                                                     # swivel gun on the cab
    sc.cylinder(g0, ZUP, 1.0, 0.25, 0.08, B, k=0.05)
    g = g0 + ZUP * 1.6
    sc.capsule(g0, g, 0.25, None, I, k=0.04)
    d = aim(0.5, 0.06)
    dv = np.cross(d, ZUP)
    sc.box(g, (0.5, 1.2, 0.5), 0.12, D, axes=(dv, d), k=0.05)
    sc.capsule(g + d * 0.6, g + d * 5.0, 0.32, 0.36, B, k=0.04)
    sc.capsule(g + d * 4.8, g + d * 6.0, 0.36, 0.72, B, k=0.06)                                         # bell mouth
    sc.cylinder(g + d * 6.15, d, 0.5, 0.5, 0.08, None, op="s", k=0.03)
    sc.capsule(g - d * 0.8, g - d * 2.0 - ZUP * 0.3, 0.16, 0.12, I, k=0.03)                             # tiller
    ground_cut(sc)
    return _beast_fig({"head": tw + (0, 0, 1.0)})


def ct_tanker(sc):
    """Cult holy-oil tanker: an old rounded cab with a brass grille and bone mask, a black tank banded in oxblood
    and brass with the Eye painted large on its flanks, candles along the catwalk, censers swinging from a
    gantry at the back, purity seals."""
    S = STYLE["ct"]
    ct_materials(sc)
    A, D, B, I = S["body"], S["dark"], CTC["BRASS"], CTC["IRON"]
    r, w = 3.2, 2.4
    WY = (-15.5, 8.5, 14.0)
    for x in (-7.2, 7.2):
        for y in WY:
            tyre(sc, (x, y, wheel_z(r)), r, w, S, spokes=True, hub=B)
    running_gear(sc, 6.2, WY, wheel_z(r), 4.6, S)
    sc.box((0, -1.0, 4.6), (4.6, 19.5, 0.6), 0.2, D, k=0.1)                                           # chassis
    tc, tr = np.array((0, 5.5, 10.4)), 5.0
    sc.capsule(tc - (0, 7.0, 0), tc + (0, 7.0, 0), tr, tr, D, k=0.2)                                  # tank
    for e in (-1, 1):
        sc.sphere(tc + (0, e * 7.0, 0), tr, D, k=0.2)  # end caps as spheres, so their paint samples cover the domes
    for y in (-4.5, 0.0, 4.5):
        sc.torus(tc + (0, y, 0), (0, 1, 0), tr + 0.05, 0.4, colour=A, k=0.05)                           # oxblood bands
    for y in (-6.6, 6.6):
        sc.torus(tc + (0, y, 0), (0, 1, 0), tr + 0.02, 0.2, colour=B, k=0.04)                           # brass hoops
    for y in (-2.0, 5.5, 12.5):
        sc.box((0, y, 5.8), (4.0, 0.6, 1.0), 0.1, D, k=0.08)                                           # cradles
    for s in (-1, 1):
        eye_sigil(sc, tc + (s * 9.0, 2.25, 0.8), (-s, 0, 0), s=2.2)
        vseal(sc, tc + (s * 9.0, -3.2, 1.8), (-s, 0, 0), seed=100 + s)
        vseal(sc, tc + (s * 9.0, 5.6, 2.2), (-s, 0, 0), seed=102 + s)
    sc.box(tc + (0, 0, tr + 0.05), (1.0, 7.5, 0.14), 0.03, B, k=0.02)                                 # catwalk
    sc.cylinder(tc + (0, -2.0, tr - 0.1), ZUP, 1.2, 0.4, 0.15, B, k=0.05)                               # fill dome
    sc.ellipsoid(tc + (0, -2.0, tr + 0.4), (1.1, 1.1, 0.7), B, k=0.1)
    sc.sphere(tc + (0, -2.0, tr + 1.15), 0.3, CTC["MASK"], k=0.04)
    for i, y in enumerate((-5.5, 1.0, 4.5, 6.5)):
        candles(sc, tc + (0, y, tr + 0.15), 2 + i % 2, seed=104 + i, spread=0.45)
    for x in (-1.1, 1.1):                                                                               # brass rails
        sc.capsule(tc + (x, -7.0, tr + 1.4), tc + (x, 7.0, tr + 1.4), 0.1, None, B, k=0.02)
        for y in (-7.0, 0.0, 7.0):
            sc.capsule(tc + (x, y, tr - 0.4), tc + (x, y, tr + 1.4), 0.09, None, B, k=0.02)
    for s in (-1, 1):                                                                                   # censer gantry
        sc.capsule((s * 4.0, 18.0, 4.8), (s * 4.0, 18.0, 17.6), 0.24, 0.2, I, k=0.05)
        sc.capsule((s * 4.0, 18.0, 9.0), (s * 3.0, 15.8, 9.6), 0.16, None, I, k=0.03)
        censer(sc, np.array((s * 2.2, 18.0, 17.4)), np.array((s * 2.2, 18.0, 14.4)), chains=3)
    sc.capsule((-4.4, 18.0, 17.6), (4.4, 18.0, 17.6), 0.22, None, I, k=0.04)
    sc.sphere((0, 18.0, 17.9), 0.35, B, k=0.04)
    sc.capsule((0, 13.8, 7.6), (0, 16.6, 6.6), 0.32, 0.28, B, k=0.04)                                   # spigot
    sc.cylinder((0, 16.6, 6.2), ZUP, 0.4, 0.4, 0.05, B, k=0.03)
    sc.sphere((0, 16.6, 5.65), 0.25, CTC["FLAME"], k=0.03, mat="glow")                                  # a drip of oil
    cab = np.array((0, -14.0, 8.4))                                                                     # old rounded cab
    body_box(sc, cab, (5.0, 3.6, 3.4), 0.8, A, k=0.2)
    body_box(sc, cab + (0, -5.2, -1.6), (3.4, 2.6, 1.6), 0.8, D, k=0.3)
    sc.box(cab + (0, -7.9, -1.6), (2.4, 0.25, 1.6), 0.25, B, k=0.05)
    for x in np.linspace(-1.8, 1.8, 7):
        sc.box(cab + (x, -8.18, -1.6), (0.07, 0.07, 1.3), 0.02, D, k=0.01)
    sc.ellipsoid(cab + (0, -7.7, 0.35), (0.75, 0.45, 0.9), CTC["MASK"], k=0.1)                          # bone mask
    sc.sphere(cab + (0, -8.12, 0.6), 0.17, CTC["SIGIL"], k=0.02, mat="glow")
    sc.box(cab + (0, -3.62, 1.4), (4.0, 0.1, 1.2), 0.08, S["glass"], k=0.03)
    for s in (-1, 1):
        fender(sc, (s * 7.2, -15.5, wheel_z(r)), r, w, D)
        sc.box(cab + (s * 4.98, 0, 1.2), (0.1, 2.2, 1.2), 0.08, S["glass"], k=0.03)
        lamp(sc, cab + (s * 3.4, -7.4, -0.6), (0, -1, 0), 0.6, S, B)
        sc.capsule(cab + (s * 5.0, -2.5, 2.0), cab + (s * 6.2, -2.8, 2.2), 0.1, None, B, k=0.02)        # mirrors
        sc.box(cab + (s * 6.3, -2.8, 1.8), (0.15, 0.4, 0.7), 0.1, D, k=0.02)
        vseal(sc, cab + (s * 9.0, 0.6, -1.0), (-s, 0, 0), seed=106 + s)
        candles(sc, cab + (s * 3.2, 0.6, 3.4), 2, seed=108 + s, spread=0.5)
    ground_cut(sc)
    return _beast_fig({"head": cab + (0, -8.12, 0.6)})


# ---------------------------------------------------------------- fae helpers
WICKER, WICKER_DK = "#a8844e", "#7a5a32"
CHITIN, CHITIN_LT, CHITIN_DK = "#263a2e", "#3e5a40", "#18221a"
CAPS = ("#8a3a2a", "#b87a3a", "#9a5a3a")
GILL = "#d0bc94"


def fae_materials(sc):
    materials(sc, STYLE["fae"])
    fz.materials(sc)
    sc.material("matte", WICKER, WICKER_DK, GILL, *CAPS)
    sc.material("gloss", CHITIN, CHITIN_LT, CHITIN_DK)


def log_face(sc, c, n, r, seed=0):
    """The pale cut end of a log at c facing n: a heartwood disc with raised growth rings and a crack."""
    c, n = np.asarray(c, float), unit(n)
    sc.cylinder(c, n, r * 0.88, 0.1, 0.05, fz.CEDAR_LT, k=0.04)
    for f in (0.28, 0.5, 0.7):
        sc.torus(c + n * 0.08, n, r * 0.88 * f, 0.06, colour=fz.CEDAR_DK, k=0.01)
    u, _ = perp_frame(n)
    rng = np.random.default_rng(seed)
    a = rng.uniform(0, 2 * np.pi)
    u = u * np.cos(a) + np.cross(n, u) * np.sin(a)
    sc.capsule(c + n * 0.1 + u * r * 0.15, c + n * 0.1 + u * r * 0.75, 0.07, 0.03, fz.CEDAR_DK, k=0.01)


def log_wheel(sc, c, r, w, seed=0):
    """A wheel sawn off a log: bark tread, rings on the outer face, a root peg for a hub."""
    c = np.asarray(c, float)
    side = 1.0 if c[0] >= 0 else -1.0
    sc.cylinder(c, X, r, w / 2, 0.3, fz.BARK, k=0.1, noise=(0.07, 5, 1))
    log_face(sc, c + X * side * w / 2, X * side, r, seed)
    sc.cylinder(c + X * side * (w / 2 + 0.25), X, r * 0.17, 0.25, 0.08, fz.CEDAR_DK, k=0.04)


def log(sc, a, b, r, seed=0, faces=(True, True)):
    """A barked log from a to b with sawn ends."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ax = unit(b - a)
    sc.cylinder((a + b) / 2, ax, r, np.linalg.norm(b - a) / 2, 0.35, fz.BARK, k=0.12, noise=(0.08, 5, 1))
    for f, p, n in zip(faces, (a, b), (-ax, ax)):
        if f:
            log_face(sc, p, n, r, seed)
            seed += 1


def mushroom(sc, p, n=(0, 0, 1), s=1.0, col=None, seed=0):
    """A toadstool rooted at p growing along n: pale stem, domed cap with gills under and pale spots."""
    p, n = np.asarray(p, float), unit(n)
    u, v = perp_frame(n)
    col = col or CAPS[seed % len(CAPS)]
    top = p + n * 1.1 * s
    sc.capsule(p - n * 0.4 * s, top, 0.3 * s, 0.22 * s, fz.ANTLER, k=0.06)
    sc.ellipsoid(top + n * 0.1 * s, (0.95 * s, 0.95 * s, 0.5 * s), col, axes=(u, v), k=0.06,
                 clip=(-n, top - n * 0.05 * s), clipk=0.03)
    sc.cylinder(top - n * 0.02 * s, n, 0.85 * s, 0.05, 0.03, GILL, k=0.02)
    rng = np.random.default_rng(seed)
    for _ in range(5):
        a, rr = rng.uniform(0, 2 * np.pi), rng.uniform(0.15, 0.7)
        q = top + n * 0.1 * s + (u * np.cos(a) + v * np.sin(a)) * rr * 0.95 * s + n * 0.5 * s * np.sqrt(1 - rr * rr)
        sc.sphere(q, 0.12 * s, fz.ANTLER, k=0.02)


def bracket(sc, p, out, s=1.0, col=None):
    """Shelf fungus growing out of a trunk at p: a few stacked half-discs facing out."""
    p, out = np.asarray(p, float), unit(out)
    lat = unit(np.cross(ZUP, out)) if abs(out[2]) < 0.9 else X
    for i, (f, z) in enumerate(((1.0, 0.0), (0.7, 0.55), (0.5, -0.5))):
        sc.ellipsoid(p + ZUP * z * s + out * 0.2 * s, (1.1 * f * s, 0.75 * f * s, 0.22 * s), col or CAPS[(i + 1) % 3],
                     axes=(lat, out), k=0.05)


def bramble_run(sc, pts, seed=0, r=0.28):
    """A thorny bramble stem through pts: thorns raking back, a few leaves and berries."""
    rng = np.random.default_rng(seed)
    pts = [np.asarray(p, float) for p in pts]
    sc.chain(pts, [r] * len(pts), fz.BRAMBLE, k=0.1)
    for j in range(len(pts) - 1):
        tg = unit(pts[j + 1] - pts[j])
        for t in (0.3, 0.75):
            q = pts[j] + (pts[j + 1] - pts[j]) * t
            o = unit(np.cross(tg, rng.normal(0, 1, 3)))
            sc.capsule(q + o * r * 0.6, q + o * (r + 0.6) - tg * 0.25, 0.14, 0.03, fz.THORN, k=0.02)
        if rng.random() < 0.35:
            o = unit(np.cross(tg, rng.normal(0, 1, 3)))
            sc.ellipsoid(pts[j] + o * (r + 0.3), (0.45, 0.14, 0.26), fz.FERN, axes=(o, tg), k=0.05)
        if rng.random() < 0.25:
            o = unit(np.cross(tg, rng.normal(0, 1, 3)))
            sc.sphere(pts[j] + o * r * 1.1, 0.24, fz.BERRY, k=0.04, mat="gloss")


def spiral(a, b, rad, turns, phase=0.0, n=16, wobble=0.0, seed=0):
    """Points spiralling round the axis a-b at radius rad (a function of t, or a number)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ax = unit(b - a)
    u, v = perp_frame(ax)
    rng = np.random.default_rng(seed)
    out = []
    for t in np.linspace(0, 1, n):
        th = phase + 2 * np.pi * turns * t
        rr = rad(t) if callable(rad) else rad
        out.append(a + (b - a) * t + (u * np.cos(th) + v * np.sin(th)) * (rr + rng.uniform(-wobble, wobble)))
    return out


def knot_eye(sc, start, d, s=1.0):
    """A knothole with an amber light deep in it, probed onto the surface hit from start along d."""
    d = unit(d)
    q = sc.surface(np.asarray(start, float), d, reach=10)
    if q is None:
        return None
    sc.torus(q, -d, 0.55 * s, 0.24 * s, colour=fz.BARK_LT, k=0.06)
    sc.sphere(q + d * 0.05, 0.45 * s, fz.AMBER, k=0.04, mat="glow")
    return q - d * 0.4


def moss(sc, c, reach, n, seed, zmin=3.0):
    rust_patches(sc, c, reach, n, seed, zmin=zmin, size=1.5, colours=(fz.MOSS, fz.LICHEN, fz.MOSS))


# ---------------------------------------------------------------- misremembered fae
def fmr_tank(sc):
    """Fae tank, misremembered: three lashed logs on belts of woven root, a stump turret grown antlers, a hollow-log
    gun with a pinecone in the bore, brambles spiralling the flanks, toadstools, shelf fungus, moss and amber
    knothole eyes."""
    S = STYLE["fae"]
    fae_materials(sc)
    rng = np.random.default_rng(1)
    r, w = 3.2, 3.0
    for s in (-1, 1):                                                                                   # root belts
        x = s * 8.4
        sc.box((x, 0.25, r), (w / 2, 14.25 + r, r), r * 0.92, fz.BARK, k=0.1, noise=(0.1, 3, 1))
        for y in np.arange(-15.5, 16.1, 1.6):
            sc.capsule((x - w / 2, y, 5.85), (x + w / 2, y + 0.3, 5.85), 0.32, 0.28, fz.BARK_LT, k=0.05)
        for i, y in enumerate(np.linspace(-14.0, 14.5, 6)):
            log_wheel(sc, (x + s * (w / 2 + 0.05), y, r * 0.9), r * 0.66, 0.5, seed=i)
        bramble_run(sc, [(x + s * (w / 2 + 0.25), y, 2.9 + 0.5 * np.sin(y * 0.9)) for y in np.linspace(-15, 15, 11)],
                    seed=3 + s)
    for y in (-10.0, 0.0, 10.0):                                                                       # root axles
        sc.capsule((-8.4, y, 4.6), (8.4, y, 4.6), 1.0, 1.0, fz.BARK, k=0.15, noise=(0.06, 5, 1))
    log(sc, (0, -15.0, 8.6), (0, 16.0, 8.6), 3.6, seed=5)                                              # log bundle
    for s in (-1, 1):
        log(sc, (s * 4.6, -14.0, 7.4), (s * 4.6, 15.0, 7.4), 2.6, seed=7 + s)
        bramble_run(sc, spiral((s * 4.6, -12.0, 7.4), (s * 4.6, 13.0, 7.4), 2.6, -s * 1.6, phase=1.0 if s > 0 else 2.0,
                               n=22), seed=9 + s)
        for y in (-6.0, 6.5):
            bracket(sc, (s * 7.1, y, 7.4), (s, 0, 0), 0.9)
    for y in (-8.0, 1.0, 10.0):                                                                        # moss lashings
        sc.torus((0, y, 8.4), (0, 1, 0), 7.3, 0.4, Rv=4.0, u=X, colour=fz.MOSS, k=0.08, noise=(0.05, 6, 1))
    st = np.array((0, 2.5, 12.0))                                                                       # stump turret
    sc.cylinder(st, ZUP, 4.0, 2.6, 0.4, fz.BARK, k=0.2, noise=(0.1, 4, 1))
    log_face(sc, st + ZUP * 2.6, ZUP, 4.0, seed=11)
    for a in np.linspace(0, 2 * np.pi, 7, endpoint=False):                                              # root flares
        o = np.array((np.cos(a), np.sin(a), 0))
        sc.capsule(st + o * 3.4 - ZUP * 1.2, st + o * 5.4 - ZUP * 3.3, 1.0, 0.5, fz.BARK, k=0.2, noise=(0.06, 5, 1))
    d = aim(0.45, 0.06)
    fw = unit((d[0], d[1], 0))
    lt = np.cross(ZUP, fw)
    gc = st + fw * 2.4 + ZUP * 0.6
    sc.sphere(gc + fw * 1.4, 1.9, fz.BARK, k=0.3, noise=(0.1, 4, 1))                                   # burl mantlet
    sc.cylinder(gc + d * 6.8, d, 1.3, 7.0, 0.3, fz.BARK, k=0.12, noise=(0.07, 5, 1))                   # hollow-log gun
    mz = gc + d * 13.8
    sc.torus(mz, d, 1.1, 0.22, colour=fz.CEDAR_LT, k=0.04)
    sc.cylinder(mz, d, 0.86, 1.5, 0.05, None, op="s", k=0.04)
    fz.pinecone(sc, mz - d * 0.4, d, 0.78)
    for t in (4.0, 8.0):
        sc.torus(gc + d * t, d, 1.2, 0.22, colour=fz.MOSS, k=0.05)
    fz.frond(sc, gc + d * 6.0 + ZUP * 1.0, unit(-d + ZUP * 0.6 + lt * 0.4), ZUP, 3.0, fz.FERN, n=7)
    eye = knot_eye(sc, st + fw * 9 - lt * 1.8 + ZUP * 1.3, -fw, 0.9)
    knot_eye(sc, st + fw * 9 + lt * 1.8 + ZUP * 1.3, -fw, 0.9)
    fz.antlers(sc, st + ZUP * 2.5 - fw * 1.0, fw, ZUP, size=1.25, tines=4)
    bracket(sc, st - fw * 4.0 + ZUP * 0.6, -fw, 0.9)
    for i, (p, s_) in enumerate((((-1.4, 12.8, 12.0), 1.3), ((0.9, 13.6, 12.1), 0.9), ((1.8, 12.0, 11.85), 0.7),
                                 ((-2.2, -11.0, 11.7), 0.8))):
        mushroom(sc, p, (0, 0, 1), s_, seed=i)
    for x in (-1, 1):
        fz.frond(sc, (x * 4.6, 15.0, 8.6), unit((x * 0.5, 1, 0.5)), ZUP, 3.2, fz.FERN_LT, n=7)
    moss(sc, (0, 0, 10), 14, 30, 13, zmin=8.0)
    leaf_tufts(sc, (0, 0, 12), 8, 20, 14, (fz.LEAF, fz.LEAF_LT, fz.MOSS), size=0.6)
    ground_cut(sc)
    return _beast_fig({"head": eye if eye is not None else st})


def _claw_grip(sc, x, yc, zc, R, th0, th1, radii, colour):
    """A hooked tarsal claw at x curling round an axle centred at (yc, zc), from angle th0 to th1 (0 = top, pi/2 =
    front, pi = under). Returns where it starts."""
    pts = [np.array((x, yc - R * np.sin(t), zc + R * np.cos(t))) for t in np.linspace(th0, th1, len(radii))]
    sc.chain(pts, radii, colour, k=0.04)
    return pts[0]


def _beetle_leg(sc, pts, radii, spines=(), seed=0):
    """A jointed beetle leg through pts (coxa, knee, ankle, ...) with knobbed joints, tarsal beads on the last
    segment and a few tibial spines raking back along the segment indices in `spines`."""
    pts = [np.asarray(p, float) for p in pts]
    sc.chain(pts, radii, CHITIN_DK, k=0.08)
    for p, rr in zip(pts[1:-1], radii[1:-1]):
        sc.sphere(p, rr * 1.2, CHITIN, k=0.06)
    rng = np.random.default_rng(seed)
    for j in spines:
        a, b = pts[j], pts[j + 1]
        tg = unit(b - a)
        out = unit(np.array((np.sign(a[0]), 0, 0.25)) + rng.normal(0, 0.15, 3))
        for t in (0.35, 0.6, 0.85):
            q = a + (b - a) * t
            sc.capsule(q, q + out * 0.55 - tg * 0.25, 0.13, 0.03, CHITIN_DK, k=0.02)
    a, b = pts[-2], pts[-1]
    for t in (0.3, 0.55, 0.8):
        sc.sphere(a + (b - a) * t, radii[-1] * 1.25, CHITIN_DK, k=0.04)


def fmr_jeep(sc):
    """Fae scout car, misremembered: a great rhinoceros beetle that has taken to wheels, hooking its forelegs round
    the front axle and rolling it along like a dung ball, while the back axle trails on a yoke of roots lashed round
    its body to the wicker howdah on its back; its hind legs stride over that axle to push off the ground behind.
    Ridged elytra, a long thoracic horn closing on the head horn like pincers, toothed forelegs, spined shins,
    fanned antennae, amber eyes for headlamps and a thorn-bolt crossbow in the howdah."""
    S = STYLE["fae"]
    fae_materials(sc)
    r, w = 2.8, 2.0
    WY = (-9.5, 9.0)
    wz = wheel_z(r)
    for x in (-6.4, 6.4):
        for i, y in enumerate(WY):
            log_wheel(sc, (x, y, wz), r, w, seed=i + (x > 0) * 2)
    sc.capsule((-6.4, WY[0], wz), (6.4, WY[0], wz), 0.72, 0.72, fz.BARK, k=0.1, noise=(0.06, 5, 1))   # rolled axle
    sc.capsule((-6.4, WY[1], wz), (6.4, WY[1], wz), 0.55, 0.55, fz.BARK, k=0.1, noise=(0.05, 5, 1))   # towed axle
    E, ES = np.array((0, 3.0, 7.6)), np.array((5.0, 8.2, 3.4))
    sc.ellipsoid(E, ES, CHITIN, k=0.2)                                                                  # elytra

    def on_el(xf, y, lift=0.0):
        f = np.sqrt(max(0.0, 1 - ((y - E[1]) / ES[1]) ** 2))
        return np.array((xf * ES[0] * f, y, E[2] + (ES[2] * f + lift) * np.sqrt(max(0.0, 1 - xf ** 2))))

    sc.chain([(0, 3.0 + 8.2 * np.sin(t), 7.6 + 3.4 * np.cos(t)) for t in np.linspace(-1.1, 1.1, 9)],
             [0.14] * 9, CHITIN_DK, k=0.04)                                                            # seam
    YS = np.linspace(-3.4, 10.2, 10)
    for s in (-1, 1):
        sc.ellipsoid((s * 2.6, 2.0, 10.2), (1.0, 4.0, 0.5), CHITIN_LT, axes=((1, 0, 0.45 * s), (0, 1, 0)), k=0.2)
        for xf in (0.2, 0.42, 0.62, 0.8):                                                              # striae
            sc.chain([on_el(s * xf, y) for y in YS], [0.09] * len(YS), CHITIN_DK, k=0.03)
        rim = [np.array((s * ES[0] * np.sqrt(max(0.0, 1 - ((y - E[1]) / ES[1]) ** 2)), y, E[2] - 0.25))
               for y in np.linspace(-4.2, 10.4, 11)]
        sc.chain(rim, [0.2] * 11, CHITIN_LT, k=0.06)                                                   # elytral rim
    sc.ellipsoid((0, -6.4, 7.4), (4.2, 3.0, 2.6), CHITIN, k=0.2)                                        # pronotum
    sc.chain([(x, -6.4 - 2.95 * np.sqrt(max(0.0, 1 - (x / 4.15) ** 2)), 7.0) for x in np.linspace(-4.0, 4.0, 9)],
             [0.18] * 9, CHITIN_LT, k=0.05)                                                            # fore rim
    for x, y in ((-1.6, -5.2), (1.4, -5.6), (-0.6, -4.6), (2.2, -4.8), (-2.4, -6.2)):
        q = sc.surface((x, y, 12.0), (0, 0, -1), reach=5)
        if q is not None:
            sc.sphere(q + ZUP * 0.05, 0.16, CHITIN_DK, k=0.03)                                        # punctures
    horn = [(0, -7.4, 9.5), (0, -10.0, 11.0), (0, -12.5, 11.5), (0, -13.6, 10.9)]                      # thoracic horn
    sc.chain(horn, [0.95, 0.55, 0.36, 0.14], CHITIN, k=0.12)
    for t in np.linspace(0.2, 0.85, 6):
        i = min(int(t * 3), 2)
        a, b = np.array(horn[i]), np.array(horn[i + 1])
        q = a + (b - a) * (t * 3 - i)
        sc.sphere(q - ZUP * (0.55 - 0.15 * i), 0.16, fz.CONE, k=0.03)                                  # golden setae
    sc.ellipsoid((0, -9.8, 6.4), (2.4, 1.8, 1.6), CHITIN_DK, k=0.15)                                    # head
    sc.chain([(0, -10.6, 7.0), (0, -12.6, 7.4), (0, -14.0, 8.6), (0, -14.2, 9.9)], [0.75, 0.55, 0.36, 0.15],
             CHITIN, k=0.1)                                                                            # head horn
    sc.sphere((0, -13.3, 8.0), 0.3, CHITIN, k=0.05)
    for s in (-1, 1):
        sc.chain([(s * 1.0, -11.0, 5.6), (s * 1.3, -12.2, 5.4), (s * 0.4, -12.9, 5.3)], [0.3, 0.22, 0.1], CHITIN_DK,
                 k=0.05)                                                                               # mandibles
        sc.sphere((s * 1.7, -10.4, 6.9), 0.6, fz.AMBER, k=0.05, mat="glow")                           # eye lamps
        en = unit((s * 0.8, -0.6, 0))
        sc.torus(np.array((s * 1.7, -10.4, 6.9)) - en * 0.2, en, 0.6, 0.12, colour=CHITIN, k=0.03)
        tip = np.array((s * 3.4, -12.8, 9.6))
        sc.chain([(s * 1.2, -10.2, 7.4), (s * 2.4, -12.0, 9.2), tip], [0.16, 0.14, 0.12], CHITIN_DK, k=0.04)  # antennae
        for j in range(3):                                                                             # lamellate club
            sc.ellipsoid(tip + (s * (0.05 + 0.2 * j), -0.25 - 0.1 * j, 0.1 + 0.1 * j), (0.12, 0.55, 0.35), CHITIN_DK,
                         axes=(X, unit((0, 1, 0.3 - 0.3 * j))), k=0.03)
        # forelegs: reach down and hook their claws round the front axle, rolling it
        _beetle_leg(sc, [(s * 2.6, -6.4, 5.5), (s * 5.3, -7.4, 7.6), (s * 4.4, -9.4, 4.5)], [0.55, 0.42, 0.3],
                    seed=1 + s)
        kn, wr = np.array((s * 5.3, -7.4, 7.6)), np.array((s * 4.4, -9.4, 4.5))
        for t in (0.3, 0.55, 0.8):                                                                     # digging teeth
            q = kn + (wr - kn) * t
            sc.capsule(q, q + (s * 0.6, -0.45, 0.1), 0.2, 0.05, CHITIN_DK, k=0.03)
        for x, th0, th1 in ((s * 4.05, -0.4, 3.4), (s * 4.75, -0.25, 3.0)):                             # claws
            st = _claw_grip(sc, x, WY[0], wz, 0.86, th0, th1, [0.26, 0.25, 0.22, 0.18, 0.13, 0.08], CHITIN_DK)
            sc.chain([wr, (wr + st) / 2 + (0, -0.15, 0), st], [0.28, 0.25, 0.25], CHITIN_DK, k=0.06)
        # mid legs walk alongside
        _beetle_leg(sc, [(s * 3.2, 0.0, 5.4), (s * 6.5, -0.4, 7.8), (s * 7.5, -1.6, 1.4), (s * 7.9, -2.6, 0.15)],
                    [0.5, 0.38, 0.28, 0.2], spines=(1,), seed=3 + s)
        # hind legs arch over the towed axle and push off the ground behind it
        _beetle_leg(sc, [(s * 2.8, 6.6, 5.5), (s * 5.0, 9.0, 8.0), (s * 4.7, 12.2, 2.0), (s * 4.8, 13.1, 0.15)],
                    [0.5, 0.38, 0.28, 0.2], spines=(1,), seed=5 + s)
        for d in ((0.35, -0.45), (-0.25, -0.5)):
            for f in ((s * 7.9, -2.6, 0.15), (s * 4.8, 13.1, 0.15)):
                f = np.array(f)
                sc.capsule(f, f + (s * d[0], d[1] * (1 if f[1] < 0 else -1), 0.05), 0.12, 0.04, CHITIN_DK, k=0.02)
    bc = np.array((0, 3.4, 11.6))                                                                        # wicker howdah
    sc.box(bc, (3.2, 4.0, 1.5), 0.6, WICKER, k=0.25, noise=(0.05, 9, 0))
    for z in (-0.9, 0.0, 0.9):
        sc.box(bc, (3.28, 4.08, 1.55), 0.62, WICKER_DK, k=0.03, clip=((0, 0, 1), bc + (0, 0, z + 0.13)),
               clip2=((0, 0, -1), bc + (0, 0, z - 0.13)), clipk=0.02)
    for x, y in ((-3.0, -3.8), (3.0, -3.8), (-3.0, 3.8), (3.0, 3.8), (0, -4.0), (0, 4.0)):
        sc.capsule(bc + (x, y, -1.2), bc + (x * 1.05, y * 1.02, 2.0), 0.18, 0.12, WICKER_DK, k=0.04)
    sc.ellipsoid(bc + (0, 0, 1.4), (2.7, 3.5, 0.35), fz.MOSS, k=0.1, noise=(0.05, 6, 1))                # moss cushion
    for y in (0.8, 5.8):                                                                                 # girth lashings
        f = np.sqrt(1 - ((y - E[1]) / ES[1]) ** 2)
        sc.torus((0, y, E[2]), (0, 1, 0), ES[0] * f + 0.08, 0.24, Rv=ES[2] * f + 0.08, u=X, colour=fz.BRAMBLE,
                 k=0.05)
        for s in (-1, 1):
            sc.sphere((s * (ES[0] * f + 0.2), y, E[2] + 0.4), 0.38, fz.BRAMBLE, k=0.05)                # knots
    for s in (-1, 1):                                                                                    # root yoke
        sc.chain([(s * 2.4, WY[1], wz), (s * 1.6, 12.1, 3.8), (s * 1.3, 12.5, 8.2), (s * 1.15, 11.4, 10.9),
                  (s * 1.0, 7.0, 11.1)], [0.5, 0.45, 0.45, 0.42, 0.4], fz.BARK, k=0.12, noise=(0.05, 5, 1))
        sc.chain([(s * 0.45, -8.6, 10.5), (s * 1.4, -4.6, 10.3), (s * 1.8, -0.3, 11.4)], [0.17, 0.15, 0.17],
                 fz.BRAMBLE, k=0.04)                                                                   # vine reins
    sc.capsule((-1.3, 12.5, 8.2), (1.3, 12.5, 8.2), 0.42, 0.42, fz.BARK, k=0.1)
    sc.torus((0, 12.5, 8.2), X, 0.5, 0.14, colour=fz.BRAMBLE, k=0.03)
    g0 = bc + (0, -3.6, 1.4)                                                                             # thorn crossbow
    g = g0 + ZUP * 1.5
    sc.capsule(g0, g, 0.24, 0.2, fz.CEDAR_DK, k=0.05)
    d = aim(0.6, 0.08)
    lt = unit(np.cross(d, ZUP))
    sc.capsule(g - d * 2.0, g + d * 3.2, 0.32, 0.26, fz.CEDAR, k=0.05)                                 # stock
    bow = g + d * 2.8
    sc.chain([bow + lt * 3.2 - d * 1.2, bow + lt * 1.6 - d * 0.1, bow, bow - lt * 1.6 - d * 0.1, bow - lt * 3.2 - d * 1.2],
             [0.22, 0.3, 0.38, 0.3, 0.22], fz.CEDAR_DK, k=0.06)
    sc.chain([bow + lt * 3.2 - d * 1.2, g - d * 0.2, bow - lt * 3.2 - d * 1.2], [0.09, 0.09, 0.09], fz.GAUZE, k=0.02)
    sc.capsule(g - d * 0.2 + ZUP * 0.25, g + d * 4.4 + ZUP * 0.25, 0.12, None, fz.CEDAR_LT, k=0.02)    # bolt
    sc.capsule(g + d * 4.4 + ZUP * 0.25, g + d * 5.3 + ZUP * 0.25, 0.22, 0.03, fz.THORN, k=0.02)
    for e in (-1, 1):
        sc.ellipsoid(g + d * 0.4 + ZUP * 0.25 + lt * e * 0.25, (0.25, 0.5, 0.05), fz.FERN, axes=(lt, d), k=0.02)
    mushroom(sc, (2.8, 8.2, 9.0), unit((0.5, 0.4, 1)), 0.8, seed=3)
    mushroom(sc, (3.4, 6.8, 9.0), unit((0.6, 0.2, 1)), 0.55, seed=4)
    moss(sc, (0, 2, 8), 10, 12, 21, zmin=6.0)
    ground_cut(sc)
    return _beast_fig({"head": np.array((-1.7, -10.4, 6.9))})


def fmr_apc(sc):
    """Fae troop carrier, misremembered: a great hollow log on six log-slice wheels under a covered-wagon hood of
    woven wicker, amber eyes glowing in its hollow mouth, a root ram, brambles and knothole firing ports along the
    flanks, a hollow-branch gun with a pinecone magazine, a plank ramp at the back."""
    S = STYLE["fae"]
    fae_materials(sc)
    r, w = 3.2, 2.6
    WY = (-12.5, 0.0, 12.5)
    for x in (-7.6, 7.6):
        for i, y in enumerate(WY):
            log_wheel(sc, (x, y, wheel_z(r)), r, w, seed=i + (x > 0) * 3)
    for y in WY:
        sc.capsule((-7.6, y, wheel_z(r)), (7.6, y, wheel_z(r)), 0.65, 0.65, fz.BARK, k=0.1, noise=(0.05, 5, 1))
    lc, lr = np.array((0, 0, 9.4)), 6.0
    sc.cylinder(lc, (0, 1, 0), lr, 15.5, 0.6, fz.BARK, k=0.15, noise=(0.1, 5, 1))                        # the log
    for e, yy in ((-1, -15.5), (1, 15.5)):
        log_face(sc, lc + (0, yy, 0), (0, e, 0), lr, seed=20 + e)
        sc.cylinder(lc + (0, yy, 0), (0, 1, 0), 4.3, 2.0, 0.3, None, op="s", k=0.1)                    # hollow mouths
    for yy in (-13.45, 13.45):
        sc.cylinder(lc + (0, yy, 0), (0, 1, 0), 4.1, 0.1, 0.05, "#1e140c", k=0.05)                        # dark insides
    for s in (-1, 1):
        sc.sphere((s * 1.3, -13.6, 10.0), 0.55, fz.AMBER, k=0.04, mat="glow")                         # eyes in the dark
    hc = lc + (0, 0, 2.6)                                                                                # wicker hood
    sc.ellipsoid(hc, (5.4, 13.2, 5.6), WICKER, k=0.2, noise=(0.05, 9, 0), clip=((0, 0, -1), hc), clipk=0.05)
    for y in np.linspace(-11.0, 11.0, 6):
        rr = 5.55 * np.sqrt(max(0.05, 1 - (y / 13.4) ** 2))
        sc.torus(hc + (0, y, 0), (0, 1, 0), rr, 0.3, Rv=rr * 5.75 / 5.55, u=X, colour=fz.CEDAR_DK, k=0.05,
                 clip=((0, 0, -1), hc + (0, y, 0.0)), clipk=0.03)                                      # hoops
    for s in (-1, 1):
        sc.capsule(hc + (s * 5.3, -10.0, 0.3), hc + (s * 5.3, 10.0, 0.3), 0.3, None, fz.CEDAR_DK, k=0.05)  # rails
        bramble_run(sc, spiral(lc + (0, -14.0, 0), lc + (0, 14.0, 0),
                               lr, -s * 0.12, phase=(-0.25 if s > 0 else np.pi + 0.25), n=14), seed=30 + s)
        bramble_run(sc, spiral(lc + (0, -14.0, 0), lc + (0, 14.0, 0),
                               lr, s * 0.1, phase=(-0.7 if s > 0 else np.pi + 0.7), n=14), seed=32 + s)
        for y in (-8.0, -1.0, 6.0):
            knot_eye(sc, lc + (s * 12, y, -0.6), (-s, 0, 0), 0.8)                                     # firing ports
        bracket(sc, lc + (s * lr * 0.96, 10.0, -1.8), (s, 0, -0.3), 1.0)
        for x in (s * 1.6, s * 4.0):                                                                    # root ram
            sc.chain([(x * 0.8, -12.5, 4.6), (x * 1.15, -17.0, 4.0), (x * 1.3, -18.4, 1.6), (x * 1.25, -19.0, 0.2)],
                     [0.75, 0.6, 0.45, 0.4], fz.BARK_LT, k=0.15)
    sc.capsule((-5.2, -17.0, 4.0), (5.2, -17.0, 4.0), 0.5, 0.5, fz.BARK_LT, k=0.12)
    a, b = np.array((0, 14.2, 5.6)), np.array((0, 19.4, 0.2))                                            # plank ramp
    rn = slab(sc, a, b, 2.6, 0.25, fz.CEDAR, k=0.06)
    for t in (0.25, 0.5, 0.75):
        p = a + (b - a) * t + rn * 0.22
        sc.box(p, (2.6, 0.06, 0.06), 0.02, fz.CEDAR_DK, axes=(X, unit(b - a)), k=0.01)
    pc = lc + (0, -13.4, lr - 0.3)                                                                      # gun post
    sc.capsule(pc, pc + ZUP * 1.6, 0.4, 0.32, fz.CEDAR_DK, k=0.08)
    d = aim(0.5, 0.06)
    g = pc + ZUP * 1.9
    lt = unit(np.cross(d, ZUP))
    sc.cylinder(g + d * 2.0, d, 0.5, 3.4, 0.15, fz.BARK, k=0.06, noise=(0.04, 6, 1))                   # hollow branch
    sc.cylinder(g + d * 5.4, d, 0.3, 0.6, 0.05, None, op="s", k=0.02)
    sc.torus(g + d * 5.35, d, 0.42, 0.1, colour=fz.CEDAR_LT, k=0.02)
    fz.pinecone(sc, g - lt * 0.95 + d * 0.6, lt, 0.75)                                                   # magazine
    sc.capsule(g - d * 1.4, g - d * 2.6 - ZUP * 0.8, 0.22, 0.18, fz.CEDAR_DK, k=0.04)                  # grip
    for i, (p, s_) in enumerate((((-2.4, -14.0, 15.0), 1.1), ((-3.6, -12.6, 14.4), 0.7), ((2.8, 13.8, 14.6), 0.9))):
        mushroom(sc, p, unit((p[0] * 0.1, 0, 1)), s_, seed=i + 5)
    moss(sc, (0, 0, 12), 15, 26, 33, zmin=10.0)
    leaf_tufts(sc, hc + (0, 0, 2), 9, 18, 34, (fz.LEAF, fz.LEAF_LT, fz.MOSS), size=0.6)
    ground_cut(sc)
    return _beast_fig({"head": np.array((-1.3, -13.6, 10.0))})


def fmr_car(sc, crew=False):
    """Fae car, misremembered as a hearse: a dark burl body with a gaping thorn-toothed grille and knothole eyes for
    headlamps, a cabin roofed by a ribcage of bleached antler under a torn grey shroud whose tatters stream back in
    a wind that isn't there, a cobweb windscreen, a will-o'-wisp lantern hung out front on a crooked antler, and
    empty moss seats behind the twig wheel. crew=True (fmr_car_crewed): at the wheel one of the misremembered
    themselves, a fern soldier in her bark great helm and cedar plates."""
    S = STYLE["fae"]
    fae_materials(sc)
    rng = np.random.default_rng(7)
    DARK = "#1e140c"
    r, w = 2.6, 1.8
    WY = (-10.0, 9.5)
    for x in (-5.9, 5.9):
        for i, y in enumerate(WY):
            log_wheel(sc, (x, y, wheel_z(r)), r, w, seed=i + (x > 0) * 2 + 40)
    for y in WY:
        sc.chain([(-5.9, y, wheel_z(r)), (-2.0, y, 3.6), (2.0, y, 3.6), (5.9, y, wheel_z(r))], [0.5, 0.6, 0.6, 0.5],
                 fz.BARK, k=0.1)                                                                       # root axles
    body_box(sc, (0, 0, 5.6), (4.6, 13.4, 1.8), 1.4, fz.CEDAR_DK, k=0.2, noise=(0.04, 6, 1))          # burl body
    body_box(sc, (0, -9.0, 7.2), (3.6, 4.4, 1.2), 1.1, fz.CEDAR_DK, k=0.3, noise=(0.04, 6, 1))        # bonnet
    sc.box((0, -13.7, 5.9), (2.5, 0.7, 0.85), 0.35, None, op="s", k=0.15)                              # gaping grille
    sc.box((0, -12.95, 5.9), (2.4, 0.15, 0.75), 0.1, DARK, k=0.05)
    for i, x in enumerate(np.linspace(-2.0, 2.0, 7)):                                                    # thorn teeth
        sc.capsule((x, -13.1, 6.7), (x + 0.05, -13.25, 5.75 + 0.25 * (i % 2)), 0.2, 0.04, fz.THORN, k=0.03)
    for x in np.linspace(-1.7, 1.7, 6):
        sc.capsule((x, -13.1, 5.1), (x, -13.25, 5.75), 0.17, 0.04, fz.THORN, k=0.03)
    sc.chain([(-5.0, -13.6, 5.0), (-2.5, -14.0, 5.3), (0, -14.1, 4.9), (2.5, -14.0, 5.3), (5.0, -13.6, 5.0)],
             [0.45, 0.5, 0.45, 0.5, 0.45], fz.BARK, k=0.1)                                               # root bumper
    eyes = [knot_eye(sc, (s * 2.5, -20.0, 7.5), (0, 1, 0), 0.75) for s in (-1, 1)]                     # knothole lamps
    fz.antlers(sc, np.array([0, -11.2, 8.2]), (0, -1, 0), (0, 0, 1), size=1.0, tines=3, spread=1.35)    # antler ears
    for s in (-1, 1):  # burrs where they grow out of the bonnet
        sc.sphere((s * 1.1, -11.2, 8.3), 0.55, fz.BARK_LT, k=0.15, noise=(0.05, 7, 1))
    for s in (-1, 1):
        sc.box((s * 4.62, 0, 5.6), (0.1, 12.0, 0.2), 0.06, fz.BARK, k=0.04)                            # bark trim
        for y in WY:
            fender(sc, (s * 5.9, y, wheel_z(r)), r, w, fz.LEAF)                                         # leaf guards
            top = np.array((s * 5.6, y, wheel_z(r) + r + 0.75))
            sc.chain([top - (0, 2.6, 1.3), top, top + (0, 2.6, -1.3)], [0.14, 0.16, 0.12], fz.LEAF_LT, k=0.04)
    for y in (-1.6, 4.4):                                                                                # moss seats
        sc.box((0, y, 7.7), (3.4, 1.4, 0.5), 0.45, fz.MOSS, k=0.15, noise=(0.05, 6, 1))
        sc.box((0, y + 1.3, 8.9), (3.4, 0.4, 1.2), 0.38, fz.MOSS, k=0.15, noise=(0.05, 6, 1))
    sc.ellipsoid((0, 3.0, 7.0), (4.1, 5.8, 6.7), fz.GAUZE, shell=0.14, k=0.1, noise=(0.04, 5, 0),
                 clip=((0, 0, -1), (0, 0, 11.3)), clipk=0.08)                                           # torn shroud
    for c, rr in (((1.6, 1.0, 12.7), 0.8), ((-1.9, 5.3, 12.3), 0.85), ((0.4, 2.0, 13.6), 0.6)):
        sc.sphere(c, rr, None, op="s", k=0.25)
    RY, hw, z0, apex = (-4.6, -0.3, 3.5, 7.4), 3.9, 7.0, 6.5                                              # antler ribcage
    for j, y in enumerate(RY):
        a = np.linspace(-np.pi / 2, np.pi / 2, 11)
        pts = [np.array((hw * np.sin(t) * (1 + 0.06 * np.cos(t)), y + 0.25 * np.cos(t) * (j - 1.5) * 0.4,
                         z0 + apex * np.cos(t))) for t in a]
        sc.chain(pts, [0.34, 0.3, 0.27, 0.25, 0.24, 0.24, 0.24, 0.25, 0.27, 0.3, 0.34], fz.ANTLER, k=0.08)
        for i in (2, 3, 7, 8):                                                                         # tines
            q = pts[i]
            o = unit(np.array((q[0], 0, q[2] - z0)))
            sc.capsule(q, q + o * 0.9 + (0, 0.3 if i % 2 else -0.3, 0.35), 0.17, 0.04, fz.ANTLER, k=0.04)
    sp = [np.array((0, y, z0 + apex + 0.1 + 0.15 * np.sin(y))) for y in np.linspace(-5.4, 8.4, 8)]       # spine
    sc.chain(sp, [0.28] * 8, fz.ANTLER, k=0.08)
    for q in sp[1:-1]:
        sc.sphere(q + ZUP * 0.15, 0.36, fz.ANTLER, k=0.06)
    for y in (0.9, 5.4):                                                                                 # side tatters
        xe = 4.1 * np.sqrt(1 - ((y - 3.0) / 5.8) ** 2 - (4.3 / 6.7) ** 2) - 0.15
        for s in (-1, 1):
            fz.gauze(sc, (s * xe, y, 11.45), (s * 0.8, 0.1, -1), (0, 1, 0), 3.6, 0.75, fz.GAUZE_MD, rng,
                     wind=np.array((0, 0.8, 0.1)), floor=7.8, n=3)
    for s in (-1, 0, 1):                                                                                 # streaming tails
        fz.gauze(sc, (s * 1.6, 7.4, 7.0 + 6.5 * np.cos(np.arcsin(abs(s) * 1.6 / 3.9))), (s * 0.2, 1, -0.75), (1, 0, 0), 5.2, 0.7,
                 fz.GAUZE if s else fz.GAUZE_DK, rng, wind=np.array((s * 0.2, 0.3, -0.25)), floor=7.6, n=4)
    sc.ellipsoid((0, -4.6, 7.0), (3.75, 0.08, 6.35), fz.GAUZE, k=0.03,
                 clip=((0, 0, -1), (0, 0, 7.4)), clipk=0.02)                                             # cobweb screen
    hub = np.array((0.7, -4.6, 10.4))
    for a in np.linspace(0, np.pi, 7):
        e = np.array((hw * 0.97 * np.cos(a), -4.6, z0 + apex * 0.97 * np.sin(a)))
        for f in (-1, 1):
            sc.capsule(hub + (0, f * 0.07, 0), e + (0, f * 0.07, 0), 0.08, None, fz.GAUZE_TIP, k=0.01)
    for rr in (0.9, 1.7, 2.5):
        pts = [hub + (rr * np.cos(a) * 0.95, 0, rr * np.sin(a) * 1.05) for a in np.linspace(0.15, np.pi + 1.1, 9)]
        pts = [p for p in pts if p[2] > 7.6]
        for f in (-1, 1):
            sc.chain([p + (0, f * 0.07, 0) for p in pts], [0.07] * len(pts), fz.GAUZE_TIP, k=0.01)
    gd = np.array((-1.7, -1.3, 8.15))                       # the driver's seat: a fern soldier sits at the wheel
    wc, wn = np.array((-1.7, -3.5, 10.6)), unit((0, 1, 0.9))                                            # twig wheel
    sc.torus(wc, wn, 0.9, 0.15, colour=fz.CEDAR, k=0.03)
    sc.capsule(wc, (-1.7, -4.9, 6.4), 0.18, 0.24, fz.CEDAR, k=0.06)  # column, rooted well into the body
    wu, _ = perp_frame(wn)
    for a in (0.3, 0.3 + 2 * np.pi / 3, 0.3 + 4 * np.pi / 3):  # three twig spokes join the rim to the column
        o = wu * np.cos(a) + np.cross(wn, wu) * np.sin(a)
        sc.capsule(wc, wc + o * 0.9, 0.12, 0.1, fz.CEDAR, k=0.04)
    arm = [np.array(p) for p in ((0, -4.6, 13.4), (0, -6.4, 14.1), (0, -8.2, 13.8), (0, -8.9, 12.8))]   # wisp lantern
    sc.chain(arm, [0.32, 0.26, 0.22, 0.2], fz.ANTLER, k=0.06)
    lc = np.array((0, -8.9, 11.0))
    sc.capsule(lc + ZUP * 1.9, lc + ZUP * 1.4, 0.38, 0.3, fz.BARK, k=0.04)
    for a in np.linspace(0, 2 * np.pi, 5, endpoint=False):
        o = np.array((np.cos(a), np.sin(a), 0))
        sc.chain([lc + ZUP * 1.4 + o * 0.25, lc + o * 0.72, lc - ZUP * 1.0 + o * 0.15], [0.13, 0.13, 0.12],
                 fz.CEDAR_DK, k=0.03)
    sc.sphere(lc - ZUP * 1.05, 0.2, fz.CEDAR_DK, k=0.03)
    sc.sphere(lc, 0.66, fz.AMBER, k=0.04, mat="glow")
    sc.cylinder((0, 13.6, 6.0), (0, 1, 0), 2.0, 0.4, 0.2, fz.BARK, k=0.08)                             # spare slice
    log_face(sc, (0, 14.0, 6.0), (0, 1, 0), 2.0, seed=44)
    sc.capsule((1.4, -11.6, 8.4), (2.2, -7.2, 8.42), 0.08, None, fz.BARK, k=0.01)                       # a crack
    moss(sc, (0, 0, 7), 11, 10, 47, zmin=5.5)
    if not crew:  # the hearse standing empty: the close-up looks at the grille under the antler ears
        ground_cut(sc)
        return _beast_fig({"head": np.array((0.0, -12.0, 7.6))})
    import crews_a as ca  # (here: crews_a imports this module) the driver, one of the misremembered themselves:
    f, P = ca.seated(sc, "fae", 83, gd, s=0.42, hands=ca.wheel_grips(wc, wn, 0.9),  # bark helm, cedar plates,
                     lean=0.15, head_tilt=0.1)                                         # leaf scales, gauze
    ground_cut(sc)
    return _beast_fig({"head": P.w(f.J["head"])})


def fmr_tanker(sc):
    """Fae tanker, misremembered: a great cedar cask of glowing sap hooped in willow and bramble on a plank bed,
    held in forked branches. The cab is a hollowed bark stump on root flares: its windscreen a gaping hollow with
    a burl lip and a root mullion, something amber-eyed sitting in the dark behind it, knothole side windows, a
    shelf-fungus sun visor, and twin hollow-branch stacks breathing grey wisps. A log runs forward for a bonnet,
    its sawn rings the radiator, with acorn-cup headlamps and a root bumper."""
    S = STYLE["fae"]
    fae_materials(sc)
    rng = np.random.default_rng(63)
    DARK = "#1e140c"
    r, w = 3.2, 2.4
    WY = (-15.5, 8.5, 14.0)
    for x in (-7.0, 7.0):
        for i, y in enumerate(WY):
            log_wheel(sc, (x, y, wheel_z(r)), r, w, seed=i + (x > 0) * 3 + 50)
    for y in WY:
        sc.capsule((-7.0, y, wheel_z(r)), (7.0, y, wheel_z(r)), 0.65, 0.65, fz.BARK, k=0.1, noise=(0.05, 5, 1))
        for s in (-1, 1):
            sc.capsule((s * 3.0, y, wheel_z(r)), (s * 3.0, y, 4.8), 0.5, 0.45, fz.BARK, k=0.1)
    sc.box((0, -1.0, 4.8), (4.6, 19.5, 0.6), 0.2, fz.CEDAR_DK, k=0.1)                                 # plank bed
    for x in (-2.3, 0.0, 2.3):
        sc.box((x, -1.0, 5.42), (0.05, 19.3, 0.05), 0.02, fz.BARK, k=0.01)
    yc, zc = 6.0, 10.8                                                                                  # the cask
    rad = lambda yy: 4.6 + 0.8 * (1 - (yy / 10.5) ** 2)
    for yy in np.linspace(-9.8, 9.8, 8):
        sc.cylinder((0, yc + yy, zc), (0, 1, 0), rad(yy), 1.45, 0.2, fz.CEDAR, k=0.6, noise=(0.03, 8, 1))
    for i in range(14):                                                                                  # stave seams
        th = i * 2 * np.pi / 14
        o = np.array((np.cos(th), 0, np.sin(th)))
        if o[2] < -0.5:
            continue
        sc.chain([np.array((0, yc + yy, zc)) + o * (rad(yy) - 0.02) for yy in np.linspace(-10.4, 10.4, 7)],
                 [0.07] * 7, fz.CEDAR_DK, k=0.02)
    for e in (-1, 1):
        log_face(sc, (0, yc + e * 11.2, zc), (0, e, 0), 4.9, seed=55 + e)
    for i, yy in enumerate((-8.2, -3.0, 3.0, 8.2)):                                                     # willow hoops
        sc.torus((0, yc + yy, zc), (0, 1, 0), rad(yy) + 0.05, 0.34, colour=fz.BARK_LT if i % 3 else fz.MOSS, k=0.06,
                 noise=(0.04, 8, 2))
    bramble_run(sc, spiral((0, yc - 6.0, zc), (0, yc + 6.0, zc), lambda t: rad(-6.0 + 12.0 * t) + 0.05, 1.2,
                           phase=0.6, n=18), seed=57)
    for y in (-1.0, 6.0, 13.0):                                                                          # forked cradles
        for s in (-1, 1):
            sc.capsule((s * 2.4, y, 5.2), (s * 4.7, y, 8.4), 0.55, 0.45, fz.BARK, k=0.12)
            sc.capsule((s * 3.2, y, 6.2), (s * 3.4, y + 1.0, 8.0), 0.3, 0.2, fz.BARK, k=0.08)
    top = np.array((0, yc, zc + rad(0)))                                                                 # bung, oozing sap
    sc.capsule(top - ZUP * 0.4, top + ZUP * 0.8, 0.6, 0.5, fz.BARK, k=0.1)
    sc.ellipsoid(top + (0.8, 0.6, -0.05), (1.2, 0.9, 0.18), fz.AMBER, k=0.08, mat="glow")
    sc.chain([top + (1.6, 0.6, -0.2), top + (2.8, 0.7, -0.9), top + (3.6, 0.8, -2.0)], [0.22, 0.18, 0.24], fz.AMBER,
             k=0.08, mat="glow")
    sc.capsule((0, yc + 11.0, zc - 2.2), (0, yc + 12.6, zc - 2.6), 0.35, 0.3, fz.CEDAR_DK, k=0.05)       # tap
    sc.sphere((0, yc + 12.7, zc - 3.1), 0.28, fz.AMBER, k=0.04, mat="glow")
    cab = np.array((0, -14.6, 9.0))                                                                     # stump cab
    body_box(sc, cab, (4.2, 3.0, 4.0), 1.6, fz.BARK, k=0.2, noise=(0.1, 4, 1))
    for x in np.linspace(-2.4, 2.4, 5):                                                                  # bark furrows
        sc.capsule(cab + (x, 3.02, -2.4), cab + (x + 0.15, 3.02, 2.4), 0.2, 0.14, fz.BARK_LT, k=0.08)
    for y in (-1.6, 0.0, 1.6):
        for s in (-1, 1):
            sc.capsule(cab + (s * 4.22, y, -2.4), cab + (s * 4.22, y + 0.2, 2.4), 0.2, 0.14, fz.BARK_LT, k=0.08)
    for a in np.linspace(0, 2 * np.pi, 8, endpoint=False):                                              # root flares
        o = np.array((np.cos(a) * 1.0, np.sin(a) * 0.75, 0))
        if o[1] < -0.5:
            continue
        sc.capsule(cab + o * 3.8 + ZUP * -1.6, cab + o * 5.0 + ZUP * -3.7, 0.9, 0.45, fz.BARK, k=0.25,
                   noise=(0.06, 5, 1))
    ws = cab + (0, -3.0, 2.0)                                                                           # gaping windscreen
    sc.ellipsoid(ws, (2.9, 1.5, 1.35), None, op="s", k=0.3)
    sc.ellipsoid(ws + (0, 1.35, 0), (2.8, 0.3, 1.25), DARK, k=0.05)
    sc.ellipsoid(ws + (0, 1.05, -0.25), (2.3, 0.75, 1.1), DARK, k=0.3)                                 # a shape within
    sc.torus(ws, (0, -1, 0), 3.0, 0.42, Rv=1.45, u=X, colour=fz.BARK_LT, k=0.12, noise=(0.05, 5, 1))   # burl lip
    sc.chain([ws + (0.1, 0.05, -1.4), ws + (-0.2, 0.15, 0.0), ws + (0.15, 0.05, 1.4)], [0.3, 0.24, 0.3], fz.BARK,
             k=0.06)                                                                                   # root mullion
    for x in (-1.3, 1.3):
        sc.sphere(ws + (x, 0.4, 0.15), 0.5, fz.AMBER, k=0.03, mat="glow")                            # the driver
    for s in (-1, 1):                                                                                    # knot windows
        sw = cab + (s * 4.2, -0.5, 1.6)
        sc.ellipsoid(sw, (1.1, 1.3, 1.0), None, op="s", k=0.25)
        sc.ellipsoid(sw - (s * 0.95, 0, 0), (0.25, 1.2, 0.95), DARK, k=0.05)
        sc.torus(sw, (s, 0, 0), 1.35, 0.32, Rv=1.05, u=(0, 1, 0), colour=fz.BARK_LT, k=0.1)
    vz = cab + (0, -2.7, 3.75)                                                                           # fungus visor
    sc.ellipsoid(vz, (3.5, 1.5, 0.38), fz.BARK_LT, k=0.12, noise=(0.03, 6, 0))
    for f in (0.55, 0.8):
        sc.torus(vz + (0, 0.3, 0.2), ZUP, 3.5 * f, 0.07, Rv=1.5 * f, colour=fz.BARK, k=0.02)
    sc.ellipsoid(vz + (0, 0.15, -0.35), (3.2, 1.3, 0.1), GILL, k=0.03)
    for s in (-1, 1):                                                                                    # wisp stacks
        b0 = np.array((s * 3.7, -11.2, 5.4))
        st = [b0, b0 + (s * 0.15, 0.05, 4.5), b0 + (s * 0.05, -0.1, 8.0), b0 + (s * 0.25, 0.1, 10.0)]
        sc.chain(st, [0.7, 0.6, 0.55, 0.55], fz.BARK, k=0.1, noise=(0.05, 5, 1))
        sc.torus(st[-1], ZUP, 0.55, 0.16, colour=fz.BARK_LT, k=0.04)
        sc.cylinder(st[-1], ZUP, 0.38, 0.8, 0.05, None, op="s", k=0.04)
        sc.cylinder(st[-1] - ZUP * 0.5, ZUP, 0.4, 0.05, 0.02, DARK, k=0.02)
        sc.capsule(st[1], cab + (s * 3.4, 3.0, 0.0), 0.3, 0.3, fz.BARK, k=0.08)                          # stay
        fz.gauze(sc, st[-1] + (0, 0.5, 0.05), (s * 0.15, 0.35, 1), (1, 0, 0), 3.4, 0.38, fz.GAUZE_MD, rng,
                 wind=np.array((0, 1.0, 0.2)), n=4)
        fender(sc, (s * 7.0, -15.5, wheel_z(r)), r, w, fz.BARK_LT)                                      # bark guards
        cp = np.array((s * 3.5, -20.6, 6.1))                                                              # acorn lamps
        sc.ellipsoid(cp, (0.85, 0.7, 0.85), fz.CONE, k=0.08, clip=((0, -1, 0), cp + (0, -0.15, 0)), clipk=0.03,
                     noise=(0.06, 9, 0))
        sc.sphere(cp + (0, -0.25, 0), 0.62, fz.AMBER, k=0.04, mat="glow")
        sc.capsule(cp + (0, 0.5, -0.3), (s * 3.4, -19.8, 5.2), 0.3, 0.3, fz.CEDAR_DK, k=0.06)
    log(sc, (0, -16.6, 7.4), (0, -21.3, 7.4), 2.3, seed=61, faces=(False, True))                       # log bonnet
    for x in (-1.2, 1.2):
        sc.capsule((x, -21.5, 5.6), (x, -21.5, 9.2), 0.14, None, fz.CEDAR_DK, k=0.02)                   # cut slots
    sc.chain([(-5.0, -20.2, 4.6), (-2.6, -21.3, 4.85), (0, -21.6, 4.6), (2.6, -21.3, 4.85), (5.0, -20.2, 4.6)],
             [0.5, 0.55, 0.5, 0.55, 0.5], fz.BARK_LT, k=0.15)                                           # root bumper
    bramble_run(sc, spiral((0, -17.0, 7.4), (0, -20.8, 7.4), 2.35, 0.8, phase=0.3, n=9), seed=64, r=0.2)
    moss(sc, (0, yc, zc), 9, 14, 62, zmin=12.0)
    ground_cut(sc)
    return _beast_fig({"head": ws + (-1.3, 0.4, 0.15)})


SCALE = 1.7  # the builders are drawn small; this brings them up to tabletop size next to 28 mm figures


def _mk(fn, *args, s=SCALE):
    def build(sc):
        with sc.scaled(s, pivot=(0.0, 0.0, 0.0)):
            fig = fn(sc, *args)
        fig.J["head"] = np.asarray(fig.J["head"]) * s
        return fig
    build.__doc__ = fn.__doc__ or f"{args[0]} {fn.__name__}"
    return build


# ---------------------------------------------------------------- squad livery: crisp white paint, probed on
DIGITS = {"1": ("010", "110", "010", "010", "111"), "2": ("111", "001", "111", "100", "111"),
          "3": ("111", "001", "011", "001", "111"), "4": ("101", "101", "111", "001", "001"),
          "7": ("111", "001", "010", "010", "010")}
SQ_NUMBER = dict(tank="17", jeep="24", apc="31", car="12", tanker="43")


def _hit(sc, o, d, reach=16.0):
    return sc.surface(np.asarray(o, float), d, reach=reach, step=0.04)


def _runs(samples, key, tol):
    """Split (t, q) samples into runs where key(q) changes by less than tol between neighbours (one flat face)."""
    runs, cur = [], []
    for t, q in samples:
        if q is not None and cur and abs(key(q) - key(cur[0][1])) < tol:  # vs the run's start: no slow curves
            cur.append((t, q))
            continue
        if len(cur) >= 4:
            runs.append(cur)
        cur = [(t, q)] if q is not None else []
    if len(cur) >= 4:
        runs.append(cur)
    return runs


def _flank_normal(sc, s, y, z):
    """Outward normal of the flank at (y, z), from two probes a little above and below."""
    side = np.array([-s, 0, 0.0])
    a, b = _hit(sc, (s * 16.0, y, z + 0.2), side), _hit(sc, (s * 16.0, y, z - 0.2), side)
    if a is None or b is None or abs(a[0] - b[0]) > 0.3:
        return np.array([s, 0, 0.0])
    t = a - b
    n = unit(np.array([-t[2], 0.0, t[0]]))
    return n if n[0] * s > 0 else -n


def _number_spot(sc, s, w, h):
    """A flat, upright patch of flank big enough for the number (w along y, h tall): every probe across it must land
    on the same plane, so the digits never wrap onto wheels, recesses or rivets."""
    side = np.array([-s, 0, 0.0])
    for zc in np.arange(10.0, 3.0, -0.25):
        for yc in (-3.0, 0.0, -6.0, 3.0, 6.0, -9.0):
            c = _hit(sc, (s * 16.0, yc, zc), side)
            if c is None:
                continue
            flat = True
            for fy in np.linspace(-0.5, 0.5, 7):
                for fz in np.linspace(-0.5, 0.5, 5):
                    q = _hit(sc, (s * 16.0, yc + fy * w, zc + fz * h), side)
                    if q is None or abs(q[0] - c[0]) > 0.12:
                        flat = False
                        break
                if not flat:
                    break
            if flat:
                return c
    return None


def sq_livery(sc, kind):
    """White hull bands across the deck front and rear, a stripe along both flanks and the tactical number on each
    side. Thin decal plates rather than paint points: flat hull faces decimate to a few big triangles, which smear
    point paint. Every plate is fitted to a run of probe hits on one flat face, so nothing floats or buries."""
    W = SQP["WHITE"]
    T = 0.05  # half thickness: part sunk into the skin, part proud
    down = np.array([0, 0, -1.0])
    v = np.array([0, 1.0, 0])
    flank = {}
    for s in (-1, 1):
        # the hull side is the widest thing at mid-length (turrets and cabs sit further in): the stripe runs a
        # little under the top of that widest band
        side = np.array([-s, 0, 0.0])
        hits = [(z, _hit(sc, (s * 16.0, 0.0, z), side)) for z in np.arange(18.0, 2.0, -0.2)]
        hits = [(z, abs(q[0])) for z, q in hits if q is not None]
        if not hits:
            continue
        xmax = max(x for _, x in hits)
        wide = [z for z, x in hits if x > xmax - 0.6]
        ztop = max(wide)
        flank[s] = (xmax, ztop - 0.9 if any(abs(z - (ztop - 0.9)) < 0.11 for z in wide) else ztop - 0.4)
    xin = min((f[0] for f in flank.values()), default=11.0) - 0.4
    zfloor = max((f[1] for f in flank.values()), default=0.0) + 0.3
    # bands across the deck: one plate per flat stretch the down-probes find (deck, turret roof, engine deck)
    for yb in (-9.5, 9.0):
        samples = [(x, _hit(sc, (x, yb, 24.0), down, 22.0)) for x in np.arange(-xin, xin + 0.01, 0.2)]
        for run in _runs(samples, lambda q: q[2], 0.08):
            x0, x1 = run[0][0], run[-1][0]
            z = max(q[2] for _, q in run)
            if z < zfloor:  # below the flank stripe: a tyre or mudguard top, not the deck
                continue
            sc.box(((x0 + x1) / 2, yb, z + T * 0.4), ((x1 - x0) / 2 + 0.08, 0.45, T), 0.02, W, k=0.02)
    for s, (xs, zs) in flank.items():
        side = np.array([-s, 0, 0.0])
        samples = [(y, _hit(sc, (s * 16.0, y, zs), side)) for y in np.arange(-16.0, 16.01, 0.2)]
        # the hull plane only: tyres and mudguards stand proud of it
        samples = [(y, q if q is not None and abs(abs(q[0]) - xs) < 0.35 else None) for y, q in samples]
        for run in _runs(samples, lambda q: q[0], 0.1):
            y0, y1 = run[0][0], run[-1][0]
            n = _flank_normal(sc, s, (y0 + y1) / 2, zs)
            depth = max(abs(q[0]) for _, q in run) * s  # the outermost hit, so the plate never sinks out of sight
            c = np.array([depth, (y0 + y1) / 2, zs]) + n * T * 0.4
            sc.box(c, (T, (y1 - y0) / 2 + 0.08, 0.3), 0.02, W, axes=(n, v), k=0.02)
        # the tactical number on a flat upright patch, solid square pixels
        num = SQ_NUMBER.get(kind, "17")
        px = 0.5
        w, h = (len(num) * 4 - 1) * px, 5 * px
        c = _number_spot(sc, s, w + 0.4, h + 0.4)
        if c is None:
            continue
        for k, ch in enumerate(num):
            for r, row in enumerate(DIGITS[ch]):
                for cc, bit in enumerate(row):
                    if bit != "1":
                        continue
                    # reading order: the front (-y) is on the left of the right flank, the right of the left
                    dy = -w / 2 + (k * 4 + cc + 0.5) * px
                    dz = h / 2 - (r + 0.5) * px
                    p = c + np.array([s * T * 0.4, s * dy, dz])
                    sc.box(p, (T, px / 2 + 0.01, px / 2 + 0.01), 0.01, W, axes=(np.array([s, 0, 0.0]), v), k=0.01)


def _sq_vehicle(fn):
    def build(sc, f):
        fig = fn(sc, f)
        sq_livery(sc, fn.__name__)
        return fig
    build.__doc__ = fn.__doc__
    build.__name__ = fn.__name__
    return build


VEHICLES = {}
for _f in ("lg", "sq", "rd"):
    for _fn in (tank, jeep, apc, car, tanker):
        VEHICLES[f"{_f}_{_fn.__name__}"] = _mk(_sq_vehicle(_fn) if _f == "sq" else _fn, _f)
for _fn in (ma_tank, ma_jeep, ma_apc, ma_car, ma_tanker, ct_tank, ct_jeep, ct_apc, ct_car, ct_tanker,
            fmr_tank, fmr_jeep, fmr_apc, fmr_car, fmr_tanker):
    VEHICLES[_fn.__name__] = _mk(_fn)
VEHICLES["fmr_car_crewed"] = _mk(fmr_car, True)  # the hearse with a fern soldier at the wheel
VEHICLES["wasteland_bus"] = _mk(bus, s=1.3)
VEHICLES["catapult"] = _mk(catapult, s=1.5)
