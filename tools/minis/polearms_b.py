"""Halberdiers and hammer wielders (batch B): one polearm fighter and one war-hammer fighter for each of five armies,
built from that army's own body, kit and face helpers (like quarterstaffs.py), each caught at a different moment of
the fight.
  fmr_halberd     hauling a rider down: the living-wood halberd's curled fiddlehead hook pulled back over her shoulder
  fmr_hammer      striding out with a burl-wood mallet shouldered, the free arm swinging
  orc_halberd     overhead chop wound up: a scrap-forged cleaver halberd high over his right shoulder
  orc_hammer      the scrap maul smashed down into a boulder on the base, rubble everywhere
  elf_halberd     set against a charge: the butt grounded behind her heel, the leaf-bladed voulge angled up at a rider
  elf_hammer      at the top of a swing: the slender beaked hammer cocked high behind her right shoulder
  kobold_halberd  set against a charge, the halberd three times his height, cowering behind it, butt by his heel
  kobold_hammer   at the top of a swing, the sledge so heavy it is tipping him over backwards
  skel_halberd    a dead town watchman hooking an iron grave cross toward him with his old bill-halberd
  skel_hammer     a dead quarryman bringing his maul down into a split boulder
The kobolds use kobold_crossbow's bare round head (horde.kobold_head soft) on slim blue and green warren bodies.
Long hafts print: every haft is at least 0.8 mm thick and either braced by both fists or grounded on the base."""
import numpy as np

from body import R, L, sgn, scale_joints
from scene import unit, perp_frame, shade
from marines import rot
from pikemen import grip
from squad import place_hand
from quarterstaffs import stance, take
import fae
import greenskins as gs
import elfarmy as ea
import kobolds as kb
import druids as dr
from horde import kobold_head

Z = np.array([0, 0, 1.0])
GROUND = 3.0


# ---------------------------------------------------------------- shared
def hand(f, side, g, fwd, palm, style="open", pole=None):
    place_hand(f, side, np.asarray(g, float), fwd, palm, style, pole=pole)


def frame2(d, hint):
    """Unit d plus a unit vector e perpendicular to it, as near `hint` as possible, and n = d x e."""
    d = unit(d)
    e = np.asarray(hint, float) - d * np.dot(hint, d)
    e = unit(e) if np.linalg.norm(e) > 1e-4 else perp_frame(d)[0]
    return d, e, np.cross(d, e)


def bands(sc, a, d, ts, r, colour, tube=0.1, **kw):
    for t in ts:
        sc.torus(a + d * t, d, r, tube, colour=colour, k=0.03, **kw)


def wraps(sc, a, d, t0, t1, r, colour, step=0.16, tube=0.09):
    for t in np.arange(t0, t1, step):
        sc.torus(a + d * t, d, r, tube, colour=colour, k=0.03, noise=(0.02, 9, 2))


def rubble(sc, c, rng, col, col2, n=9, spread=3.2, size=0.9):
    """A heap of broken stone round c on the ground: angular chunks lying at odd angles (figure part, they shape
    the profile), and flat chips scattered further out in the base."""
    c = np.asarray(c, float)
    for i in range(n):
        a = rng.uniform(0, 2 * np.pi)
        r = spread * np.sqrt(rng.uniform(0.15, 1.0))
        s = size * rng.uniform(0.55, 1.15)
        p = c + np.array([r * np.cos(a), r * np.sin(a), 0.0])
        p[2] = GROUND + s * 0.45
        ax = unit(rng.normal(size=3))
        ay = unit(np.cross(ax, rng.normal(size=3)))
        sc.box(p, (s * 0.75, s * 0.55, s * 0.5), 0.12, (col, col2)[i % 2], axes=(ax, ay), k=0.06,
               noise=(0.05, 5, 0))
    with sc.part("base"):
        for i in range(10):
            a = rng.uniform(0, 2 * np.pi)
            r = spread + rng.uniform(0.3, 3.0)
            p = c + np.array([r * np.cos(a), r * np.sin(a), 0])
            if np.hypot(p[0], p[1]) > 9.6:
                continue
            p[2] = GROUND + 0.08
            sc.box(p, (rng.uniform(0.25, 0.5), rng.uniform(0.2, 0.4), 0.14), 0.05, (col, col2)[i % 2],
                   axes=((np.cos(a * 3), np.sin(a * 3), 0), (-np.sin(a * 3), np.cos(a * 3), 0)), k=0.03)


def split_boulder(sc, c, r, col, col_dk, crack_dir, rng):
    """A boulder broken open by a blow: two halves leaning apart with a dark crack between them."""
    c = np.array([c[0], c[1], GROUND], float)
    cd = unit(np.array([crack_dir[0], crack_dir[1], 0.0]))
    sd = np.cross(Z, cd)
    for s_ in (-1, 1):
        p = c + sd * s_ * (r * 0.42) + Z * (r * 0.55 - 0.2)
        tilt = unit(Z + sd * s_ * 0.35)
        sc.ellipsoid(p, (r * 0.55, r * 0.95, r * 0.62), col, axes=(np.cross(cd, tilt), cd), k=0.15,
                     noise=(0.08, 4, 0), clip=(-sd * s_, c + sd * s_ * 0.12), clipk=0.05)
    sc.box(c + Z * (r * 0.5), (0.16, r * 0.9, r * 0.6), 0.05, col_dk, axes=(sd, cd), k=0.08)  # the dark crack face
    return c + Z * (r * 1.05)


def smash(g, S, s):
    """A hammer brought down from the fist g so that its striking face, s out from the centre of a head set
    across the haft, lands on the point S: returns (haft dir, head centre, face dir). In the vertical plane
    through g and S, (Lh, s) rotated by the haft's angle below the horizontal gives S's offset from g."""
    S = np.asarray(S, float)
    fw = unit(np.array([S[0] - g[0], S[1] - g[1], 0.0]))
    Dh, Dv = np.hypot(S[0] - g[0], S[1] - g[1]), g[2] - S[2]
    Lh = np.sqrt(max(Dh ** 2 + Dv ** 2 - s ** 2, 1.0))
    alpha = np.arctan2(Dv, Dh) - np.arctan2(s, Lh)
    ca, sa = np.cos(alpha), np.sin(alpha)
    d = fw * ca - Z * sa
    face = -(Z * ca + fw * sa)
    return d, g + d * Lh, face


# ---------------------------------------------------------------- misremembered: living-wood halberd, hook pulling
def living_haft(sc, a, b, r, rng, sprouts=4, moss=(0.3, 0.62)):
    """A haft of living wood: a crooked bark-grained branch, knots, moss rings at the grips, a few sprouts."""
    d = unit(b - a)
    Ls = np.linalg.norm(b - a)
    u, v = perp_frame(d)
    pts = [a + d * Ls * t + (u * np.sin(t * 8.0) + v * np.cos(t * 6.0)) * 0.06 for t in np.linspace(0, 1, 10)]
    sc.chain(pts, list(np.linspace(r * 1.08, r * 0.94, 10)), fae.BARK, k=0.04, noise=(0.03, 7, 1))
    for i, t in enumerate((0.16, 0.47, 0.81)):
        o = unit(u * np.cos(i * 2.4) + v * np.sin(i * 2.4))
        sc.ellipsoid(a + d * Ls * t + o * r * 0.7, (0.32, 0.5, 0.28), fae.BARK_LT, axes=(o, d), k=0.15)
    for t0 in moss:
        wraps(sc, a, d, Ls * t0, Ls * t0 + 1.0, r * 0.98, fae.MOSS, step=0.22, tube=0.15)
    for i in range(sprouts):
        t = 0.1 + 0.8 * (i + 0.5) / sprouts
        o = unit(u * np.cos(i * 2.1 + 1) + v * np.sin(i * 2.1 + 1))
        p = a + d * Ls * t + o * r * 0.8
        tip = p + unit(o + d * 0.8) * 0.9
        sc.capsule(p, tip, 0.12, 0.08, fae.BARK_LT, k=0.04)
        for j in range(2):
            oo = unit(o + d * 0.6 + (u * np.cos(j * 3.1) + v * np.sin(j * 3.1)) * 0.7)
            dr.leaf(sc, tip - oo * 0.2, oo, np.cross(oo, d), 0.9 + 0.2 * rng.uniform(), (fae.FERN, fae.LEAF)[j], k=0.08)


def fiddlehead(sc, root, out, back, size, colour, r0=0.34, r1=0.16, turns=1.35):
    """A fern fiddlehead curling from root: out along `out`, then rolling over toward `back` into a tight spiral."""
    out, back = unit(out), unit(back)
    pts = []
    n = 16
    for i in range(n):
        t = i / (n - 1)
        th = t * turns * 2 * np.pi
        rad = size * (1 - 0.78 * t)
        c = root + out * size * 1.1
        pts.append(c - out * rad * np.cos(th) * 1.0 + back * rad * np.sin(th))
    pts[0] = root
    sc.chain(pts, list(np.linspace(r0, r1, n)), colour, k=0.06, noise=(0.03, 9, 0))
    for i in (3, 6, 9):  # little curled pinnae on the outer whorl
        t = unit(pts[i + 1] - pts[i - 1])
        o = unit(pts[i] - (root + out * size * 1.1))
        sc.ellipsoid(pts[i] + o * 0.3, (0.32, 0.12, 0.1), fae.FERN_LT, axes=(o, t), k=0.05)
    return pts


def root_halberd(sc, a, b, hook_dir, rng):
    """Living-wood halberd from butt a to head b: a carved-root axe blade on the side away from hook_dir, a curled
    fern fiddlehead for the back hook, and a sprouting spear point of pale heartwood."""
    d, e, n = frame2(b - a, -np.asarray(hook_dir, float))      # e: the blade side; -e: the hook side
    living_haft(sc, a, b, 0.44, rng)
    sc.ellipsoid(b - d * 0.6, (0.75, 0.75, 1.5), fae.BARK, axes=(e, d), k=0.15, noise=(0.05, 6, 0))  # burled socket
    fae.bramble_twine(sc, b - d * 2.2, b + d * 0.2, 0.62, turns=1.6, rng=rng)
    # the blade: a slab of root wood, the edge a pale cut face, root ridges grown across it
    bc = b + e * 1.8 - d * 0.8
    sc.box(bc - e * 0.5, (1.2, 1.5, 0.22), 0.15, fae.CEDAR_DK, axes=(e, d), k=0.1, noise=(0.03, 6, 1))
    sc.ellipsoid(bc + e * 0.25, (1.2, 2.9, 0.2), fae.CEDAR_DK, axes=(e, d), k=0.2, noise=(0.03, 6, 1))
    edge = [bc + e * 0.4 - d * 3.1, bc + e * 1.2 - d * 1.6, bc + e * 1.45, bc + e * 1.2 + d * 1.6,
            bc + e * 0.4 + d * 3.1]  # the crescent edge: pale cut heartwood, horns swept back toward the haft
    sc.chain(edge, [0.12, 0.2, 0.22, 0.2, 0.12], fae.CEDAR_LT, k=0.12, noise=(0.02, 8, 1))
    for i, s in enumerate((-1.3, -0.2, 0.9)):
        p0 = b + e * 0.3 + d * (s - 0.6)
        p1 = bc + e * 0.9 + d * (s * 1.25 + 0.1)
        sc.chain([p0, (p0 + p1) / 2 + n * 0.2 * (-1) ** i, p1], [0.17, 0.13, 0.07], fae.BARK_LT, k=0.05)
    # the hook: a fiddlehead rolled back toward the wielder
    fiddlehead(sc, b - d * 0.7 - e * 0.45, -e, -d, 1.15, fae.FERN, r0=0.38, r1=0.2)
    # the spear point: pale heartwood shoot with a leaf at its foot
    sc.capsule(b + d * 0.4, b + d * 3.6, 0.42, 0.06, fae.CEDAR_LT, k=0.06, noise=(0.02, 9, 1))
    for j in range(3):
        o = unit(d * 0.5 + (e * np.cos(j * 2.1) + n * np.sin(j * 2.1)) * 0.9)
        dr.leaf(sc, b + d * 0.6, o, np.cross(o, d), 1.1, (fae.FERN, fae.LEAF, fae.FERN_LT)[j], k=0.08)
    # a little root-knot butt cap
    sc.sphere(a - d * 0.1, 0.55, fae.BARK_LT, k=0.12, noise=(0.05, 7, 0))


def fmr_halberd(sc):
    """Fern soldier dragging a rider out of the saddle: sunk low on her bent back leg with the front leg braced out
    straight, the halberd's curled fiddlehead hook caught high over someone ahead and hauled back, the rear fist
    low at her hip and the lead fist high on the haft, helm tipped up at what she is pulling down."""
    seed = 131
    drop = 2.6
    legs = stance(drop, 0.92, (((-2.4, 4.4, 4.1), (-0.5, -1, 0.2), (-0.5, -0.9, 0)),
                               ((2.6, -5.0, 4.1), (0.3, -1, 0.3), (0.3, -1, 0))), female=True)
    f = fae.fern_soldier(sc, seed, legs, drop=drop, lean=-0.26, twist=0.12, head_turn=-0.1, head_tilt=-0.25)
    gR = f.J["shoulderR"] + rot(f, (1.6, -3.4, -4.0))
    gL = f.J["shoulderL"] + rot(f, (-1.2, -6.3, 0.4))
    h = take(f, gR, gL, poleR=(-1, 0.3, -0.6), poleL=(1, -0.2, -1), flipR=False, flipL=False)
    a, b = gR - h * 4.0, gL + h * 15.5
    fae.finish(sc, f, seed, fruit=False)
    root_halberd(sc, a, b, -Z, np.random.default_rng(seed))
    print(f"  fmr halberd head {np.round(b, 1)}, butt {np.round(a, 1)}")
    return f


# ---------------------------------------------------------------- misremembered: burl mallet, shouldered mid-stride
def burl_mallet(sc, a, top, m, rng):
    """A mallet grown, not made: a living haft from a to top, and across it (along m) a great lump of burl wood,
    bark-skinned, its end faces cut to show the rings, roots from it gripping down the haft, moss on its crown."""
    d = unit(top - a)
    living_haft(sc, a, top, 0.5, rng, sprouts=2, moss=(0.12,))
    m = unit(m - d * np.dot(m, d))
    w = np.cross(d, m)
    c = top + d * 0.3
    E = 2.5  # half-length of the head: both ends sawn flat
    cut = dict(clip=(m, c + m * E), clip2=(-m, c - m * E), clipk=0.1)
    sc.ellipsoid(c, (3.0, 2.0, 2.05), fae.BARK, axes=(m, w), k=0.2, noise=(0.08, 4, 0), **cut)
    for i in range(6):  # burl lumps
        o = unit(m * rng.uniform(-0.8, 0.8) + w * rng.uniform(-1, 1) + d * rng.uniform(-0.6, 1))
        sc.sphere(c + o * 1.75, rng.uniform(0.55, 0.8), fae.BARK, k=0.3, noise=(0.06, 6, 0), **cut)
    with sc.detail(0.1):
        for s_ in (-1, 1):  # the sawn end faces: pale heartwood with growth rings
            fc = c + m * s_ * E
            sc.cylinder(fc - m * s_ * 0.05, m, 1.55, 0.06, 0.03, fae.CEDAR_LT, k=0.05)
            for rr in (0.4, 0.8, 1.2):
                sc.torus(fc + m * s_ * 0.01, m, rr, 0.05, colour=fae.CEDAR_DK, k=0.02)
            sc.sphere(fc, 0.14, fae.CEDAR_DK, k=0.03)
    for i in range(3):  # roots gripping down the haft
        o = unit(w * np.cos(i * 2.1) + m * np.sin(i * 2.1) * 0.6)
        p0 = c - d * 1.2 + o * 1.0
        sc.chain([p0, top - d * 1.6 + o * 0.6, top - d * 2.8 + o * 0.48, top - d * 3.6 + o * 0.46],
                 [0.24, 0.18, 0.14, 0.1], fae.BARK_LT, k=0.08)
    sc.ellipsoid(c + w * 1.6 + d * 0.6, (1.3, 0.9, 0.4), fae.MOSS, axes=(m, d), k=0.2, noise=(0.05, 9, 0))
    for j in range(3):
        o = unit(w + m * (j - 1) * 0.6 + d * 0.4)
        fae.frond(sc, c + w * 1.5 + m * (j - 1) * 0.8, o, d, 2.0 - 0.3 * j, (fae.FERN, fae.FERN_LT)[j % 2], n=6)


def fmr_hammer(sc):
    """Fern soldier striding out to the line with her burl mallet shouldered: right fist up by her collarbone on
    the haft, the great lump of wood riding behind her shoulder, left arm swinging back with the stride, helm
    turned to look along the line."""
    seed = 132
    drop = 1.0
    legs = stance(drop, 0.92, (((-2.0, 3.6, 4.1), (-0.3, -1, 0.1), (-0.2, -1, 0)),
                               ((2.0, -4.0, 4.1), (0.2, -1, 0.4), (0.15, -1, 0))), female=True)
    f = fae.fern_soldier(sc, seed, legs, drop=drop, lean=0.1, twist=-0.18, head_turn=0.45, head_tilt=0.05)
    gR = f.J["shoulderR"] + rot(f, (0.9, -3.0, 0.6))
    h0 = unit(rot(f, (-0.12, 1.0, 0.32)))
    grip(f, R, gR, h0, flip=False, pole=(-1, 0.2, -0.8))
    hand(f, L, f.J["shoulderL"] + rot(f, (0.7, 3.8, -5.2)), rot(f, (0.1, 0.6, -1)), rot(f, (-1, 0, 0)), "relaxed",
         pole=(1, -0.2, -0.3))
    fae.finish(sc, f, seed, fruit=False)
    # rest the haft on the top of the (dressed) shoulder
    shp = f.J["shoulderR"] + rot(f, (-0.1, 0.3, 0))
    q = sc.surface(shp + Z * 5, -Z, reach=7)
    rest = (q if q is not None else shp + Z * 1.0) + Z * 0.45
    h = unit(rest - gR)
    print(f"  fmr mallet: rest {np.round(rest, 1)}, haft angle {np.degrees(np.arcsin(h[2])):.0f} deg")
    a, top = gR - h * 4.2, gR + h * 11.5
    burl_mallet(sc, a, top, unit(Z - h * np.dot(Z, h)) * 0.8 + rot(f, (1, 0, 0)) * 0.6, np.random.default_rng(seed))
    return f


# ---------------------------------------------------------------- orcs: scrap cleaver-halberd, overhead chop
def scrap_halberd(sc, a, b, edge, rng):
    """Orc halberd from butt a to head b: an iron-banded pole, a huge notched cleaver blade cut from scrap plate
    and riveted to a pipe socket on the `edge` side, a bent rebar hook behind, a sharpened rebar spike on top,
    rag bindings and a dangling bone charm."""
    G = gs.G
    d, e, n = frame2(b - a, edge)
    Ls = np.linalg.norm(b - a)
    sc.capsule(a, b, 0.58, 0.54, G["WOOD_DK"], k=0.04, noise=(0.035, 6, 1))
    sc.capsule(a - d * 0.2, a + d * 1.3, 0.72, 0.68, G["IRON"], k=0.05, mat="metal")                 # butt cap
    sc.sphere(a - d * 0.25, 0.6, G["IRON"], k=0.15)
    for t in (0.22, 0.45, 0.62):
        c = a + d * Ls * t
        sc.capsule(c - d * 0.3, c + d * 0.3, 0.66, None, G["IRON_LT"], k=0.04)                     # iron bands
        for i in range(4):
            o = np.cos(i * 1.57 + t * 5) * e + np.sin(i * 1.57 + t * 5) * n
            sc.sphere(c + o * 0.64, 0.13, G["IRON"], k=0.02)
    wraps(sc, a, d, Ls * 0.3, Ls * 0.4, 0.62, G["RAG"], step=0.2, tube=0.12)
    wraps(sc, a, d, Ls * 0.66, Ls * 0.74, 0.6, G["LEATHER"], step=0.18, tube=0.11)
    # pipe socket
    sc.capsule(b - d * 4.4, b + d * 0.4, 0.78, 0.76, G["RUST"], k=0.04, noise=(0.03, 7, 0))
    for t in (-4.2, -2.4, 0.2):
        sc.torus(b + d * t, d, 0.8, 0.14, colour=G["IRON"], k=0.03)
    # the cleaver blade: thick scrap plate, a long convex edge, notches hacked in it
    bc = b + e * 2.6 - d * 2.0
    sc.box(bc, (2.0, 2.9, 0.26), 0.18, G["IRON_LT"], axes=(e, d), k=0.05, noise=(0.03, 5, 0), mat="metal")
    sc.ellipsoid(bc + e * 1.7, (0.9, 3.3, 0.25), G["IRON_LT"], axes=(e, d), k=0.15, mat="metal")
    sc.ellipsoid(bc + e * 2.35, (0.4, 3.0, 0.14), G["STEEL"], axes=(e, d), k=0.08, mat="metal")       # bright edge
    for t in (-1.8, 0.3, 1.9):
        sc.sphere(bc + e * 2.75 + d * t, 0.32, None, op="s", k=0.05)                                  # notches
    for t in (-2.2, -0.6, 1.0, 2.4):
        for s_ in (-1, 1):
            sc.sphere(bc - e * 1.55 + d * t + n * s_ * 0.24, 0.14, G["IRON"], k=0.02)               # rivets
    sc.box(bc + e * 0.3 + d * 0.6 + n * 0.27, (0.9, 0.8, 0.05), 0.04, G["RUST"], axes=(e, d), k=0.05,
           noise=(0.04, 6, 0))                                                                        # patch
    # the back hook: a heavy bent rebar
    hk = [b - d * 1.6 - e * 0.6, b - d * 1.5 - e * 1.8, b - d * 2.2 - e * 2.9, b - d * 3.3 - e * 3.2]
    sc.chain(hk, [0.36, 0.33, 0.28, 0.16], G["IRON"], k=0.06, noise=(0.03, 9, 2), mat="metal")
    # the spike: sharpened rebar lashed into the socket
    sc.capsule(b, b + d * 4.4, 0.38, 0.05, G["IRON"], k=0.04, noise=(0.02, 10, 2), mat="metal")
    wraps(sc, b, d, 0.1, 1.0, 0.46, G["RAG"], step=0.17, tube=0.1)
    # a bone charm on a thong from the socket
    p = b - d * 4.0 - e * 0.85
    sc.chain([p, p - n * 0.4 - Z * 0.7, p - n * 0.5 - Z * 1.3], [0.08, 0.08, 0.08], G["LEATHER"], k=0.03)
    sc.capsule(p - n * 0.5 - Z * 1.3, p - n * 0.5 - Z * 2.3, 0.2, 0.17, G["BONE"], k=0.05)


def orc_halberd(sc):
    """Orc winding up a huge overhead chop: stepping in on the left foot, both fists raised above his brow, the
    scrap cleaver-halberd swept back high over his right shoulder so the blade hangs up behind his head, back
    arched, roaring up at the foe he means to split."""
    seed = 133
    drop = 1.8
    legs = stance(drop, 1.16, (((-3.4, 3.4, 4.1), (-0.6, -1, 0.1), (-0.45, -0.9, 0)),
                               ((3.2, -4.0, 4.1), (0.5, -1, 0.4), (0.45, -0.9, 0))))
    f = gs.orc_body(sc, seed, legs, drop=drop, lean=-0.12, twist=-0.3, head_tilt=-0.18, head_turn=0.3)
    gs.orc_kit(sc, f)
    hu = unit(rot(f, (-0.55, 0.72, 0.55)))                 # up the haft, back over the right shoulder
    gL = f.J["shoulderR"] + rot(f, (1.2, -2.5, 1.4))       # the left fist low on the haft, before the right shoulder
    gR = gL + hu * 3.0                                     # the right fist above it
    take(f, gR, gL, poleR=(-1, 0.2, -0.4), poleL=(1, -0.6, -0.5), flipR=False, flipL=False)
    a, b = gL - hu * 3.6, gR + hu * 11.5
    gs.orc_arms(sc, f)
    scrap_halberd(sc, a, b, rot(f, (0, -1, 0.6)), np.random.default_rng(seed))
    gs.orc_face(sc, f, hair="topknot", paint="eyes", mouth="roar", tusk=1.2)
    print(f"  orc halberd head {np.round(b, 1)}, butt {np.round(a, 1)}")
    return f


# ---------------------------------------------------------------- orcs: scrap maul smashed into a boulder
def scrap_maul(sc, a, top, face, rng):
    """Orc maul: a thick iron-strapped haft from a to top, the head a great cast-iron block (an old engine weight)
    with a cog bolted to the back face, its striking face (toward `face`) battered flat, spikes welded round it."""
    G = gs.G
    d = unit(top - a)
    Ls = np.linalg.norm(top - a)
    face = unit(face - d * np.dot(face, d))
    w = np.cross(d, face)
    sc.capsule(a, top + d * 1.2, 0.62, 0.66, G["WOOD_DK"], k=0.04, noise=(0.035, 6, 1))
    sc.sphere(a - d * 0.2, 0.82, G["IRON"], k=0.12, mat="metal")                                      # pommel lump
    wraps(sc, a, d, 0.5, 3.4, 0.66, G["LEATHER"], step=0.2, tube=0.12)
    for t in (0.42, 0.62):
        sc.capsule(a + d * (Ls * t - 0.25), a + d * (Ls * t + 0.25), 0.72, None, G["IRON_LT"], k=0.04)
    for s_ in (-1, 1):  # langets: iron straps down the haft
        sc.box(top - d * 2.2 + w * s_ * 0.6, (0.08, 2.2, 0.3), 0.05, G["IRON"], axes=(w, d), k=0.05)
    c = top + d * 0.6
    sc.box(c, (1.6, 1.6, 2.6), 0.3, G["IRON"], axes=(w, d), k=0.08, noise=(0.04, 5, 0), mat="metal")
    sc.box(c + face * 2.6, (1.75, 1.75, 0.18), 0.12, G["IRON_LT"], axes=(w, d), k=0.05, mat="metal")   # battered face
    sc.box(c + face * 1.2, (1.68, 1.68, 0.12), 0.05, G["RUST"], axes=(w, d), k=0.04)                  # rust band
    gc = c - face * 2.75                                                                               # the cog behind
    sc.cylinder(gc, face, 1.6, 0.22, 0.08, G["RUST"], k=0.05)
    for i in range(10):
        a_ = i * 2 * np.pi / 10
        o = d * np.cos(a_) + w * np.sin(a_)
        sc.box(gc + o * 1.75, (0.28, 0.28, 0.2), 0.05, G["RUST"], axes=(o, face), k=0.04)
    sc.cylinder(gc - face * 0.2, face, 0.5, 0.2, 0.06, G["IRON"], k=0.04)
    for s_ in (-1, 1):  # welded spikes on the sides
        for t in (-1.0, 1.2):
            p = c + w * s_ * 1.55 + d * t
            sc.capsule(p, p + w * s_ * 1.1, 0.3, 0.04, G["IRON_LT"], k=0.05, mat="metal")


def orc_hammer(sc):
    """Orc bringing a scrap maul down with everything he has: legs straddled wide and bent, back hunched over the
    blow, both fists together at the end of the haft, the iron head buried in a boulder that has burst apart
    under it; rubble scattered round his boots, roaring."""
    G = gs.G
    seed = 134
    drop = 3.6
    legs = stance(drop, 1.25, (((-3.9, 2.0, 4.1), (-1, -0.5, 0.1), (-0.6, -0.8, 0)),
                               ((3.9, -0.6, 4.1), (1, -0.6, 0.1), (0.6, -0.8, 0))))
    f = gs.orc_body(sc, seed, legs, drop=drop, lean=0.62, twist=-0.08, head_tilt=0.35, head_turn=-0.1)
    gs.orc_kit(sc, f, plate=False, bare=True)
    rng = np.random.default_rng(seed)
    gR = f.J["shoulderR"] + rot(f, (2.9, -2.6, -5.9))
    strike = np.array([0.4, -6.4, GROUND + 2.5])
    d, head, face = smash(gR, strike, 2.75)
    r_b = (strike[2] + 0.3 - GROUND) / 1.05
    split_boulder(sc, strike, r_b, "#6e6656", "#2e2a24", (1, 0.3), rng)
    rubble(sc, strike, rng, "#6e6656", "#5a5444", n=9, spread=r_b + 1.2)
    gL = gR + d * 1.3
    take(f, gR, gL, poleR=(-1, 0.4, -0.4), poleL=(1, 0.3, -0.5), flipR=False, flipL=False)
    gs.orc_arms(sc, f, spikes=2)
    scrap_maul(sc, gR - d * 1.6, head - d * 0.6, face, rng)
    gs.orc_face(sc, f, hair="long", paint="cheeks", mouth="roar", tusk=1.25)
    print(f"  orc maul head {np.round(head, 1)}, strike {np.round(strike, 1)}, boulder r {r_b:.1f}")
    return f


# ---------------------------------------------------------------- elves: leaf voulge, set against a charge
def leaf_voulge(sc, a, b, edge):
    """Elven voulge from butt a to head b: a pale ash haft with a spiral inlay and silver rings, a long leaf-shaped
    blade swept forward from a silver socket on the `edge` side, a slim back fluke, a silver leaf-bud finial at
    the top and a silver spike at the butt."""
    E = ea.E
    d, e, n = frame2(b - a, edge)
    Ls = np.linalg.norm(b - a)
    sc.capsule(a, b, 0.42, 0.4, E["WOOD"], k=0.03, noise=(0.012, 9, 1))
    m = int(Ls / 0.5)
    pts = [a + d * (Ls * i / m) + (e * np.cos(i * 0.62) + n * np.sin(i * 0.62)) * 0.4 for i in range(m + 1)]
    sc.chain(pts[int(m * 0.55):], [0.07] * (m + 1 - int(m * 0.55)), E["WOOD_DK"], k=0.02)            # spiral inlay
    for t in (0.06, 0.32, 0.36, 0.62, 0.66):
        sc.torus(a + d * Ls * t, d, 0.44, 0.1, colour=E["SILVER"], k=0.02, mat="metal")
    sc.capsule(a - d * 0.2, a + d * 1.0, 0.46, 0.4, E["SILVER"], k=0.04, mat="metal")                 # butt shoe
    sc.capsule(a - d * 0.9, a - d * 0.2, 0.2, 0.3, E["SILVER_DK"], k=0.04, mat="metal")              # ground spike
    # silver socket with long langets
    sc.capsule(b - d * 3.2, b + d * 0.3, 0.52, 0.5, E["SILVER"], k=0.04, mat="metal")
    for s_ in (-1, 1):
        sc.box(b - d * 4.4 + n * s_ * 0.46, (0.2, 1.3, 0.05), 0.04, E["SILVER"], axes=(e, d), k=0.03, mat="metal")
    # the leaf blade: wide at its belly, drawn to a long point past the top, a raised midrib and a silver edge
    lc = b + d * 0.2 + e * 0.95                              # the leaf: one smooth blade swept up past the top
    la = unit(d * 0.95 + e * 0.3)
    lw = unit(np.cross(la, n))
    sc.ellipsoid(lc - la * 0.2, (1.15, 3.9, 0.12), E["SILVER"], axes=(lw, la), k=0.05, mat="metal")  # silver edge
    sc.ellipsoid(lc - la * 0.25, (0.98, 3.65, 0.16), E["STEEL"], axes=(lw, la), k=0.05, mat="metal")
    sc.capsule(lc + la * 2.6, lc + la * 5.2, 0.2, 0.03, E["SILVER"], k=0.25, mat="metal")         # drawn-out tip
    sc.chain([b - d * 2.4 + e * 0.5, b + d * 1.0 + e * 1.3, b + d * 3.6 + e * 0.9],
             [0.1, 0.09, 0.05], E["SILVER_DK"], k=0.04, mat="metal")                                  # midrib
    # back fluke: a slim upswept leaf
    sc.chain([b - d * 1.4 - e * 0.4, b - d * 0.8 - e * 1.4, b + d * 0.3 - e * 2.0], [0.22, 0.17, 0.05],
             E["SILVER"], k=0.05, mat="metal")
    # finial: a leaf bud
    sc.ellipsoid(b + d * 0.9, (0.3, 0.3, 0.7), E["SILVER"], axes=(e, d), k=0.08, mat="metal")
    for j in range(3):
        o = unit(d * 0.5 + (e * np.cos(j * 2.09 + 0.5) + n * np.sin(j * 2.09 + 0.5)) * 0.8)
        dr.leaf(sc, b + d * 0.4, o, np.cross(o, d), 0.75, E["IVORY"])
    ea.crescent(sc, b - d * 1.6 + n * 0.55, n, up=d, size=0.5, colour=E["GOLD"], probe=False)
    # a pale pennon knotted below the socket
    p = b - d * 4.6
    for i, t in enumerate(np.linspace(0, 1, 5)):
        c = p - e * (0.5 + 2.4 * t) - d * (0.9 * t) - Z * (0.6 * t)
        sc.box(c, (0.36, 0.9 - 0.25 * t, 0.06), 0.03, E["NIGHT"], axes=(e, d), k=0.1, noise=(0.03, 4, 0))


def elf_halberd(sc):
    """Elven halberdier set against a charge: sunk into a long low lunge, the butt of her voulge grounded behind
    her right heel, rear fist low by the hip and lead fist out on the haft, the leaf blade angled up at a rider's
    chest; helm on, cloak swept back, eyes down the haft."""
    E = ea.E
    seed = 135
    drop = 4.4
    legs = stance(drop, 0.95, (((-2.2, 5.0, 4.1), (-0.6, -1, 0.1), (-0.5, -0.85, 0)),
                               ((2.6, -4.6, 4.1), (0.4, -1, 0.3), (0.3, -0.95, 0))), female=True)
    f = ea.elf(sc, seed, legs, drop=drop, lean=0.42, twist=-0.5, head_turn=0.35, head_tilt=-0.05, female=True,
               build="slim", hem=7.0)
    B = np.array([-5.0, 7.0, GROUND + 0.6])                # the butt, grounded behind her right heel
    h = unit(np.array([0.14, -0.77, 0.64]))                 # about 40 degrees: a rider's chest height out front
    gR = B + h * ((12.2 - B[2]) / h[2])
    gL = gR + h * 4.6
    take(f, gR, gL, poleR=(-1, 0.6, -0.3), poleL=(1, -0.2, -1), flipR=False, flipL=False)
    a, b = B, gL + h * 13.0
    ea.finish(sc, f, seed, plume=E["IVORY"], cloak_="short")
    leaf_voulge(sc, a, b, unit(Z - h * np.dot(Z, h)))
    print(f"  elf voulge butt {np.round(a, 1)}, head {np.round(b, 1)}, angle {np.degrees(np.arcsin(h[2])):.0f}")
    return f


# ---------------------------------------------------------------- elves: beaked hammer, top of the swing
def beak_hammer(sc, a, top, face):
    """Slender elven war hammer: a pale wood haft with silver langets and grip rings, a small faceted silver head,
    its face toward `face`, a long down-curved beak behind, a short top spike."""
    E = ea.E
    d = unit(top - a)
    Ls = np.linalg.norm(top - a)
    face = unit(face - d * np.dot(face, d))
    w = np.cross(d, face)
    sc.capsule(a, top + d * 0.6, 0.42, 0.38, E["WOOD"], k=0.03, noise=(0.012, 9, 1))
    sc.sphere(a - d * 0.15, 0.6, E["SILVER"], k=0.08, mat="metal")                                   # pommel
    sc.octa(a - d * 0.7, 0.32, 1.6, E["SILVER"], k=0.03)
    wraps(sc, a, d, 0.6, 3.6, 0.44, E["LEATHER"], step=0.17, tube=0.08)
    for t in (0.5, 3.7):
        sc.torus(a + d * t, d, 0.46, 0.1, colour=E["SILVER"], k=0.02, mat="metal")
    for s_ in (-1, 1):
        sc.box(top - d * 2.6 + w * s_ * 0.4, (0.05, 2.4, 0.22), 0.04, E["SILVER"], axes=(w, d), k=0.03, mat="metal")
    c = top
    sc.box(c, (0.62, 0.62, 0.85), 0.12, E["SILVER"], axes=(w, d), k=0.05, mat="metal")               # socket block
    sc.capsule(c, c + face * 1.8, 0.62, 0.7, E["SILVER"], k=0.05, mat="metal")                       # hammer neck
    sc.cylinder(c + face * 1.95, face, 0.78, 0.2, 0.08, E["STEEL"], k=0.04, mat="metal")             # the face
    for i in range(4):  # crenellated face teeth
        o = d * np.cos(i * 1.57 + 0.78) + w * np.sin(i * 1.57 + 0.78)
        sc.sphere(c + face * 2.15 + o * 0.42, 0.18, E["STEEL"], k=0.03)
    beak = [c - face * 0.3, c - face * 1.6 + d * 0.15, c - face * 2.9 - d * 0.3, c - face * 3.9 - d * 1.1]
    sc.chain(beak, [0.5, 0.38, 0.24, 0.06], E["SILVER"], k=0.06, mat="metal")
    sc.chain([p + d * 0.25 for p in beak[:3]], [0.1, 0.09, 0.06], E["SILVER_DK"], k=0.03)            # spine line
    sc.capsule(c + d * 0.6, c + d * 2.0, 0.3, 0.04, E["SILVER"], k=0.04, mat="metal")                # top spike
    for s_ in (-1, 1):
        ea.crescent(sc, c + w * s_ * 0.66, w * s_, up=d, size=0.38, colour=E["GOLD"], probe=False)


def elf_hammer(sc):
    """Elven hammer-knight at the top of her swing: weight rocked back onto the coiled right leg, torso wound right
    round, both hands high by her right shoulder with the slender beaked hammer cocked up behind her head, chin
    tucked, eyes on the foe over her left shoulder; the left foot already turning to step in."""
    E = ea.E
    seed = 136
    drop = 1.6
    legs = stance(drop, 0.95, (((-2.8, 2.4, 4.1), (-0.7, -1, 0.1), (-0.6, -0.8, 0)),
                               ((2.6, -3.2, 4.1), (0.4, -1, 0.2), (0.6, -0.8, 0))), female=True)
    f = ea.elf(sc, seed, legs, drop=drop, lean=0.04, twist=-0.8, head_turn=0.85, head_tilt=0.1, female=True,
               build="slim", hem=7.0)
    gR = f.J["shoulderR"] + rot(f, (0.1, -1.0, 2.7))
    h0 = unit(rot(f, (-0.5, 0.62, 0.6)))
    gL = gR - h0 * 2.0
    take(f, gR, gL, poleR=(-1, -0.2, -0.6), poleL=(1, -0.4, -1), flipR=False, flipL=False)  # right fist on top
    a, top = gL - h0 * 1.3, gR + h0 * 9.0
    ea.finish(sc, f, seed, head="bare", cloak_="short", plume=None)
    beak_hammer(sc, a, top, unit(rot(f, (0.3, -1.0, 0.8))))
    print(f"  elf hammer head {np.round(top, 1)}")
    return f


# ---------------------------------------------------------------- kobolds: the bare round face of kobold_crossbow
KHR = 1.55  # the round kobold head's scale about the neck (as kobold_crossbow)
SKIN_BLUE, SKIN_GREEN = "#5a7a9a", "#6a8a3a"  # kobold_crossbow's slate blue, and its green sibling


def round_head(sc, f):
    """The bare round-faced kobold head of kobold_crossbow (horde.kobold_head, soft): two horn nubs, huge
    amber-ringed eyes, a wide toothy grin, on a slim neck. No cap."""
    with sc.scaled(KHR, pivot=f.J["neck"]):
        sc.capsule(f.J["neck"] + rot(f, (0, 0.1, -0.5)), f.hp(0, 0.1, -1.2), 0.5, 0.45, f._skin, k=0.2)  # neck
        F = kobold_head(sc, f, f._skin, soft=True, blood=False)
    return F


def kb_finish(sc, f):
    f.J["head"] = f.J["neck"] + KHR * (f.J["head"] - f.J["neck"])
    scale_joints(f, kb.KS)
    return f


# ---------------------------------------------------------------- kobolds: a halberd three times his height, set
def kobold_bill(sc, a, b, edge, K):
    """Warren halberd far too big for its owner: a pit-prop pole spliced from two lengths with rope, iron-shod at
    the butt; the head an old pick-head and a shovel blade riveted together into an axe, a hooked spike, a rag
    pennant and the dragon eye scratched on the blade."""
    d, e, n = frame2(b - a, edge)
    Ls = np.linalg.norm(b - a)
    sc.capsule(a, b, 0.78, 0.66, K["WOOD"], k=0.04, noise=(0.025, 7, 1))
    sc.capsule(a - d * 0.3, a + d * 1.6, 0.9, 0.84, K["IRON"], k=0.04)
    sc.sphere(a - d * 0.25, 0.82, K["IRON_DK"], k=0.2)
    m = a + d * Ls * 0.5
    sc.capsule(m - d * 2.6, m + d * 2.6, 0.82, None, K["WOOD_DK"], k=0.05)
    for t in np.arange(-2.3, 2.5, 0.36):
        sc.torus(m + d * t, d, 0.86, 0.12, colour=K["ROPE"], k=0.03)
    # socket and the shovel-blade axe
    sc.capsule(b - d * 3.4, b + d * 0.4, 0.9, 0.86, K["IRON_DK"], k=0.04)
    for t in (-3.1, -1.6, 0.1):
        sc.torus(b + d * t, d, 0.92, 0.14, colour=K["IRON"], k=0.03)
    bc = b + e * 2.8 - d * 1.4
    sc.box(bc, (2.2, 2.6, 0.22), 0.5, K["IRON"], axes=(e, d), k=0.08, noise=(0.03, 5, 0), mat="metal")
    sc.ellipsoid(bc + e * 2.0, (0.5, 2.9, 0.18), K["IRON_LT"], axes=(e, d), k=0.15, mat="metal")         # ground edge
    for t in (-1.6, 0.0, 1.6):
        sc.sphere(bc - e * 1.6 + d * t + n * 0.24, 0.16, K["BRASS"], k=0.02)
    kb.claw_marks(sc, bc + e * 0.4 + n * 0.25, n, up=d, s=0.9)
    kb.dragon_eye(sc, bc + e * 0.6 - d * 0.6 + n * 0.25, n, up=d, s=1.0)
    # the pick-head hook behind and the spike
    sc.chain([b - d * 1.2 - e * 0.8, b - d * 1.0 - e * 2.4, b - d * 1.8 - e * 3.6], [0.48, 0.36, 0.08], K["IRON"],
             k=0.06, mat="metal")
    sc.capsule(b + d * 0.3, b + d * 4.6, 0.58, 0.06, K["IRON"], k=0.05, mat="metal")
    # rag pennant
    p = b - d * 4.2
    for i, t in enumerate(np.linspace(0, 1, 5)):
        c = p - e * (0.7 + 2.6 * t) - Z * (0.9 * t)
        sc.box(c, (0.45, 1.0 - 0.3 * t, 0.08), 0.04, K["RAG"], axes=(e, d), k=0.1, noise=(0.04, 4, 0))
    sc.torus(p, d, 0.92, 0.14, colour=K["ROPE"], k=0.03)


def kobold_halberd(sc):
    """A kobold set to receive a charge with a halberd three times its height: crouched low behind it, the iron-shod
    butt grounded by its back heel, both claws clamped round the haft at chest height, the great shovel-axe blade
    swaying high overhead; leaning away from it, eyes wide, tail braced on the ground."""
    K = kb.K
    seed = 137
    kb.kb_base(sc, seed, timber=False)
    drop = 3.0
    with sc.scaled(kb.KS):
        legs = stance(drop, 1.05, (((-2.0, 3.6, 4.1), (-0.6, -1, 0.1), (-0.4, -0.9, 0)),
                                   ((2.4, -3.0, 4.1), (0.4, -1, 0.3), (0.3, -1, 0))))
        f = kb.kobold(sc, seed, legs, drop=drop, lean=0.12, twist=-0.4, turn=0.3, tilt=-0.25, build="slim",
                      skin=SKIN_BLUE,
                      kit=dict(pouches=3, rope=False), tail_dir=(-0.3, 1, -0.9))
        B = np.array([-5.6, 6.5, 3.4])                    # the butt grounded behind the right heel
        d = unit(np.array([0.15, -0.62, 0.77]))           # about 50 degrees up at a charging rider
        gR = B + d * ((15.4 - B[2]) / d[2])
        gL = gR + d * 3.0
        grip(f, R, gR, d, flip=False, pole=(-1, 0.2, -0.6))
        grip(f, L, gL, d, flip=False, pole=(1, -0.3, -0.8))
        top = gR + d * 30.0
        kb.uniform(sc, f)
        kobold_bill(sc, B, top, unit(Z - d * np.dot(Z, d)) * -0.2 + rot(f, (0, -1, 0)), K)
        round_head(sc, f)
        print(f"  kobold halberd: angle {np.degrees(np.arcsin(d[2])):.0f}, top {np.round(top * kb.KS, 1)} mm, "
              f"length {np.linalg.norm(top - B) * kb.KS:.1f} mm")
    return kb_finish(sc, f)


# ---------------------------------------------------------------- kobolds: the sledge at the top of the swing
def kobold_sledge(sc, a, top, face, K):
    """A mine sledge far too heavy for a kobold: an iron-shod pole, the head a great iron drum with a brass band,
    rivets, a rope wrapped grip."""
    d = unit(top - a)
    face = unit(face - d * np.dot(face, d))
    w = np.cross(d, face)
    sc.capsule(a, top + d * 0.8, 0.72, 0.7, K["WOOD"], k=0.04, noise=(0.025, 7, 1))
    sc.sphere(a - d * 0.2, 0.85, K["IRON_DK"], k=0.15)
    wraps(sc, a, d, 0.5, 4.5, 0.75, K["ROPE"], step=0.22, tube=0.13)
    c = top + d * 0.3
    sc.cylinder(c, face, 2.3, 3.4, 0.5, K["IRON"], k=0.06, noise=(0.03, 5, 0))
    for s_ in (-1, 1):
        sc.cylinder(c + face * s_ * 3.3, face, 2.45, 0.3, 0.15, K["IRON_DK"], k=0.04)
        for i in range(8):
            o = d * np.cos(i * 0.785) + w * np.sin(i * 0.785)
            sc.sphere(c + face * s_ * 3.3 + o * 1.95 + face * s_ * 0.3, 0.17, K["IRON_LT"], k=0.02)
    sc.torus(c, face, 2.32, 0.22, colour=K["BRASS"], k=0.04)
    kb.claw_marks(sc, c + w * 2.3, w, up=face, s=1.2)
    for s_ in (-1, 1):
        sc.box(top - d * 1.6 + w * s_ * 0.7, (0.1, 1.6, 0.4), 0.05, K["IRON"], axes=(w, d), k=0.04)


def kobold_hammer(sc):
    """A kobold at the top of a swing with a sledge as big as itself, and the weight of it is winning: both claws
    up by its right ear, the great iron drum of a head high up behind its shoulder, the kobold tipping over
    backwards on one foot, the other kicked up off the ground, tail jammed down behind as a prop."""
    K = kb.K
    seed = 138
    kb.kb_base(sc, seed, timber=False)
    drop = 0.5
    with sc.scaled(kb.KS):
        legs = stance(drop, 1.0, (((-2.0, 1.6, 4.1), (-0.4, -1, 0.3), (-0.2, -0.85, 0.45)),
                                  ((2.0, -3.6, 8.4), (0.3, -1, 0.6), (0.1, -0.5, 0.8))))
        f = kb.kobold(sc, seed, legs, drop=drop, lean=-0.42, twist=0.15, turn=-0.1, tilt=-0.4, build="slim",
                      skin=SKIN_GREEN,
                      lifted=L, kit=dict(pouches=2, rope=False), tail_dir=(0.15, 1, -0.75))
        h = unit(rot(f, (-0.6, 0.62, 0.55)))              # up the haft: back over the right shoulder
        gR = f.J["shoulderR"] + rot(f, (-0.9, 0.4, 3.6))  # the right claw up beside the ear
        gL = gR - h * 1.3                                  # the left just below it at the end of the haft
        grip(f, R, gR, h, flip=False, pole=(-1, 0.2, -0.4))
        grip(f, L, gL, h, flip=False, pole=(1, -0.4, -0.6))
        a, top = gL - h * 1.4, gR + h * 7.5
        kb.uniform(sc, f)
        kobold_sledge(sc, a, top, unit(rot(f, (0.3, -1, 0.6))), K)
        round_head(sc, f)
        print(f"  kobold sledge head {np.round(top * kb.KS, 1)} mm")
    return kb_finish(sc, f)


# ---------------------------------------------------------------- skeletons: town-watch halberd, hooking
def watch_halberd(sc, a, b, edge, C, rust, rust_dk, spike=4.6):
    """An old town-watch halberd from butt a to head b: a worn ash pole with a fringe of rotten tassel, nailed
    langets, a broad axe blade with a scalloped back edge and a pierced quatrefoil, a curved back hook and a long
    top spike, all brown with rust."""
    d, e, n = frame2(b - a, edge)
    Ls = np.linalg.norm(b - a)
    sc.capsule(a, b, 0.42, 0.4, C["WOOD"], k=0.04, noise=(0.025, 7, 1))
    sc.capsule(a - d * 0.1, a + d * 1.1, 0.48, 0.44, rust_dk, k=0.04)
    for s_ in (-1, 1):
        sc.box(b - d * 3.0 + n * s_ * 0.38, (0.22, 3.0, 0.05), 0.04, rust, axes=(e, d), k=0.03)
        for t in (-5.0, -3.6, -2.2):
            sc.sphere(b + d * t + n * s_ * 0.44, 0.1, rust_dk, k=0.02)
    for i in range(7):  # the rotted tassel below the head
        o = unit(e * np.cos(i * 0.9) + n * np.sin(i * 0.9))
        p = b - d * 5.8 + o * 0.4
        sc.capsule(p, p - Z * 1.6 + o * 0.2, 0.09, 0.06, C["CRIMSON"], k=0.04)
    sc.torus(b - d * 5.8, d, 0.46, 0.13, colour=C["CRIMSON"], k=0.03)
    sc.capsule(b - d * 1.2, b + d * 0.2, 0.5, 0.46, rust, k=0.04)
    # axe blade
    bc = b + e * 1.9 - d * 0.5
    sc.box(bc, (1.5, 1.4, 0.15), 0.1, rust, axes=(e, d), k=0.05, noise=(0.03, 6, 0), mat="metal")
    sc.ellipsoid(bc + e * 1.25, (0.55, 2.3, 0.15), rust, axes=(e, d), k=0.12, mat="metal")
    sc.ellipsoid(bc + e * 1.65, (0.2, 2.1, 0.09), C["MAIL"], axes=(e, d), k=0.06, mat="metal")         # worn edge
    for t in (-0.85, 0.85):
        sc.sphere(bc - e * 1.3 + d * t, 0.45, None, op="s", k=0.04)                                     # scallops
    for o in ((0.35, 0), (-0.35, 0), (0, 0.35), (0, -0.35)):
        sc.sphere(bc + e * (0.2 + o[0]) + d * o[1], 0.2, None, op="s", k=0.02)                          # quatrefoil
    # back hook, curved down toward the butt
    sc.chain([b - d * 0.2 - e * 0.4, b - d * 0.3 - e * 1.6, b - d * 0.9 - e * 2.5, b - d * 1.8 - e * 2.7],
             [0.32, 0.26, 0.18, 0.06], rust, k=0.05, mat="metal")
    # top spike
    sc.capsule(b + d * 0.1, b + d * spike, 0.3, 0.04, rust, k=0.04, mat="metal")
    sc.ellipsoid(b + d * 0.5, (0.42, 0.42, 0.3), rust_dk, axes=(e, d), k=0.08)


def grave_cross(sc, c, along, col, col_dk):
    """A toppled iron grave cross lying on the ground (the halberd's hook is caught under its arm)."""
    c = np.asarray(c, float)
    al = unit(np.array([along[0], along[1], 0.0]))
    s = np.cross(Z, al)
    z = GROUND + 0.28
    p = c.copy()
    p[2] = z
    sc.box(p, (0.28, 3.4, 0.28), 0.06, col, axes=(s, al), k=0.04, mat="metal")
    sc.box(p + al * 1.4, (1.8, 0.28, 0.28), 0.06, col, axes=(s, al), k=0.04, mat="metal")
    for q in (p + al * 3.4, p + al * 1.4 + s * 1.8, p + al * 1.4 - s * 1.8):
        sc.sphere(q, 0.45, col, k=0.08)
        sc.torus(q, Z, 0.5, 0.08, colour=col_dk, k=0.03)
    sc.torus(p + al * 1.4 + Z * 0.05, Z, 0.75, 0.12, colour=col, k=0.04)
    sc.ellipsoid(p - al * 3.5 - Z * 0.1, (0.9, 0.8, 0.45), "#4e463a", k=0.2, noise=(0.05, 6, 0))     # clod at the foot
    return p + al * 1.4 + s * 1.9


def skel_halberd(sc):
    """A dead town watchman still on his rounds, hooking a toppled iron grave cross back toward him: leaning back
    with his weight on the rear leg, arms out straight, both bony hands hauling on his old halberd, its back hook
    caught under the cross's arm. A moth-eaten watch coat with a short cape, a lantern at his belt and a
    battered broad hat."""
    import skelhost as sh
    from skeletons import cloak, rag_belt, OLD_BONE, RUST, RUST_DK
    C = sh.C
    seed = 139
    drop = 2.4
    legs = stance(drop, 0.92, (((-2.2, 4.8, 4.1), (-0.4, -1, 0.1), (-0.3, -1, 0)),
                               ((2.0, -2.8, 4.1), (0.3, -1, 0.3), (0.2, -1, 0))))
    f, H = sh.dead(sc, seed, legs, rocks=[(6.2, 5.6, 1.1, 0.9, 0.5)], drop=drop, lean=-0.2, twist=-0.45,
                   head_turn=0.4, head_tilt=-0.3, roll=0.1)
    hook_pt = grave_cross(sc, np.array([1.2, -6.6, 0]), (0.4, -1), RUST, RUST_DK)
    gR = f.J["shoulderR"] + rot(f, (1.8, -3.6, -4.6))
    T = hook_pt + Z * 0.55
    b = T + Z * 2.3
    for _ in range(3):  # put the inside of the back hook (2.3 below the haft, 0.6 back) on the cross's arm
        d = unit(b - gR)
        e = unit(Z - d * np.dot(Z, d))
        b = T + e * 2.3 + d * 0.6
    d = unit(b - gR)
    gL = gR + d * 2.6
    take(f, gR, gL, poleR=(-1, 0.6, 0.2), poleL=(1, 0.2, -0.6), flipR=False, flipL=False)
    print(f"  skel halberd head {np.round(b, 1)}, cross hook point {np.round(hook_pt, 1)}")
    a = gR - d * 4.0
    spike = min(4.6, (b[2] - GROUND - 0.25) / max(-d[2], 0.05))  # the top spike stops at the ground
    watch_halberd(sc, a, b, unit(Z - d * np.dot(Z, d)), C, RUST, RUST_DK, spike=spike)
    cloak(sc, f, C["NAVY"], z0=8.5, r0=3.7, seed=seed, tatters=6)
    sh.mantle(sc, f, C["NAVY"], thick=0.3, noise=(0.04, 6, 0))
    rag_belt(sc, f, C["LEATHER_DK"], front=(), back=(0.4,), seed=seed, knot=False)
    sh.sleeves(f, C["NAVY"], to=0.8, thick=0.3, flare=0.12, cuff=C["CRIMSON"])
    sh.boots(sc, f, C["LEATHER_DK"], top=0.7)
    sh.wide_hat(sc, H, C["BLACK"], brim=2.5, band=C["CRIMSON"], cock=0.3, holes=1)
    lp = sc.surface(f.t(2.4, -6.0, 16.6), rot(f, (0, 1, 0)), reach=8)  # a dark iron watch lantern on the belt
    lp = (f.t(2.4, -1.4, 16.6) if lp is None else lp + rot(f, (0, 0.25, 0)))
    sc.capsule(lp, lp - Z * 0.9, 0.08, None, C["IRON"], k=0.03)
    sc.box(lp - Z * 1.8, (0.55, 0.55, 0.8), 0.1, C["IRON"], k=0.05)
    sc.box(lp - Z * 1.8, (0.45, 0.6, 0.6), 0.05, C["GLASS"], k=0.03)
    sc.cylinder(lp - Z * 0.95, Z, 0.45, 0.15, 0.05, C["IRON"], k=0.04)
    return f


# ---------------------------------------------------------------- skeletons: quarryman's maul into a boulder
def quarry_maul(sc, a, top, face, C, iron):
    """A quarryman's stone maul: a long worn hickory handle with a swelled knob, the head a long double-faced iron
    block, its faces mushroomed from years of striking."""
    d = unit(top - a)
    face = unit(face - d * np.dot(face, d))
    w = np.cross(d, face)
    sc.capsule(a, top + d * 0.6, 0.5, 0.44, C["WOOD"], k=0.04, noise=(0.025, 7, 1))
    sc.ellipsoid(a + d * 0.3, (0.62, 0.62, 0.8), C["WOOD"], axes=(w, d), k=0.15)                     # knob
    c = top + d * 0.2
    sc.box(c, (0.95, 0.95, 2.6), 0.2, iron, axes=(w, d), k=0.06, noise=(0.03, 6, 0), mat="metal")
    for s_ in (-1, 1):
        sc.cylinder(c + face * s_ * 2.55, face, 1.18, 0.16, 0.12, iron, k=0.06, noise=(0.04, 8, 0))  # mushroomed
    sc.box(c + face * 0.0 + d * 0.98, (0.3, 0.6, 0.05), 0.03, C["WOOD"], axes=(w, face), k=0.03)     # wedge


def skel_hammer(sc):
    """A dead quarryman still breaking stone: feet planted wide, bent forward over the blow, his long maul brought
    down two-handed into a boulder that has split in two under it. Rolled shirt sleeves, a stiff leather apron, a
    kerchief knotted round the neck and a flat cap."""
    import skelhost as sh
    from skeletons import rag_belt, RUST, RUST_DK
    from butchers import apron
    C = sh.C
    seed = 140
    drop = 2.6
    legs = stance(drop, 1.0, (((-3.4, 2.4, 4.1), (-1, -0.6, 0.1), (-0.5, -0.85, 0)),
                              ((3.2, -1.0, 4.1), (1, -0.5, 0.1), (0.5, -0.85, 0))))
    f, H = sh.dead(sc, seed, legs, rocks=[], drop=drop, lean=0.55, twist=-0.32, head_turn=0.25, head_tilt=0.15)
    rng = np.random.default_rng(seed)
    gR = f.J["shoulderR"] + rot(f, (3.5, -2.3, -5.6))
    strike = np.array([-1.6, -6.2, GROUND + 2.3])
    d, head, face = smash(gR, strike, 2.7)
    r_b = (strike[2] + 0.3 - GROUND) / 1.05
    split_boulder(sc, strike, r_b, "#7a7466", "#2a2622", (0.2, 1), rng)
    rubble(sc, strike, rng, "#7a7466", "#625e54", n=7, spread=r_b + 1.0, size=0.8)
    gL = gR + d * 1.2
    take(f, gR, gL, poleR=(-1, 0.5, -0.3), poleL=(1, 0.3, -0.5), flipR=False, flipL=False)
    apron(sc, f, C["LEATHER"], strap=C["LEATHER_DK"], hem=10.5, r0=3.0, r1=2.0, squash=1.2, bib_out=1.85, bib_w=1.5,
          noise=(0.05, 5, 0), turn=0.5, belt=False, tilt=True)
    rag_belt(sc, f, C["LEATHER_DK"], front=(), back=(0.4,), seed=seed, knot=False)
    sh.sleeves(f, C["GREY"], to=0.42, thick=0.12, flare=0.0, cuff=C["SHROUD_DK"])
    sh.boots(sc, f, C["LEATHER_DK"], top=0.55)
    nk = f.J["neck"]  # a kerchief knotted round the neck bones, the ends hanging in front
    up = unit(f.J["head"] - nk)
    fw = rot(f, (0, -1, 0))
    sc.ellipsoid(nk - up * 0.2, (0.95, 0.9, 0.42), C["OCHRE"], axes=(unit(np.cross(up, fw)), fw), k=0.1,
                 noise=(0.04, 7, 0))
    kn = nk - up * 0.35 + fw * 0.85
    sc.sphere(kn, 0.36, C["OCHRE"], k=0.08)
    for s_ in (-1, 1):
        sc.capsule(kn, kn - Z * 1.3 + fw * 0.3 + unit(np.cross(up, fw)) * 0.35 * s_, 0.22, 0.12, C["OCHRE"], k=0.06)
    sh.flat_cap(sc, H, C["BROWN"])
    quarry_maul(sc, gR - d * 1.5, head - d * 0.2, face, C, C["IRON"])
    print(f"  skel maul head {np.round(head, 1)}, strike {np.round(strike, 1)}, boulder r {r_b:.1f}")
    return f


POLEARMS_B = {"fmr_halberd": fmr_halberd, "fmr_hammer": fmr_hammer, "orc_halberd": orc_halberd,
              "orc_hammer": orc_hammer, "elf_halberd": elf_halberd, "elf_hammer": elf_hammer,
              "kobold_halberd": kobold_halberd, "kobold_hammer": kobold_hammer, "skel_halberd": skel_halberd,
              "skel_hammer": skel_hammer}
