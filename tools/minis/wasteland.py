"""Raider vehicles, rebuilt banged-up and punk: overrides the generic rd_* builds from vehicles.py (registered
after VEHICLES in characters.py, so these names win). Everything is scrap welded onto scrap: mismatched riveted
panels, primer and rust, dents and bullet holes, rams and cow-catchers bristling with spikes, chains, sandbags,
jerrycans, skull and flame decals in the gang's oxblood and bone, smoking stacks.
Front faces -Y, ground z = 0, drawn small and scaled by vehicles._mk like the rest of the motor pool."""
import numpy as np

from scene import unit, shade, perp_frame
from characters2 import _beast_fig
import vehicles as vh
from vehicles import _mk, tyre, track, lamp, spare, jerrycan, slab, dents, wheel_z, ground_cut, aim, X
from raiders import K

P = dict(RUST="#6e4c38", RUST_DK="#4e3222", RUST_LT="#7e5a40", SCRAP=K["SCRAP"], DK=K["SCRAP_DK"], STEEL="#8e8a82",
         PRIMER="#56544a", PRIMER_LT="#6a665a", OX="#58241e", BONE="#bfb28c", DUST="#9a8668", TYRE=K["RUBBER"],
         GLASS="#2e3a34", FIRE=K["FIRE"], LIGHT="#ffd27a", WOOD=K["WOOD"], OLIVE="#56603a", HAZ="#a08430",
         BLACK="#1c1a18", SAND="#857252", LEATHER=K["LEATHER"], SOOT="#3a3634", FLAME="#8e3e1e", RUST_BR="#6a4a36")
S = dict(vh.STYLE["rd"], tyre=P["TYRE"], metal=P["STEEL"], dark=P["DK"], trim=P["SCRAP"], light=P["LIGHT"],
         glass=P["GLASS"])
Z = np.array([0, 0, 1.0])
RUSTC = (P["RUST_DK"], P["RUST_BR"], P["RUST"])


def mats(sc, *extra):
    vh.materials(sc, S)
    sc.material("matte", P["RUST"], P["RUST_DK"], P["RUST_LT"], P["PRIMER"], P["PRIMER_LT"], P["OX"], P["BONE"],
                P["DUST"], P["OLIVE"], P["HAZ"], P["BLACK"], P["SAND"], P["SOOT"], P["FLAME"], P["WOOD"], P["TYRE"], P["RUST_BR"],
                "#9a5a26", *extra)
    sc.material("metal", P["STEEL"], P["DK"], P["SCRAP"])
    sc.material("leather", P["LEATHER"])
    sc.material("satin", P["GLASS"])
    sc.material("glow", P["FIRE"], P["LIGHT"])


# ---------------------------------------------------------------- scrap detail
def frame_of(n):
    n = unit(n)
    u = unit(np.cross(Z, n)) if abs(n[2]) < 0.9 else np.array([1.0, 0, 0])
    return n, u, np.cross(n, u)


def patch(sc, c, n, half, colour, rivet=True, tilt=0.0, th=0.14):
    """A riveted scrap panel laid on a face (outward normal n), slightly askew."""
    n, u, v = frame_of(n)
    u, v = u * np.cos(tilt) + v * np.sin(tilt), v * np.cos(tilt) - u * np.sin(tilt)
    c = np.asarray(c, float)
    sc.box(c, (half[0], half[1], th), 0.06, colour, axes=(u, v), k=0.04, noise=(0.03, 5, 1))
    if rivet:
        for su in (-1, 1):
            for sv in (-1, 1):
                sc.sphere(c + n * th + u * su * (half[0] - 0.3) + v * sv * (half[1] - 0.3), 0.14, P["STEEL"], k=0.02)


def probe(sc, centre, d, reach=14.0):
    d = unit(d)
    return sc.surface(np.asarray(centre, float) + d * reach, -d, reach=reach)


def bullet_holes(sc, centre, reach, n, seed, zmin=1.5, zmax=99.0, spread=(1, 1, 0.5), cluster=0.0):
    """Holes punched in the skin: a pit with a dark bottom and a tiny bright burr. cluster > 0 strings them out
    in short bursts."""
    rng = np.random.default_rng(seed)
    done = 0
    for _ in range(n * 3):
        if done >= n:
            break
        d = unit(rng.normal(size=3) * spread)
        q = probe(sc, centre, d, reach)
        if q is None or not (zmin < q[2] < zmax):
            continue
        burst = [q] if not cluster else [q + np.cross(d, Z) * cluster * j + Z * rng.normal(0, 0.15) for j in range(3)]
        for p in burst:
            sc.sphere(p, 0.45, None, op="s", k=0.03)
            sc.sphere(p - d * 0.55, 0.38, P["BLACK"], k=0.02)
            done += 1


def hole_row(sc, a, b, n, d):
    """A strafing burst stitched along a panel: holes punched in along d from outside."""
    a, b, d = np.asarray(a, float), np.asarray(b, float), unit(d)
    rng = np.random.default_rng(int(abs(a).sum() * 10))
    for t in np.linspace(0, 1, n):
        p = a + (b - a) * t + Z * rng.normal(0, 0.2)
        q = sc.surface(p + d * 3.0, -d, reach=4.0)
        if q is None:
            continue
        sc.sphere(q, 0.45, None, op="s", k=0.03)
        sc.sphere(q - d * 0.55, 0.38, P["BLACK"], k=0.02)


def skull_decal(sc, c, n, s, colour=None, eye=None):
    """A painted skull-and-crossbones on a face: low relief so it reads as paint on the metal."""
    colour = colour or P["BONE"]
    n, u, v = frame_of(n)
    c = np.asarray(c, float)
    th = 0.05
    for sg in (-1, 1):  # crossbones behind
        a, b = c + (u * sg - v) * 1.25 * s, c + (-u * sg + v) * 0.95 * s - v * 1.3 * s
        sc.capsule(a, b, 0.18 * s, None, colour, k=0.03)
        for p in (a, b):
            sc.sphere(p + u * 0.12 * s, 0.22 * s, colour, k=0.03)
    sc.ellipsoid(c + v * 0.25 * s + n * th, (0.85 * s, 0.85 * s, 0.1), colour, axes=(u, v), k=0.05)
    sc.box(c - v * 0.55 * s + n * th, (0.48 * s, 0.32 * s, 0.1), 0.1 * s, colour, axes=(u, v), k=0.05)
    for sg in (-1, 1):
        sc.ellipsoid(c + u * sg * 0.33 * s + v * 0.12 * s + n * (th + 0.06), (0.22 * s, 0.24 * s, 0.06),
                     eye or P["BLACK"], axes=(u, v), k=0.02)
    sc.ellipsoid(c - v * 0.22 * s + n * (th + 0.06), (0.09 * s, 0.13 * s, 0.05), P["BLACK"], axes=(u, v), k=0.02)
    for i in range(-2, 3):
        sc.box(c - v * 0.62 * s + u * i * 0.17 * s + n * (th + 0.06), (0.025 * s, 0.17 * s, 0.04), 0.01,
               P["BLACK"], axes=(u, v), k=0.01)


def flame_decal(sc, base0, base1, up, n, h, colour=None, seed=0):
    """Painted hot-rod flames licking back along a flank from base0 to base1."""
    colour = colour or P["FLAME"]
    rng = np.random.default_rng(seed)
    base0, base1, up, n = (np.asarray(a, float) for a in (base0, base1, up, n))
    along = unit(base1 - base0)
    L = np.linalg.norm(base1 - base0)
    sc.box((base0 + base1) / 2 + up * 0.25 * h + n * 0.06, (L / 2, h * 0.28, 0.07), 0.1, colour,
           axes=(along, up), k=0.03)
    for i, t in enumerate(np.linspace(0.05, 0.9, 6)):
        p = base0 + along * L * t + up * 0.35 * h
        ln = h * rng.uniform(0.55, 1.0) * (1.0 - 0.3 * t)
        tip = p + up * ln * 0.55 + along * ln * 1.3
        sc.chain([p + n * 0.06, (p + tip) / 2 + up * 0.25 * h * 0.5 + n * 0.06, tip + n * 0.06],
                 [0.32 * h * 0.5, 0.22 * h * 0.5, 0.05], colour if i % 2 == 0 else "#9a5a26", k=0.05)


def hazard(sc, c, along, up, n, L, h, k=6):
    """Yellow-and-black hazard chevrons painted on a plate."""
    c, along, up, n = (np.asarray(a, float) for a in (c, along, up, n))
    along, up = unit(along), unit(up)
    sc.box(c + n * 0.04, (L, h, 0.06), 0.04, P["HAZ"], axes=(along, up), k=0.02)
    for i in range(k):
        t = -L + (i + 0.5) * 2 * L / k
        ax = unit(along + up * 0.9)
        sc.box(c + along * t + n * 0.09, (0.22 * L / k * 2.4, h * 1.05, 0.04), 0.02, P["BLACK"],
               axes=(ax, np.cross(n, ax)), k=0.01, clip=(up, c + up * h), clip2=(-up, c - up * h))


def spikes(sc, a, b, n, d, length=1.6, r=0.32, colour=None):
    vh.spike_row(sc, a, b, n, d, colour or P["STEEL"], length, r)


def chain(sc, a, b, sag=1.2, link=0.32, colour=None):
    """A hanging chain of alternating links between two welded points."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    L = np.linalg.norm(b - a)
    n = max(4, int(L / (link * 2.2)))
    pts = [a + (b - a) * t - Z * sag * 4 * t * (1 - t) for t in np.linspace(0, 1, n + 1)]
    for i in range(n):
        p, q = pts[i], pts[i + 1]
        d = unit(q - p)
        side = unit(np.cross(d, Z)) if i % 2 else Z
        sc.torus((p + q) / 2, side, link, link * 0.32, Rv=link * 1.5, u=d, colour=colour or P["DK"], k=0.02)


def sandbag(sc, c, yaw=0.0, colour=None):
    ax = (np.cos(yaw), np.sin(yaw), 0)
    sc.ellipsoid(c, (1.35, 0.75, 0.5), colour or P["SAND"], axes=(ax, (-np.sin(yaw), np.cos(yaw), 0)), k=0.15,
                 noise=(0.06, 5, 1))
    sc.torus(np.asarray(c) + np.array(ax) * 1.05, ax, 0.42, 0.08, colour=P["LEATHER"], k=0.04)


def barbed(sc, a, b, r=0.45, turns=None):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a)
    u, v = perp_frame(d)
    L = np.linalg.norm(b - a)
    turns = turns or int(L / 1.1)
    m = turns * 8
    pts = [a + d * L * i / m + (u * np.cos(i * np.pi / 4) + v * np.sin(i * np.pi / 4)) * r for i in range(m + 1)]
    sc.chain(pts, [0.07] * len(pts), P["DK"], k=0.02)
    for p in pts[::5]:
        sc.capsule(p - u * 0.18, p + u * 0.18, 0.05, None, P["DK"], k=0.01)


def stack(sc, a, b, r=0.55, smoke=False):
    """Exhaust stack with a scorched lip and a puff of soot."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = unit(b - a)
    sc.capsule(a, b, r, r * 0.9, P["DK"], k=0.05)
    sc.cylinder(b, d, r * 1.25, 0.25, 0.08, P["SOOT"], k=0.03)
    sc.cylinder(b + d * 0.2, d, r * 0.7, 0.4, 0.02, None, op="s", k=0.02)
    if smoke:
        sc.chain([b + d * 0.3, b + d * 1.6 + (0.3, 0.8, 0), b + d * 3.0 + (0.6, 1.8, 0.4)], [0.5, 0.9, 1.3],
                 "#4a4644", k=0.5, noise=(0.18, 2, 3))


def skull3d(sc, c, fwd, s=1.0, colour=None):
    """A real skull bolted on as a trophy (cow-catcher, hood, turret)."""
    colour = colour or P["BONE"]
    f, u, v = frame_of(fwd)
    c = np.asarray(c, float)
    sc.sphere(c + v * 0.25 * s, 0.85 * s, colour, k=0.1)
    sc.ellipsoid(c + f * 0.45 * s - v * 0.35 * s, (0.55 * s, 0.5 * s, 0.55 * s), colour, axes=(u, v), k=0.25)
    for sg in (-1, 1):
        sc.sphere(c + f * 0.75 * s + u * sg * 0.32 * s + v * 0.1 * s, 0.24 * s, None, op="s", k=0.05)
        sc.sphere(c + f * 0.55 * s + u * sg * 0.32 * s + v * 0.1 * s, 0.16 * s, P["BLACK"], k=0.02)
    sc.sphere(c + f * 0.95 * s - v * 0.28 * s, 0.12 * s, None, op="s", k=0.03)
    for i in range(-2, 3):
        sc.box(c + f * 0.92 * s - v * 0.68 * s + u * i * 0.13 * s, (0.05 * s, 0.05 * s, 0.1 * s), 0.02, colour,
               axes=(u, v), k=0.01)


def spiked_tyre(sc, c, r, w, flat=False):
    c = np.asarray(c, float)
    tyre(sc, c, r, w, S, flat=flat, hub=P["DK"])
    side = 1.0 if c[0] >= 0 else -1.0
    o = c + X * side * (w / 2 + 0.2)
    sc.cylinder(o, X, r * 0.6, 0.12, 0.08, P["RUST"], k=0.05)  # rusty hubcap
    sc.capsule(o, o + X * side * 1.5, 0.35, 0.04, P["STEEL"], k=0.03, sharp=1.0)  # scythe hub spike
    for a in np.linspace(0, 2 * np.pi, 5, endpoint=False):
        sc.sphere(o + X * side * 0.12 + np.array([0, np.cos(a), np.sin(a)]) * r * 0.38, 0.14, P["STEEL"], k=0.02)


def cowcatcher(sc, y, z0, z1, half_w, depth=2.6, colour=None, n_bars=7, skull=True):
    """Welded plough of pipe and rebar: a raked frame of bars sweeping forward to a point, spikes along the lip."""
    colour = colour or P["DK"]
    tip_y = y - depth
    for i, x in enumerate(np.linspace(-half_w, half_w, n_bars)):
        frac = abs(x) / half_w
        sc.capsule((x, y, z1), (x * 0.85, tip_y + depth * frac * 0.7, z0), 0.28, 0.28, colour, k=0.05)
    sc.capsule((-half_w, y - 0.1, z1), (half_w, y - 0.1, z1), 0.35, None, colour, k=0.05)
    pts = [(x * 0.85, tip_y + depth * abs(x) / half_w * 0.7, z0) for x in np.linspace(-half_w, half_w, 9)]
    sc.chain(pts, [0.4] * len(pts), colour, k=0.05)
    for p in pts[::2]:
        sc.capsule(p, np.asarray(p) + (0, -1.6, 0.25), 0.3, 0.04, P["STEEL"], k=0.03, sharp=1.0)
    if skull:
        skull3d(sc, (0, y - 0.6, z1 + 0.8), (0, -1, 0.15), 0.9)


def wheel_hang(sc, xs, ys, z, top):
    vh.running_gear(sc, xs, ys, z, top, S)


def flag(sc, base_pt, h, colour, w=3.0, hh=1.8, seed=0):
    """A tattered gang flag on a whip pole."""
    b = np.asarray(base_pt, float)
    t = b + (0, 0.6, h)
    sc.capsule(b, t, 0.16, 0.1, P["DK"], k=0.03)
    rng = np.random.default_rng(seed)
    pts = [t - Z * 0.3 + (0, 0.08 + w * i / 5, -0.25 * i + rng.normal(0, 0.1)) for i in range(6)]
    for i, p in enumerate(pts[1:], 1):
        sc.box(p - (0, w / 10, hh / 2), (0.06, w / 10 + 0.1, hh / 2 * (1 - 0.12 * i)), 0.04, colour,
               axes=(X, (0, 1, 0)), k=0.06)
    sc.box(pts[0] + (0, 0.05, -hh / 2), (0.08, 0.15, hh / 2), 0.03, colour, k=0.06)
    skull_decal(sc, pts[2] + (0.1, 0, -hh * 0.45), (1, 0, 0), 0.38)


# ---------------------------------------------------------------- tank
def rd_tank(sc, f="rd"):
    """A dozer-hulled war rig on tracks: patchwork primer and rust plate, a spiked dozer ram with a trophy skull,
    an oil-drum turret with a pipe cannon and hubcap muzzle brake, sandbags, barbed wire, tyre skirts, stacks, a
    gang flag and bullet scars everywhere."""
    mats(sc)
    r, w = 3.4, 3.2
    for x in (-8.6, 8.6):
        track(sc, x, -15.0, 15.5, r, w, S, n=6)
    top = 11.0
    sc.box((0, 0.6, 8.6), (7.4, 15.6, 2.4), 0.4, P["PRIMER"], k=0.15, noise=(0.04, 4, 0))  # hull
    slab(sc, (0, -18.6, 7.4), (0, -14.9, 11.0), 7.2, 0.35, P["PRIMER"], inset=1.6, k=0.12)   # glacis
    slab(sc, (0, -18.6, 7.4), (0, -16.2, 4.6), 7.0, 0.35, P["DK"], k=0.12)
    for s in (-1, 1):  # side sponsons that overhang the tracks, cut on a slant
        slab(sc, (s * 11.0, 0.6, 8.0), (s * 7.2, 0.6, 11.0), 15.4, 0.3, P["PRIMER"], lat=(0, 1, 0), k=0.1)
        for i, y in enumerate(np.linspace(-12.5, 12.5, 7)):  # tyre-chunk skirts hanging over the tracks
            c = np.array([s * 10.9, y, 6.6])
            sc.box(c, (0.35, 1.8, 1.5), 0.35, P["TYRE"], k=0.08)
            sc.sphere(c + (s * 0.35, 0, 1.0), 0.16, P["STEEL"], k=0.02)
        sn = unit((s * 3.0, 0, 3.8))  # sponson face: mismatched riveted panels, a skull, a kill tally
        for j, (y, hw, col, t) in enumerate(((-11.0, 2.2, P["RUST_BR"], 0.06), (-4.6, 1.8, P["OX"], -0.1),
                                             (5.4, 2.6, P["PRIMER_LT"], 0.08), (11.6, 1.7, P["OLIVE"], -0.05))):
            patch(sc, np.array([s * 9.1, y, 9.5]) + sn * 0.3, sn, (1.4, hw), col, tilt=t, th=0.18)
        skull_decal(sc, np.array([s * 9.1, 0.6, 9.5]) + sn * 0.36, sn, 1.3)
        for j in range(5):
            sc.box(np.array([s * 9.1, 2.6 + j * 0.42, 9.5]) + sn * 0.34, (0.6, 0.07, 0.05), 0.02, P["BONE"],
                   axes=(np.cross((0, 1, 0), sn) * s, (0, 1, 0)), k=0.01)
    # patchwork panels on deck and glacis, each a different scrap
    cols = (P["RUST"], P["OLIVE"], P["OX"], P["RUST_LT"], P["PRIMER_LT"], P["SCRAP"])
    for i, (c, n, h, t) in enumerate((((3.4, -16.97, 9.62), (0, -0.7, 0.72), (2.4, 1.6), 0.08),
                                      ((-3.6, -16.66, 9.92), (0, -0.7, 0.72), (2.6, 1.4), -0.12),
                                      ((-4.0, 9.0, 11.0), Z, (2.4, 3.0), 0.1), ((4.6, 12.5, 11.0), Z, (2.0, 2.2), -0.2),
                                      ((7.3, -6.0, 8.6), (1, 0, 0), (3.0, 1.4), 0.05),
                                      ((-7.3, 4.0, 8.7), (-1, 0, 0), (3.6, 1.5), -0.06))):
        patch(sc, c, n, h, cols[i % len(cols)], tilt=t)
    hazard(sc, (0, -17.99, 8.42), (1, 0, 0), unit((0, 0.72, 0.7)), unit((0, -0.7, 0.72)), 5.5, 0.55, k=9)
    # dozer ram
    sc.box((0, -21.0, 3.4), (8.4, 0.5, 2.8), 0.25, P["RUST_BR"], axes=(X, unit((0, 1, -0.35))), k=0.1,
           noise=(0.05, 4, 1))
    for x in np.linspace(-7, 7, 6):
        sc.box((x, -21.5, 3.6), (0.18, 0.12, 2.4), 0.04, P["RUST_DK"], axes=(X, unit((0, 1, -0.35))), k=0.02)
    for x in (-6, 6):
        sc.capsule((x, -20.8, 3.2), (x * 0.9, -14.6, 7.0), 0.55, 0.55, P["DK"], k=0.1)
    spikes(sc, (-7.6, -20.9, 5.6), (7.6, -20.9, 5.6), 8, (0, -1, 0.15), 2.0, 0.36)
    spikes(sc, (-7.0, -22.0, 1.8), (7.0, -22.0, 1.8), 6, (0, -1, -0.1), 1.4, 0.3)
    skull3d(sc, (0, -21.3, 5.5), (0, -1, 0.1), 1.25)
    # turret: an oil drum banded with hoops, a welded plate mantlet, pipe cannon with a hubcap brake
    tc = np.array([0, 2.5, top + 2.6])
    sc.cylinder(tc, Z, 4.6, 2.4, 0.6, P["OLIVE"], k=0.2, noise=(0.05, 4, 0))
    for z in (-1.2, 0.0, 1.3):
        sc.torus(tc + Z * z, Z, 4.65, 0.22, colour=P["BLACK"], k=0.04)
    sc.cylinder(tc + Z * 2.5, Z, 4.2, 0.35, 0.3, P["PRIMER"], k=0.2)
    sc.cylinder(tc + (1.6, 1.4, 3.1), Z, 1.3, 0.35, 0.15, P["DK"], k=0.08)  # hatch
    d = aim()
    v = np.cross(d, Z)
    m = tc + d * 4.4 + Z * 0.2
    sc.box(m, (2.2, 0.6, 1.6), 0.2, P["SCRAP"], axes=(v, d), k=0.1, noise=(0.04, 4, 1))
    for su in (-1, 1):
        for sv in (-1, 1):
            sc.sphere(m - d * 0.6 + v * su * 1.8 + Z * sv * 1.2, 0.16, P["STEEL"], k=0.02)
    sc.capsule(m, m + d * 10.0, 0.8, 0.72, P["DK"], k=0.04)
    for t in (3.0, 6.5):
        sc.torus(m + d * t, d, 0.85, 0.2, colour=P["RUST_BR"], k=0.03)
    sc.cylinder(m + d * 10.2, d, 1.5, 0.35, 0.15, P["STEEL"], k=0.04)  # hubcap muzzle brake
    sc.cylinder(m + d * 10.6, d, 0.55, 0.6, 0.02, None, op="s", k=0.02)
    for a in np.linspace(0, 2 * np.pi, 6, endpoint=False):
        sc.sphere(m + d * 10.45 + (v * np.cos(a) + Z * np.sin(a)) * 1.05, 0.22, None, op="s", k=0.02)
    skull_decal(sc, tc + (-0.2, -4.68, 0.3), (0, -1, 0), 1.1)
    spikes(sc, tc + (-3.8, -2.4, 2.6), tc + (3.8, -2.4, 2.6), 5, (0, -0.4, 1), 1.6)
    sc.box(tc + (-2.4, -3.8, -1.1), (1.2, 0.4, 0.3), 0.1, P["DK"], k=0.03)  # vision slit with a glow
    sc.box(tc + (-2.4, -4.2, -1.1), (0.9, 0.1, 0.12), 0.03, P["FIRE"], k=0.02, mat="glow")
    lamp(sc, tc + (3.6, -2.6, 2.9), unit((0.2, -1, 0.1)), 0.6, S)  # caged spotlight
    for a in np.linspace(-0.6, 0.6, 3):
        sc.capsule(tc + (3.6, -2.6, 2.9) + (np.sin(a) * 0.9, -0.6, 0.9), tc + (3.6, -3.3, 2.9) + (np.sin(a), -0.4, -0.7),
                   0.07, None, P["DK"], k=0.02)
    # deck clutter: sandbag wall, barbed wire, jerrycans, spare track, stacks, flag
    for i, x in enumerate(np.linspace(-5.4, 5.4, 4)):
        sandbag(sc, (x, -12.4, top + 0.55), 0.1 * (i - 1.5))
    for i, x in enumerate(np.linspace(-4.4, 4.4, 3)):
        sandbag(sc, (x, -12.2, top + 1.35), -0.1 * (i - 1))
    barbed(sc, (-6.8, -14.0, top + 0.35), (6.8, -14.0, top + 0.35))
    jerrycan(sc, (5.8, 10.2, top + 1.5), P["OLIVE"])
    jerrycan(sc, (4.4, 10.4, top + 1.5), P["OX"])
    for y in np.linspace(9.0, 14.0, 5):  # spare track links
        sc.box((-4.6, y, top + 0.15), (1.6, 0.42, 0.25), 0.08, P["TYRE"], k=0.04)
    for x in (-1, 1):
        stack(sc, (x * 6.2, 14.6, top), (x * 6.6, 15.4, top + 6.5))
    flag(sc, (-6.6, 12.5, top), 10.0, P["OX"], seed=3)
    patch(sc, (-3.4, 16.3, 8.8), (0, 1, 0), (2.6, 1.6), P["RUST_BR"], tilt=0.1, th=0.18)  # rear: scrap and a skull
    patch(sc, (3.8, 16.3, 8.2), (0, 1, 0), (2.0, 1.4), P["OX"], tilt=-0.15, th=0.18)
    skull_decal(sc, (3.8, 16.52, 8.3), (0, 1, 0), 1.0)
    hazard(sc, (0, 16.18, 6.9), (1, 0, 0), Z, (0, 1, 0), 6.8, 0.4, k=12)
    chain(sc, (-7.4, -15.6, 10.6), (-7.4, -6.0, 10.8), sag=1.0)
    chain(sc, (7.4, -15.6, 10.6), (7.4, -6.0, 10.8), sag=1.0)
    vh.rust_patches(sc, (0, 0, 9), 14, 12, 3, size=1.6, colours=(P["RUST_DK"], P["RUST_BR"]))
    rn = unit((0, -0.944, 0.33))
    hazard(sc, (0, -21.0, 3.4) + rn * 0.5 + unit((0, 0.33, 0.944)) * 1.9, (1, 0, 0), unit((0, 0.33, 0.944)), rn, 8.0,
           0.45, k=12)
    bullet_holes(sc, (0, 0, 9), 16, 34, 5, zmin=5.0, cluster=0.5)
    dents(sc, [(7.5, -10.0, 9.6), (-7.5, 7.0, 9.2), (3.0, -15.6, 10.4)], 0.7)
    ground_cut(sc)
    return _beast_fig({"head": tc + (-2.4, -4.2, -1.1)})


# ---------------------------------------------------------------- APC
def rd_apc(sc, f="rd"):
    """Six-wheeled battle bus: a wedge-nosed cab and a troop box with raked, mismatched armour slabs leaning in to
    a narrow roof, slatted window grilles, a sandbagged gun nest, side-hung tyres, a spiked plough, chains."""
    mats(sc)
    r, w = 3.1, 2.4
    WY = (-11.5, 4.5, 11.0)
    for x in (-7.2, 7.2):
        for y in WY:
            spiked_tyre(sc, (x, y, wheel_z(r)), r, w)
    wheel_hang(sc, 6.6, WY, wheel_z(r), 5.0)
    sc.box((0, 0, 5.2), (5.6, 15.8, 1.0), 0.3, P["DK"], k=0.1)  # chassis tub
    # cab: a wedge hood and a short cab with a slot screen
    sc.box((0, -10.2, 7.4), (5.2, 4.6, 1.6), 0.5, P["RUST"], k=0.15, noise=(0.05, 4, 0))
    hn = slab(sc, (0, -15.0, 7.2), (0, -8.6, 9.6), 5.1, 0.3, P["OX"], inset=1.0, k=0.1)
    sc.box((0, -15.2, 6.4), (4.6, 0.4, 1.3), 0.2, P["DK"], k=0.05)  # grille of rebar
    for x in np.linspace(-4.0, 4.0, 9):
        sc.capsule((x, -15.7, 5.3), (x, -15.7, 7.6), 0.14, None, P["STEEL"], k=0.02)
    for x in (-1, 1):
        lamp(sc, (x * 4.2, -15.4, 8.3), (0, -1, 0), 0.55, S)
        for a in (-0.4, 0.4):
            sc.capsule((x * 4.2 + a, -15.9, 7.6), (x * 4.2 + a, -15.9, 9.0), 0.06, None, P["DK"], k=0.01)
    skull_decal(sc, (0, -12.0, 8.85) + hn * 0.35, hn, 1.0)
    # troop box: lower straight walls, upper slabs raked inward, narrow roof
    sc.box((0, 2.4, 9.0), (5.4, 9.6, 2.8), 0.3, P["PRIMER"], k=0.12, noise=(0.04, 4, 0))
    cols = (P["RUST"], P["PRIMER_LT"], P["OLIVE"], P["RUST_LT"])
    for s in (-1, 1):
        for i, (y0, y1) in enumerate(((-7.0, -2.3), (-2.0, 2.6), (2.9, 7.4), (7.7, 11.8))):
            yc, hy = (y0 + y1) / 2, (y1 - y0) / 2
            slab(sc, (s * 5.5, yc, 11.6), (s * 3.9, yc, 15.6), hy, 0.28, cols[(i + (s > 0)) % 4], lat=(0, s, 0),
                 inset=0.8, k=0.06, noise=(0.03, 5, 1))
            sc.box((s * 5.7, yc, 9.6), (0.12, hy - 0.2, 1.8), 0.05, cols[(i + 1 + (s > 0)) % 4], k=0.03,
                   noise=(0.03, 5, 1))
            for z in (8.2, 11.0):
                sc.sphere((s * 5.85, y0 + 0.4, z), 0.15, P["STEEL"], k=0.02)
                sc.sphere((s * 5.85, y1 - 0.4, z), 0.15, P["STEEL"], k=0.02)
        for y in (-4.6, 0.3, 5.2):  # window slots with welded grilles
            c = np.array([s * 4.75, y, 13.4])
            n = unit((s * 0.93, 0, 0.37))
            sc.box(c + n * 0.1, (1.2, 0.3, 0.6), 0.1, P["BLACK"], axes=((0, 1, 0), np.cross(n, (0, 1, 0))), k=0.02)
            for t in (-0.7, 0.0, 0.7):
                sc.capsule(c + n * 0.45 + (0, t, -0.7), c + n * 0.45 + (0, t, 0.7), 0.08, None, P["STEEL"], k=0.02)
        spare(sc, (s * 6.4, 9.3, 9.6), 2.2, 1.4, S, n=(s, 0, 0))  # side-hung tyre
        flame_decal(sc, (s * 5.84, -6.8, 7.0), (s * 5.84, 3.8, 7.0), Z, (s, 0, 0), 2.4, seed=2 + s)
    sc.box((0, 2.4, 16.0), (3.9, 9.4, 0.4), 0.3, P["DK"], k=0.1)  # roof
    slab(sc, (0, -7.0, 15.8), (0, -8.8, 12.0), 3.9, 0.3, P["RUST"], inset=0.8, k=0.08)  # raked front of the box
    slab(sc, (0, -8.8, 12.0), (0, -9.0, 9.6), 4.6, 0.3, P["RUST"], inset=0.6, k=0.08)
    for x in (-1, 1):  # roof rails
        sc.capsule((x * 3.6, -5.0, 17.0), (x * 3.6, 10.8, 17.0), 0.14, None, P["STEEL"], k=0.02)
        for y in (-5.0, 3.0, 10.8):
            sc.capsule((x * 3.6, y, 16.3), (x * 3.6, y, 17.0), 0.12, None, P["STEEL"], k=0.02)
    # gun nest: a ring of sandbags round a pintle gun
    g = np.array([0, -1.6, 16.4])
    for a in np.linspace(-2.4, 2.4, 6):
        sandbag(sc, g + (np.sin(a) * 2.6, -np.cos(a) * 2.6, 0.55), a + np.pi / 2)
    sc.capsule(g, g + Z * 2.4, 0.3, None, P["DK"], k=0.03)
    d = aim(0.55, 0.06)
    v = np.cross(d, Z)
    gp = g + Z * 2.6
    sc.box(gp + d * 0.6, (0.55, 1.9, 0.6), 0.15, P["DK"], axes=(v, d), k=0.05)
    sc.capsule(gp + d * 2.4, gp + d * 6.0, 0.24, None, P["STEEL"], k=0.03)
    sc.box(gp + d * 1.2 + Z * 1.2, (1.4, 0.1, 0.9), 0.08, P["SCRAP"], axes=(v, d), k=0.03)  # gun shield
    sc.box(gp + d * 1.0 - v * 0.9 - Z * 0.4, (0.4, 0.7, 0.5), 0.1, P["OLIVE"], axes=(v, d), k=0.03)  # ammo box
    # rear: ladder, jerrycans, stacks
    for z in np.linspace(7.0, 15.0, 6):
        sc.capsule((-1.2, 12.1, z), (1.2, 12.1, z), 0.1, None, P["STEEL"], k=0.02)
    for x in (-1.2, 1.2):
        sc.capsule((x, 12.05, 6.0), (x, 12.05, 15.6), 0.13, None, P["STEEL"], k=0.02)
    jerrycan(sc, (-3.6, 12.5, 8.6), P["OLIVE"], axes=((1, 0, 0), (0, 0, 1)))
    jerrycan(sc, (3.6, 12.5, 8.6), P["OX"], axes=((1, 0, 0), (0, 0, 1)))
    for x in (-1, 1):
        stack(sc, (x * 5.2, -7.8, 9.0), (x * 5.5, -7.2, 18.2))
    cowcatcher(sc, -15.8, 3.0, 7.6, 5.6)
    chain(sc, (-5.6, -7.6, 15.6), (-5.6, 6.0, 15.8), sag=1.6)
    flag(sc, (3.0, 10.4, 16.2), 7.5, P["OX"], seed=5)
    vh.rust_patches(sc, (0, 0, 10), 14, 20, 6, size=1.0, colours=RUSTC)
    bullet_holes(sc, (0, 0, 10), 16, 30, 7, zmin=5.5, cluster=0.45)
    dents(sc, [(5.8, -2.0, 8.4), (-5.8, 6.0, 9.2), (3.0, -12.0, 9.0)], 0.6)
    ground_cut(sc)
    return _beast_fig({"head": gp})


# ---------------------------------------------------------------- car
def rd_car(sc, f="rd"):
    """A chopped muscle car run through hell: faded oxblood with a primer bonnet, dented and holed, one wing torn
    off, flames and a skull down the flanks, a blower through the bonnet, side pipes, a spiked ram."""
    PAINT = "#5a2e26"
    mats(sc, PAINT)
    r, w = 2.8, 2.2
    WY = (-11.0, 10.5)
    sc.box((0, -0.4, 5.6), (5.2, 14.8, 1.7), 0.9, PAINT, k=0.2, noise=(0.04, 4, 0))  # body
    sc.box((0, -10.0, 7.0), (4.4, 4.8, 0.8), 0.6, P["PRIMER"], k=0.2)  # mismatched primer bonnet
    sc.box((0, 3.4, 8.6), (4.2, 5.0, 1.6), 0.7, PAINT, k=0.25)  # chopped cabin
    slab(sc, (0, -1.6, 7.2), (0, 0.2, 10.0), 4.0, 0.25, P["GLASS"], k=0.06)  # raked windscreen
    sc.box((0, -1.25, 8.2), (3.6, 0.35, 0.5), 0.1, P["SCRAP"], axes=(X, unit((0, 0.85, 0.53))), k=0.03)  # plate over screen
    for i in range(3):
        sc.sphere((-2.6 + 2.6 * i, -1.45, 8.3), 0.12, P["STEEL"], k=0.02)
    for x in (-1, 1):
        sc.box((x * 4.25, 3.4, 9.0), (0.1, 3.6, 0.8), 0.2, P["GLASS"], k=0.03)
        for y in (2.0, 3.4, 4.8):
            sc.capsule((x * 4.45, y, 8.2), (x * 4.45, y, 9.8), 0.08, None, P["STEEL"], k=0.02)  # window bars
        sc.box((x * 5.2, -0.4, 6.8), (0.08, 13.4, 0.1), 0.03, P["BLACK"], k=0.02)  # scuffed stripe
        skull_decal(sc, (x * 5.22, 2.4, 5.6), (x, 0, 0), 0.9)
        hole_row(sc, (x * 5.2, -5.0, 5.0), (x * 5.2, 9.0, 6.4), 9, (x, 0, 0))
        flame_decal(sc, (x * 5.22, -13.0, 4.8), (x * 5.22, -2.0, 4.8), Z, (x, 0, 0), 2.4, seed=7 + x)
        for i in range(4):  # kill tally
            sc.box((x * 5.22, 6.0 + i * 0.5, 6.0), (0.06, 0.08, 0.55), 0.02, P["BONE"], k=0.01)
        sc.box((x * 5.22, 7.0, 6.0), (0.06, 1.1, 0.08), 0.02, P["BONE"], axes=(X, unit((0, 1, 0.6))), k=0.01)
        stack(sc, (x * 5.6, -6.0, 3.0), (x * 5.6, 9.0, 3.0), r=0.45, smoke=False)  # side pipes
        for y in (-3.0, 2.0, 7.0):
            sc.torus((x * 5.6, y, 3.0), (0, 1, 0), 0.52, 0.1, colour=P["SOOT"], k=0.02)
    # one front wing torn away: a bite out of the body over the left front wheel, a scrap patch half riveted on
    sc.cylinder((6.0, -11.0, wheel_z(r)), X, r + 1.0, 1.6, 0.2, None, op="s", k=0.3)
    patch(sc, (5.25, -7.0, 6.4), (1, 0, 0), (1.4, 1.0), P["SCRAP"], tilt=0.25)
    for x in (-1, 1):
        vh.fender(sc, (x * 6.5, 10.5, wheel_z(r)), r, w, PAINT)
    vh.fender(sc, (-6.5, -11.0, wheel_z(r)), r, w, P["PRIMER"])
    for x in (-6.5, 6.5):
        for y in WY:
            spiked_tyre(sc, (x, y, wheel_z(r)), r, w)
    wheel_hang(sc, 5.6, WY, wheel_z(r), 4.4)
    # blower and intake through the bonnet, skull on the bonnet
    bl = np.array([0, -9.0, 8.6])
    sc.box(bl, (1.6, 1.8, 1.0), 0.25, P["STEEL"], k=0.05)
    for y in np.linspace(-1.4, 1.4, 6):
        sc.box(bl + (0, y, 0.2), (1.75, 0.08, 0.7), 0.02, P["DK"], k=0.01)
    sc.box(bl + (0, -0.2, 1.6), (1.4, 1.0, 0.6), 0.2, P["DK"], k=0.05)
    for x in (-0.7, 0.7):
        sc.cylinder(bl + (x, -0.2, 2.4), Z, 0.4, 0.3, 0.05, P["STEEL"], k=0.03)
        sc.cylinder(bl + (x, -0.2, 2.7), Z, 0.28, 0.3, 0.02, None, op="s", k=0.02)
    skull_decal(sc, (0, -13.2, 7.85), unit((0, -0.2, 1)), 1.0)
    hazard(sc, (0, -15.5, 4.6), (1, 0, 0), Z, (0, -1, 0), 4.6, 0.45, k=8)
    # spiked ram and lamps, one smashed
    sc.box((0, -15.6, 4.2), (5.4, 0.5, 0.9), 0.25, P["DK"], k=0.05)
    spikes(sc, (-4.8, -16.1, 4.4), (4.8, -16.1, 4.4), 5, (0, -1, 0.05), 1.8)
    skull3d(sc, (0, -16.3, 5.2), (0, -1, 0.1), 0.7)
    lamp(sc, (-3.6, -15.0, 6.6), (0, -1, 0), 0.6, S)
    sc.sphere((3.6, -15.3, 6.6), 0.75, None, op="s", k=0.05)  # smashed lamp socket
    sc.sphere((3.6, -14.45, 6.6), 0.4, P["BLACK"], k=0.02)
    # boot: spare and a jerrycan strapped on, aerial with a skull and rag
    spare(sc, (0, 14.4, 7.0), 2.3, 1.4, S)
    jerrycan(sc, (3.0, 13.0, 8.5), P["OLIVE"])
    sc.capsule((-3.8, 11.0, 7.2), (-4.2, 12.0, 17.0), 0.09, 0.05, P["DK"], k=0.02)
    sc.box((-4.1, 12.5, 16.0), (0.05, 0.6, 0.9), 0.03, P["OX"], k=0.03)
    chain(sc, (-5.2, 12.0, 5.2), (5.2, 12.0, 5.2), sag=1.0)
    # the roof: a welded rebar rack loaded with a crate, a bald tyre, a sandbag and a jerrycan, a pair of spotlights
    # and a horned skull on its front bar, a riveted scrap patch and a scoop on the roof skin
    patch(sc, (0.4, 1.4, 10.25), Z, (1.0, 0.8), P["PRIMER"], tilt=0.2)
    rk = [(-3.5, 0.2), (3.5, 0.2), (3.5, 7.6), (-3.5, 7.6)]
    for x, y in rk:
        sc.capsule((x, y, 9.6), (x * 0.97, y, 11.0), 0.22, None, P["DK"], k=0.04)
    top = [np.array([x * 0.97, y, 11.0]) for x, y in rk]
    for a_, b_ in zip(top, top[1:] + top[:1]):
        sc.capsule(a_, b_, 0.2, None, P["DK"], k=0.04)
    for y in (2.7, 5.1):
        sc.capsule((-3.4, y, 11.0), (3.4, y, 11.0), 0.16, None, P["SCRAP"], k=0.03)
    sc.box((-1.7, 5.4, 11.8), (1.3, 1.6, 0.85), 0.12, P["WOOD"], k=0.04, noise=(0.03, 6, 0))      # crate
    for e in (-1, 1):
        sc.box((-1.7 + e * 1.32, 5.4, 11.8), (0.05, 1.5, 0.12), 0.02, P["DK"], k=0.01)
    sc.box((-1.7, 5.4 - 1.62, 12.1), (0.9, 0.05, 0.3), 0.02, P["BONE"], k=0.01)                   # stencilled
    sc.torus((1.9, 5.6, 11.5), Z, 1.5, 0.55, colour=P["TYRE"], k=0.06)                              # bald tyre
    sandbag(sc, (1.9, 5.6, 12.15), 0.4)
    jerrycan(sc, (-2.4, 2.0, 11.7), P["OLIVE"], axes=((0, 1, 0), (1, 0, 0)))
    sc.torus((-0.2, 4.0, 11.6), (0, 1, 0), 2.7, 0.08, Rv=0.9, colour=P["LEATHER"], k=0.02)          # strap
    for x in (-1.6, 1.6):  # spotlights on the front bar
        sc.capsule((x, 0.25, 11.0), (x, 0.0, 11.7), 0.12, None, P["DK"], k=0.02)
        lamp(sc, (x, -0.1, 12.0), (0, -1, 0.15), 0.5, S)
    skull3d(sc, (0, 0.1, 11.35), (0, -1, 0.1), 0.6)  # wired onto the front bar
    for e in (-1, 1):
        sc.capsule((e * 0.35, 0.15, 11.75), (e * 1.0, -0.05, 12.75), 0.14, 0.04, P["BONE"], k=0.03)  # its horns
    sc.box((2.6, 1.0, 10.35), (0.7, 0.9, 0.35), 0.15, P["DK"], k=0.05)                              # roof scoop
    sc.box((2.6, 0.2, 10.4), (0.55, 0.06, 0.22), 0.03, None, op="s", k=0.02)
    vh.rust_patches(sc, (0, 0, 6), 12, 26, 9, size=0.9, colours=RUSTC)
    bullet_holes(sc, (0, 0, 6.5), 14, 34, 11, zmin=3.8, cluster=0.4)
    dents(sc, [(5.3, 3.0, 6.4), (-5.3, -6.0, 5.8), (2.5, 7.8, 9.8), (-4.8, 12.0, 6.6), (4.0, -14.4, 6.0), (-5.2, 6.0, 4.6),
               (5.0, 12.4, 5.2), (-2.0, -11.0, 7.9), (3.6, 1.0, 10.2)], 0.95)
    ground_cut(sc)
    return _beast_fig({"head": np.array([0, -13.2, 7.9])})


# ---------------------------------------------------------------- jeep
def rd_jeep(sc, f="rd"):
    """A battered scout truck: a dented tub on fat spiked tyres, a bull bar of rebar with a trophy skull, a roll
    cage hung with spotlights and a harpoon gun, a mesh-guarded windscreen, a snorkel, sandbags, jerrycans, a
    spare, chains and bullet holes."""
    mats(sc)
    r, w = 3.1, 2.4
    WY = (-10.0, 9.0)
    for x in (-6.9, 6.9):
        for y in WY:
            spiked_tyre(sc, (x, y, wheel_z(r)), r, w)
    wheel_hang(sc, 6.1, WY, wheel_z(r), 4.8)
    bc = np.array([0, 0, 5.8])
    sc.box(bc, (5.0, 12.6, 1.6), 0.5, P["RUST"], k=0.15, noise=(0.05, 4, 0))  # tub
    sc.box(bc + (0, -8.8, 1.4), (4.6, 4.0, 0.9), 0.5, P["OLIVE"], k=0.2, noise=(0.04, 4, 0))  # bonnet, another truck's
    for x in (-1, 1):
        sc.box((x * 5.0, -1.4, 7.4), (0.8, 2.0, 0.9), 0.4, None, op="s", k=0.2)  # door cut-outs
        for y in WY:  # flared arches
            vh.fender(sc, (x * 6.9, y, wheel_z(r)), r, w, (P["DK"], P["PRIMER"])[(y > 0) ^ (x > 0)])
        patch(sc, (x * 5.05, 2.0, 6.0), (x, 0, 0), (2.4, 1.1), (P["PRIMER"], P["OX"])[(x + 1) // 2], tilt=0.08 * x)
        flame_decal(sc, (x * 5.08, -11.4, 5.0), (x * 5.08, -3.6, 5.0), Z, (x, 0, 0), 2.0, seed=4 + x)
        hole_row(sc, (x * 5.0, 1.0, 5.2), (x * 5.0, 8.0, 6.6), 7, (x, 0, 0))
    skull_decal(sc, (0, -9.6, 8.12), Z, 0.95)
    for x in np.linspace(-2.8, 2.8, 5):  # bonnet louvres
        sc.box((x, -7.2, 8.15), (0.35, 1.0, 0.08), 0.03, P["DK"], k=0.01)
    # mesh-guarded windscreen frame
    wf = np.array([0, -4.8, 7.4])
    sc.box(wf + (0, 0, 2.0), (4.4, 0.12, 1.8), 0.1, P["GLASS"], k=0.02)
    for x in (-4.5, 4.5):
        sc.capsule(wf + (x, 0, 0), wf + (x, 0, 4.0), 0.22, None, P["DK"], k=0.03)
    sc.capsule(wf + (-4.5, 0, 4.0), wf + (4.5, 0, 4.0), 0.22, None, P["DK"], k=0.03)
    for x in np.linspace(-3.8, 3.8, 9):
        sc.capsule(wf + (x, -0.35, 0.3), wf + (x, -0.35, 3.8), 0.06, None, P["STEEL"], k=0.01)
    for z in np.linspace(0.6, 3.5, 5):
        sc.capsule(wf + (-4.3, -0.4, z), wf + (4.3, -0.4, z), 0.06, None, P["STEEL"], k=0.01)
    # roll cage
    cage = [(-4.3, -3.6), (4.3, -3.6), (4.3, 7.4), (-4.3, 7.4)]
    for x, y in cage:
        sc.capsule(bc + (x, y, 1.2), bc + (x * 0.86, y + (0.8 if y < 0 else -0.4), 8.0), 0.3, 0.3, P["DK"], k=0.05)
    pts = [bc + (x * 0.86, y + (0.8 if y < 0 else -0.4), 8.0) for x, y in cage]
    for a, b in zip(pts, pts[1:] + pts[:1]):
        sc.capsule(a, b, 0.3, 0.3, P["DK"], k=0.05)
    sc.capsule(pts[0], pts[2], 0.25, None, P["DK"], k=0.05)  # diagonal brace
    for x in (-2.6, -0.9, 0.9, 2.6):  # light bar
        lamp(sc, bc + (x, -3.3, 8.5), (0, -1, 0.05), 0.45, S)
    # harpoon gun on the cage, barbed head, cable
    g = bc + (0, 5.4, 8.6)
    sc.cylinder(g, Z, 0.6, 0.35, 0.1, P["DK"], k=0.05)
    d = aim(0.5, 0.12)
    v = np.cross(d, Z)
    sc.box(g + Z * 0.8, (0.7, 1.8, 0.55), 0.2, P["SCRAP"], axes=(v, d), k=0.05)
    sc.capsule(g + Z * 0.8 + d * 1.0, g + Z * 0.8 + d * 5.6, 0.15, None, P["STEEL"], k=0.02)
    sc.octa(g + Z * 0.8 + d * 6.0, 0.5, 2.0, P["STEEL"], k=0.03)
    for s_ in (-1, 1):
        sc.capsule(g + Z * 0.8 + d * 5.6, g + Z * 0.8 + d * 5.0 + v * s_ * 0.8, 0.1, 0.03, P["STEEL"], k=0.02)
        sc.chain([g + Z * 0.8 + d * 1.4, g + Z * 0.8 + d * 0.6 + v * s_ * 2.0, g + Z * 0.8 - d * 0.6 + v * s_ * 2.6],
                 [0.15, 0.12, 0.08], P["LEATHER"], k=0.04)
    sc.cylinder(g + Z * 0.3 - d * 1.2, v, 0.6, 0.4, 0.1, P["DK"], k=0.04)  # cable drum
    # seats, bed clutter
    for x in (-2.2, 2.2):
        sc.box(bc + (x, -1.0, 2.0), (1.5, 1.4, 0.45), 0.35, P["LEATHER"], k=0.1)
        sc.box(bc + (x, 0.5, 3.4), (1.5, 0.35, 1.4), 0.3, P["LEATHER"], k=0.1)
    for i, x in enumerate((-3.0, -1.0)):
        sandbag(sc, bc + (x, 9.6, 2.2), 0.2 * i)
    jerrycan(sc, bc + (2.6, 9.6, 2.9), P["OX"])
    jerrycan(sc, bc + (3.6, 7.6, 2.9), P["OLIVE"], axes=((0, 1, 0), (-1, 0, 0)))
    spare(sc, bc + (0, 13.2, 2.0), 2.4, 1.4, S)
    # bull bar with skull, snorkel, stack, chains
    cowcatcher(sc, -12.6, 3.2, 7.2, 5.2, depth=2.2, n_bars=6)
    sc.capsule((-5.3, -6.0, 6.4), (-5.4, -5.6, 12.6), 0.4, 0.4, P["DK"], k=0.05)  # snorkel
    sc.capsule((-5.4, -5.6, 12.6), (-5.4, -6.6, 13.0), 0.45, 0.45, P["DK"], k=0.05)
    stack(sc, (5.4, 6.0, 6.6), (5.6, 6.6, 13.0), r=0.45)
    chain(sc, (-5.0, 12.4, 7.3), (5.0, 12.4, 7.3), sag=1.2)
    vh.rust_patches(sc, bc, 12, 22, 12, size=0.9, colours=RUSTC)
    bullet_holes(sc, bc, 14, 30, 13, zmin=3.5, cluster=0.4)
    dents(sc, [(5.0, 4.0, 6.6), (-5.0, -1.0, 5.8), (3.0, -12.6, 6.6), (-2.0, 12.6, 6.0)], 0.7)
    ground_cut(sc)
    return _beast_fig({"head": bc + (0, -9.6, 2.3)})


# ---------------------------------------------------------------- tanker
def rd_tanker(sc, f="rd"):
    """A war-rig fuel hauler: a snub armoured cab behind a huge spiked plough, a rebar grille with a trophy skull,
    a slatted screen guard, caged lamps, twin smokestacks; a banded, patched tank with hazard placards, valves,
    a catwalk, a ladder and a hose reel."""
    mats(sc)
    r, w = 3.2, 2.4
    WY = (-15.5, 8.5, 14.0)
    for x in (-7.2, 7.2):
        for y in WY:
            spiked_tyre(sc, (x, y, wheel_z(r)), r, w)
    wheel_hang(sc, 6.2, WY, wheel_z(r), 4.6)
    sc.box((0, -1.0, 4.6), (4.6, 19.5, 0.6), 0.2, P["DK"], k=0.1)  # chassis
    # tank
    tank_c, tank_r = np.array([0, 6.0, 10.4]), 5.0
    sc.capsule(tank_c + (0, -9.0, 0), tank_c + (0, 9.0, 0), tank_r, tank_r, P["RUST"], k=0.2, noise=(0.05, 3, 0))
    for y in (-6.0, 0.0, 6.0):
        sc.torus(tank_c + (0, y, 0), (0, 1, 0), tank_r + 0.05, 0.24, colour=P["DK"], k=0.04)
    for y in (-8.0, 2.0, 10.0):  # cradles
        for x in (-1, 1):
            sc.box(tank_c + (x * 3.4, y, -4.2), (0.4, 0.5, 1.4), 0.1, P["DK"], k=0.05)
    for i, (y, a, z) in enumerate(((-4.0, 0.9, 0.8), (3.0, 1.5, -1.0), (8.5, 0.6, 1.6))):  # patches
        for x in (-1, 1):
            n = unit((x * np.sin(a), 0, np.cos(a)))
            q = tank_c + (0, y, 0) + n * (tank_r + 0.02)
            patch(sc, q, n, (1.3, 1.0), (P["PRIMER"], P["OLIVE"], P["SCRAP"])[i], tilt=0.2 * x)
    for y in (-4.0, 4.0):
        sc.cylinder(tank_c + (0, y, tank_r - 0.1), Z, 1.1, 0.35, 0.15, P["DK"], k=0.05)
        sc.cylinder(tank_c + (0, y, tank_r + 0.35), Z, 0.4, 0.3, 0.1, P["STEEL"], k=0.03)
    sc.box(tank_c + (0, 0, tank_r + 0.05), (0.9, 9.0, 0.15), 0.03, P["STEEL"], k=0.02)
    for x in (-0.9, 0.9):
        sc.capsule(tank_c + (x, -8.5, tank_r + 1.4), tank_c + (x, 8.5, tank_r + 1.4), 0.1, None, P["STEEL"], k=0.02)
        for y in (-8.5, 0, 8.5):
            sc.capsule(tank_c + (x, y, tank_r - 0.1), tank_c + (x, y, tank_r + 1.4), 0.09, None, P["STEEL"], k=0.02)
    for x in (-1, 1):  # placards, valves, hose reel
        p = tank_c + (x * (tank_r + 0.05), 2.0, 0.4)
        sc.box(p, (0.08, 1.1, 1.1), 0.04, P["HAZ"], axes=(X, unit((0, 1, 1))), k=0.02)
        sc.box(p + (x * 0.06, 0, 0), (0.05, 0.65, 0.65), 0.03, P["FLAME"], axes=(X, unit((0, 1, 1))), k=0.02)
        skull_decal(sc, tank_c + (x * (tank_r + 0.03), -5.6, 0.6), (x, 0, 0), 1.2)
        v0 = tank_c + (x * 2.0, 12.6, -2.2)
        sc.capsule(v0, v0 + (x * 0.6, 1.0, -0.4), 0.3, None, P["DK"], k=0.04)
        sc.torus(v0 + (x * 0.6, 1.2, -0.3), (0, 1, 0), 0.5, 0.1, colour=P["OX"], k=0.02)
    sc.cylinder((-4.9, 1.0, 6.4), X, 1.3, 0.6, 0.2, P["DK"], k=0.05)  # hose reel
    sc.torus((-5.3, 1.0, 6.4), X, 0.95, 0.3, colour=P["TYRE"], k=0.04)
    for z in np.linspace(5.5, 14.5, 7):  # ladder
        sc.capsule((-1.0, 16.6, z), (1.0, 16.6, z), 0.1, None, P["STEEL"], k=0.02)
    for x in (-1.0, 1.0):
        sc.capsule((x, 16.6, 5.0), (x, 16.2, 15.6), 0.12, None, P["STEEL"], k=0.02)
    # cab: armoured box with a sloped nose, slatted screen guard, twin stacks
    cab = np.array([0, -14.0, 9.0])
    sc.box(cab, (5.2, 3.6, 3.6), 0.4, P["OX"], k=0.15, noise=(0.04, 4, 0))
    sc.box(cab + (0, -5.0, -1.8), (4.4, 2.4, 1.8), 0.4, P["RUST"], k=0.15, noise=(0.05, 4, 0))  # snub bonnet
    slab(sc, cab + (0, -7.4, -0.2), cab + (0, -3.6, 0.6), 4.4, 0.25, P["PRIMER"], k=0.08)
    sc.box(cab + (0, -3.65, 1.6), (4.4, 0.1, 1.3), 0.15, P["GLASS"], k=0.02)  # screen
    for x in np.linspace(-4.0, 4.0, 10):  # slatted guard
        sc.capsule(cab + (x, -4.1, 0.2), cab + (x, -4.0, 3.2), 0.13, None, P["STEEL"], k=0.02)
    sc.capsule(cab + (-4.6, -4.1, 3.2), cab + (4.6, -4.1, 3.2), 0.2, None, P["DK"], k=0.03)
    sc.capsule(cab + (-4.6, -4.1, 0.2), cab + (4.6, -4.1, 0.2), 0.2, None, P["DK"], k=0.03)
    for x in (-1, 1):
        sc.box(cab + (x * 5.25, 0.4, 1.4), (0.1, 2.2, 1.1), 0.15, P["GLASS"], k=0.02)
        for y in (-0.6, 0.4, 1.4):
            sc.capsule(cab + (x * 5.4, y, 0.4), cab + (x * 5.4, y, 2.4), 0.08, None, P["STEEL"], k=0.02)
        stack(sc, cab + (x * 5.0, 3.0, -4.0), cab + (x * 5.4, 3.4, 7.6))
        flame_decal(sc, cab + (x * 5.22, -3.2, -2.6), cab + (x * 5.22, 3.0, -2.6), Z, (x, 0, 0), 2.2, seed=1 + x)
    patch(sc, cab + (0, 0, 3.62), Z, (3.0, 2.4), P["SCRAP"], tilt=0.1)  # roof plate
    for x in (-1.4, 1.4):  # roof lamps in cages
        lamp(sc, cab + (x, -2.6, 4.2), (0, -1, 0.1), 0.5, S)
        sc.capsule(cab + (x - 0.6, -3.2, 3.6), cab + (x - 0.6, -3.2, 4.8), 0.06, None, P["DK"], k=0.01)
        sc.capsule(cab + (x + 0.6, -3.2, 3.6), cab + (x + 0.6, -3.2, 4.8), 0.06, None, P["DK"], k=0.01)
    # front end: rebar grille, bumper of plate with skulls, lamps, huge plough
    gr = cab + (0, -7.45, -1.8)
    sc.box(gr, (3.6, 0.25, 1.4), 0.15, P["BLACK"], k=0.03)
    for x in np.linspace(-3.2, 3.2, 8):
        sc.capsule(gr + (x, -0.4, -1.3), gr + (x, -0.4, 1.3), 0.16, None, P["STEEL"], k=0.02)
    for z in (-0.6, 0.6):
        sc.capsule(gr + (-3.4, -0.5, z), gr + (3.4, -0.5, z), 0.12, None, P["DK"], k=0.02)
    for x in (-1, 1):
        lamp(sc, gr + (x * 4.3, 0.0, 0.6), (0, -1, 0), 0.6, S)
    hazard(sc, gr + (0, -0.2, -2.35), (1, 0, 0), Z, (0, -1, 0), 4.8, 0.5, k=8)
    sc.box(gr + (0, 0.2, -2.35), (5.2, 0.4, 0.6), 0.2, P["DK"], k=0.05)
    cowcatcher(sc, cab[1] - 8.0, 2.4, 6.2, 6.0, depth=3.6, n_bars=9)
    for x in (-3.8, 3.8):
        skull3d(sc, (x, cab[1] - 8.6, 6.8), (0, -1, 0.2), 0.7)
    spikes(sc, cab + (-4.6, -2.0, 3.8), cab + (4.6, -2.0, 3.8), 5, (0, -0.6, 1), 1.4)
    chain(sc, cab + (-5.2, -3.0, 3.4), cab + (-5.2, 3.0, -1.8), sag=0.8)
    jerrycan(sc, (3.8, -6.0, 6.65), P["OLIVE"], axes=((0, 1, 0), (-1, 0, 0)))
    flag(sc, cab + (4.0, 3.4, 3.6), 7.5, P["OX"], seed=8)
    vh.rust_patches(sc, tank_c, 12, 24, 14, size=1.1, colours=RUSTC)
    bullet_holes(sc, tank_c, 14, 18, 15, zmin=6.0, cluster=0.5)
    bullet_holes(sc, cab, 10, 12, 16, zmin=5.0)
    dents(sc, [(5.2, -12.0, 9.0), (-4.5, -19.6, 7.4), (4.8, 2.0, 13.0)], 0.6)
    ground_cut(sc)
    return _beast_fig({"head": cab + (0, -3.65, 1.6)})


# ---------------------------------------------------------------- bus
def wasteland_bus(sc):
    """A barely-running wreck of a bus: sun-bleached, dust-caked paint over rust, a rounded old-school body with a
    raked nose, sagging toward its flat front tyre, peppered with bullet holes, boarded and plated windows, a roof
    rack of junk and a smoking stack."""
    mats(sc)
    PAINT, DUSTY, GRIME = "#746a52", "#8a8068", "#655c4c"
    sc.material("matte", PAINT, DUSTY, GRIME)
    r, w = 3.6, 2.4
    # the whole body is rolled toward the flat front-right tyre and pitched nose-down a touch
    roll, pitch = 0.085, 0.035
    piv = np.array([0, 0, 6.0])
    cr, sr, cp, sp = np.cos(roll), np.sin(roll), np.cos(pitch), np.sin(pitch)

    def R(v):  # rotate a direction: roll about Y (right side drops), then pitch about X (nose drops)
        v = np.asarray(v, float)
        x, y, z = v[0] * cr + v[2] * sr, v[1], -v[0] * sr + v[2] * cr
        return np.array([x, y * cp + z * sp, -y * sp + z * cp])

    def T(p):
        return piv + R(np.asarray(p, float) - piv)

    AX = (R((1, 0, 0)), R((0, 1, 0)))

    def box(c, half, rnd, colour, **kw):
        kw.setdefault("axes", AX)
        sc.box(T(c), half, rnd, colour, **kw)

    # body: a lower box with a deep radius, a rounded roof shell, a raked nose
    c = np.array([0, -0.5, 12.6])
    box(c, (8.4, 33.5, 6.4), 2.6, PAINT, k=0.3, noise=(0.04, 3, 0))
    sc.ellipsoid(T(c + (0, 0, 5.2)), (8.4, 34.6, 3.6), PAINT, axes=AX, k=0.6, noise=(0.04, 3, 0),
                 clip=(R((0, 0, -1)), T(c + (0, 0, 4.4))), clipk=0.4)
    box(c + (0, 0, 5.6), (8.35, 33.0, 2.4), 2.3, PAINT, k=0.5)  # window band blending into the roof
    for x in (-1, 1):
        for y in (-24.0, 22.0):
            sc.cylinder((x * 8.7, y, wheel_z(r)), X, r + 0.7, 0.8, 0.1, None, op="s", k=0.15)  # wheel arches
        box((x * 8.45, 1.0, 9.0), (0.12, 31.5, 0.25), 0.05, P["BLACK"], k=0.02)  # rub strip
        for i, y in enumerate(np.arange(-22, 31, 6.0)):  # windows: grimy glass, broken, boarded or plated
            p = np.array([x * 8.4, y, 17.4])
            kind = (i * 7 + (x > 0) * 3) % 4
            box(p, (0.14, 2.5, 2.2), 0.3, P["GLASS"] if kind != 2 else P["BLACK"], k=0.03)
            if kind == 1:
                for z, a in ((16.6, 0.25), (18.2, -0.2)):
                    sc.box(T(p + (x * 0.25, 0, z - 17.4)), (0.15, 2.9, 0.42), 0.1, P["WOOD"],
                           axes=(AX[0], R((0, np.cos(a), np.sin(a)))), k=0.03)
            if kind == 3:
                patch(sc, T(p + (x * 0.2, 0, 0)), R((x, 0, 0)), (2.7, 2.4), P["SCRAP"], tilt=0.06 * x)
        for y0, y1, h in ((-26.0, -12.0, 1.6), (6.0, 18.0, 1.3)):  # rust bleeding up from the sills
            box((x * 8.47, (y0 + y1) / 2, 7.6 + h / 2), (0.08, (y1 - y0) / 2, h / 2), 0.2, P["RUST"], k=0.06,
                noise=(0.08, 3, 1))
        for y in (-14.0, 2.0, 16.0):  # dust caked low on the flanks
            box((x * 8.48, y, 7.2), (0.06, 4.0, 0.9), 0.3, DUSTY, k=0.08, noise=(0.08, 3, 1))
    for x, y, flat in ((-8.4, -24.0, False), (8.4, -24.0, True), (-8.4, 22.0, False), (8.4, 22.0, False)):
        tyre(sc, (x, y, wheel_z(r, flat)), r, w, S, flat=flat, hub=P["DK"])
    for y in (-24.0, 22.0):
        sc.capsule((-7.4, y, wheel_z(r)), (7.4, y, wheel_z(r) - 0.3 if y < 0 else wheel_z(r)), 0.55, 0.55, P["DK"], k=0.1)
    for x in (-2.6, 2.6):
        sc.capsule((x, -24.0, wheel_z(r) - 0.2), T((x, -24.0, 7.6)), 0.6, 0.6, P["DK"], k=0.1)
        sc.capsule((x, 22.0, wheel_z(r)), T((x, 22.0, 7.6)), 0.6, 0.6, P["DK"], k=0.1)
    box((0, -33.9, 17.0), (6.8, 0.25, 2.8), 0.5, P["GLASS"], k=0.03)  # windscreen
    for a, b in (((-5.0, -34.2, 15.6), (-2.0, -34.2, 18.0)), ((-2.0, -34.2, 18.0), (1.0, -34.2, 17.2)),
                 ((-2.0, -34.2, 18.0), (-3.0, -34.2, 19.4))):
        sc.capsule(T(a), T(b), 0.05, None, P["BLACK"], k=0.01)
    patch(sc, T((4.0, -34.0, 16.6)), R((0, -1, 0)), (2.4, 2.0), P["SCRAP"], tilt=0.15)
    box((0, -33.9, 8.8), (6.0, 0.3, 1.4), 0.2, P["DK"], k=0.05)  # grille
    for x in np.linspace(-5.4, 5.4, 10):
        box((x, -34.2, 8.8), (0.1, 0.08, 1.2), 0.02, P["BLACK"], k=0.01)
    lamp(sc, T((-6.4, -33.9, 9.4)), R((0, -1, 0)), 0.8, S)
    sc.sphere(T((6.4, -34.4, 9.4)), 0.8, None, op="s", k=0.05)  # smashed lamp
    sc.sphere(T((6.4, -34.0, 9.4)), 0.45, P["BLACK"], k=0.02)
    box((0, -33.4, 7.0), (8.4, 0.6, 0.7), 0.3, P["RUST_DK"], k=0.05)  # bumper
    sc.box(T((5.0, -34.05, 6.0)), (1.4, 0.6, 0.08), 0.03, P["DK"], axes=(X, unit((0, 0.3, 1))), k=0.02)  # dangling plate
    box((8.45, -18.5, 14.4), (0.14, 2.0, 5.4), 0.2, P["DK"], k=0.03)  # door
    # roof rack of junk
    for x in np.linspace(-5.6, 5.6, 4):
        sc.capsule(T((x, -22.0, 22.7)), T((x, 24.0, 22.7)), 0.25, None, P["STEEL"], k=0.02)
    for y in (-22, -8, 8, 24):
        sc.capsule(T((-6.6, y, 21.8)), T((6.6, y, 22.7)), 0.25, None, P["STEEL"], k=0.02)
        for x in (-6.6, 6.6):
            sc.capsule(T((x, y, 20.6)), T((x, y, 22.7)), 0.2, None, P["STEEL"], k=0.02)
    spare(sc, T((-3.0, -14.0, 23.8)), r, w, S, n=R((0, 0, 1)))
    spare(sc, T((-3.0, -14.0, 26.2)), r * 0.9, w, S, n=R((0, 0.2, 1)))
    jerrycan(sc, T((2.0, -2.0, 24.1)), P["OLIVE"], axes=AX)
    jerrycan(sc, T((2.0, 1.0, 24.1)), P["OX"], axes=AX)
    sc.cylinder(T((4.0, 14.0, 24.4)), AX[0], 1.6, 2.4, 0.3, P["RUST"], k=0.1)  # oil drum
    sc.box(T((-3.0, 15.0, 23.6)), (2.2, 3.0, 0.8), 0.6, "#6a5a48", axes=AX, k=0.2, noise=(0.1, 4, 1))  # tarp bundle
    for i, y in enumerate((-6.0, -4.0)):
        sandbag(sc, T((-1.9, y, 23.1)), 0.15 * i)
    stack(sc, T((-7.4, 31.0, 7.0)), T((-7.6, 32.6, 25.0)), r=0.7)
    sc.chain([T((-7.6, 33.2, 26.4)), T((-6.6, 35.2, 29.0)), T((-5.4, 37.4, 31.0))], [1.3, 1.8, 2.3], "#4a4644", k=0.6,
             noise=(0.25, 2, 3))
    sc.sphere(T((-5.0, 38.4, 32.0)), 2.4, "#5a5654", k=0.6, noise=(0.3, 2, 4))
    # rear: emergency door with a skull sprayed on, bumper, plate
    box((0, 33.1, 14.0), (5.0, 0.2, 5.0), 0.4, P["DK"], k=0.04)
    skull_decal(sc, T((0, 33.35, 15.2)), R((0, 1, 0)), 1.6, colour=P["OX"])
    box((0, 32.6, 7.0), (8.4, 0.6, 0.7), 0.3, P["RUST_DK"], k=0.05)
    for x in (-1, 1):  # strafing bursts stitched down both flanks
        for (y0, z0), (y1, z1) in (((-30.0, 9.0), (-14.0, 12.5)), ((-8.0, 13.0), (8.0, 10.0)), ((12.0, 9.5), (30.0, 12.0)),
                                   ((-26.0, 19.6), (-6.0, 20.4))):
            hole_row(sc, T((x * 8.4, y0, z0)), T((x * 8.4, y1, z1)), 8, R((x, 0, 0)))
    vh.rust_patches(sc, T(c), 20, 40, 31, zmin=8.0, size=2.4, colours=(DUSTY, GRIME, "#958664"))  # dust caked on
    vh.rust_patches(sc, T(c), 20, 30, 21, zmin=4.0, size=1.3, colours=RUSTC)
    for seed, ctr in ((22, (0, -18.0, 14.0)), (23, (0, 0.0, 14.0)), (24, (0, 18.0, 14.0))):  # bursts of fire
        bullet_holes(sc, T(ctr), 18, 20, seed, zmin=6.0, spread=(1, 0.25, 0.35), cluster=0.6)
    bullet_holes(sc, T((0, -24, 15)), 16, 10, 25, zmin=6.0, spread=(0.4, 1, 0.4))
    dents(sc, [T((8.4, -26.0, 12.0)), T((-8.4, 10.0, 11.0)), T((6.0, -33.6, 12.0)), T((-8.3, 26.0, 16.0))], 0.9)
    ground_cut(sc)
    return _beast_fig({"head": T((0, -33.9, 17.0))})


WASTELAND = {
    "rd_tank": _mk(rd_tank, "rd"),
    "rd_apc": _mk(rd_apc, "rd"),
    "rd_car": _mk(rd_car, "rd"),
    "rd_jeep": _mk(rd_jeep, "rd"),
    "rd_tanker": _mk(rd_tanker, "rd"),
    "wasteland_bus": _mk(wasteland_bus, s=1.3),
}
