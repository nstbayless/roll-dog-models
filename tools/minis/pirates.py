"""Pirates: golden-age-of-sail sea robbers (late 17th / early 18th century), grounded and historical rather than
theme-park. Weathered, salt-stained, patched and mismatched slop clothing (wide short breeches, linen shirts, short
wool jackets, neckerchiefs, knitted caps or battered tricorns, sashes), bare feet or worn shoes, and the tools of
the sea: cutlasses, boarding axes, flintlock pistols, rope. Crews were mixed, so skin tones vary across the set.
No skull-and-crossbones on everything, no stacked eyepatch-and-hook clichés, no comic proportions.

Shared kit (reused by the rest of the roster):
  deck_base       round base laid with weathered deck planks, tarred seams and treenails
  rope_coil       a coiled hawser (figure part: it stands proud of the deck)
  bare_foot       a bare foot planted on any floor height, with toes (for a foot raised onto something)
  slops           wide, short sailor's breeches ending just below the knee
  sash            a wrapped cloth sash with a knot and hanging tails
  short_jacket    a short wool sea jacket hanging open over the shirt (body), jacket_sleeves (after the arms)
  neckerchief     a kerchief knotted round the neck
  knit_cap        a knitted sailor's cap with a rolled brim, slouched back
  tricorn         a battered three-cornered hat
  cutlass         broad, short, slightly curved blade with a dished iron shell guard and knuckle bow
  flintlock       a sea-service pistol (wooden stock, iron lock and barrel, a belt hook)
  boarding_axe    a short axe with a spike on the back and iron langets down the haft

pirate_deckhand: a deckhand in a boarding action, stepping up onto a coiled hawser with his bare foot, leaning in,
cutlass cocked high over his shoulder for a downward cut, the off hand thrust out ahead to fend; a pistol through
his sash and a boarding axe hung at his back.
Read NOTES.md first."""
import numpy as np

from body import Figure, R, L, sgn
from scene import unit, perp_frame, shade, hexrgb
from characters2 import mantle, skirt, ribbon
from butchers import cleaver, apron
from correspondents import torso_axes
from marines import rot, grip_on
from squad import place_hand
from quarterstaffs import stance, take

# ---------------------------------------------------------------- shared palette (props and deck)
STEEL, STEEL_LT, IRON, PEWTER = "#80848a", "#b2b6ba", "#45423e", "#8c8a84"
WOOD, WOOD_DK = "#6a4a30", "#3e2a1c"
HEMP = "#9c8660"
PLANK, PLANK_DK, TAR, RIM, NAIL = "#7d6750", "#6a5642", "#1f1b17", "#2a2622", "#3b3731"
# Garment paint: layered cloth must change colour on a crisp line where the top layer ends. Soft sharpness
# (0.75-0.9) blends neighbouring colours over ~0.1 mm and lets the layer underneath feather through the edge.
GARMENT_SHARP = 0.97
EDGE_K = 0.2  # smooth-union k at garment opening edges: low, so the edge is a step rather than a fillet
LAYER_STEP = 0.2  # minimum step from a garment layer out to the one over it
EDGE_SPACING = 0.12  # paint-sample spacing on garment pieces whose edges show
SASH_CLEAR = 0.12  # how far the sash wraps stand off the cloth under them
SCLERA = "#e6ddcd"  # the eye white body.py paints


def soft_eyes(sc, f, white=0.62):
    """Call right after f.head(). body.py paints a near-white sclera either side of an iris in f.eye; on dark skin
    the iris vanishes into the skin and the whites read as glowing slits. This widens the iris over the inner
    sclera points and tones the outer whites down toward the skin (`white`: how much of the white is kept)."""
    sk = np.array(hexrgb(f.skin if hasattr(f, "skin") else "#000000"))
    wh = np.array(hexrgb(SCLERA))
    tone = "#%02x%02x%02x" % tuple(int(round(255 * v)) for v in (wh * white + sk * (1 - white)))
    ex = unit(f.hp(1, 0, 0) - f.hp(0, 0, 0))
    for i, e in enumerate(sc.extra):
        if e[3] != SCLERA:
            continue
        p = np.array(e[:3])
        for s in (-1, 1):
            c = f.hp(s * 0.52, -1.62, 0.0)
            if np.linalg.norm(p - c) < 0.6:
                dx = abs((p - c).dot(ex))
                sc.extra[i] = (*e[:3], f.eye if dx < 0.18 else tone, *e[4:])
                break


def materials(sc):
    sc.material("metal", STEEL, STEEL_LT, IRON, PEWTER)
    sc.material("satin", WOOD, WOOD_DK, PLANK, PLANK_DK)
    sc.material("matte", HEMP, TAR, RIM, NAIL)


# ---------------------------------------------------------------- base and dressing
def deck_base(sc, seed=0, radius=10.5, thick=1.6, width=2.05, angle=0.0):
    """Round base laid with deck planks (running along `angle` from the figure's forward axis): tarred seams,
    staggered butt joints, treenails at the board ends, a little warp and wear on each board."""
    rng = np.random.default_rng(seed)
    sc.floor, sc.base_top = 3.0 - thick, 3.0
    sc.clip_z = sc.floor
    along = np.array([np.sin(angle), np.cos(angle), 0.0])
    across = np.array([along[1], -along[0], 0.0])
    with sc.part("base"):
        sc.cylinder((0, 0, 3.0 - thick / 2), (0, 0, 1), radius, thick / 2, 0.35, RIM, sharp=1.0, k=0.1)
        sc.cylinder((0, 0, 2.9), (0, 0, 1), radius - 0.25, 0.1, 0.05, TAR, sharp=1.0, k=0.05)
        hw = width / 2 - 0.07
        for xc in np.arange(-radius + width / 2 + 0.3, radius, width):
            lim = radius - 0.35
            if abs(xc) + hw >= lim:
                continue
            half = np.sqrt(lim ** 2 - (abs(xc) + hw) ** 2)
            j = rng.uniform(-half * 0.5, half * 0.5)  # staggered butt joint
            for y0, y1 in ((-half, j - 0.06), (j + 0.06, half)):
                if y1 - y0 < 0.8:
                    continue
                c = across * xc + along * (y0 + y1) / 2 + np.array([0, 0, 3.02 + rng.uniform(-0.03, 0.03)])
                tilt = rng.uniform(-0.025, 0.025)
                col = PLANK if rng.uniform() < 0.7 else PLANK_DK
                sc.box(c, (hw, (y1 - y0) / 2, 0.2), 0.07, col, axes=(across + np.array([0, 0, tilt]), along),
                       sharp=1.0, k=0.02, noise=(0.012, 4, 1))
                for e in (y0 + 0.4, y1 - 0.4):  # a treenail at each board end
                    sc.sphere(across * xc + along * e + np.array([0, 0, 3.17]), 0.1, NAIL, k=0.02, sharp=1.0)


def rope_coil(sc, c, R_=2.1, layers=3, r=0.3, colour=HEMP, tail=None):
    """A coiled hawser lying on the deck at c (on the base top): stacked layers of turns, each layer a little
    narrower, and an optional loose end trailing off to `tail`. Returns the coil's top height."""
    c = np.asarray(c, float)
    z = c[2] + r * 0.9
    for i in range(layers):
        Ro = R_ - 0.12 * i
        for Rr in np.arange(Ro, r * 1.4, -2 * r * 0.95):
            sc.torus((c[0], c[1], z), (0, 0, 1), Rr, r, colour=colour, sharp=0.95, k=0.06, noise=(0.03, 11, 0))
        sc.cylinder((c[0], c[1], z), (0, 0, 1), Ro - 0.25, r * 0.75, 0.1, colour, k=0.06)  # solid core
        z += 2 * r * 0.88
    if tail is not None:
        t = np.array([tail[0], tail[1], c[2] + r * 0.85])
        d = unit(np.array([t[0] - c[0], t[1] - c[1], 0.0]))
        s = c + d * R_ + np.array([0, 0, r * 0.9])
        mid = (s + t) / 2 + np.cross(d, (0, 0, 1)) * 0.8
        sc.chain([s, mid, t], [r, r, r], colour, k=0.1, sharp=0.95, noise=(0.03, 11, 0))
    return z - 2 * r * 0.88 + r


def bare_foot(f, side, colour, floor=3.0, scale=1.0):
    """A bare foot planted at J["ankle"+side] on a floor at height `floor` (Figure.foot assumes the base top), with
    five toes. Pass grounded=False to f.leg for a foot raised onto something, then call this."""
    sc = f.sc
    scale *= 1.12
    an, ft = f.J["ankle" + side], f.J["foot" + side]
    fh = unit(ft - [0, 0, ft[2]])
    g = an[2] - floor
    c = an + fh * 0.75 * scale - [0, 0, g - 0.5 * scale]
    u = np.cross(fh, [0, 0, 1])
    sc.ellipsoid(c, (0.62 * scale, 1.35 * scale, 0.5 * scale), colour, axes=(u, fh), sharp=0.85, k=0.3)
    sc.sphere(an - fh * 0.25 - [0, 0, g - 0.55 * scale], 0.55 * scale, colour, sharp=0.85, k=0.3)
    sc.capsule(an, an - [0, 0, g - 0.6 * scale], 0.5, 0.55 * scale, colour, sharp=0.85, k=0.3)  # instep to ankle
    med = -u if side == R else u  # toward the big toe
    for i, (o, rr, fw_) in enumerate(((0.38, 0.2, 1.22), (0.14, 0.15, 1.24), (-0.06, 0.14, 1.18), (-0.24, 0.13, 1.1),
                                      (-0.4, 0.12, 1.0))):
        p = c + fh * fw_ * scale + med * o * scale - np.array([0, 0, 0.26 * scale])
        sc.ellipsoid(p, (rr * scale, rr * 1.4 * scale, rr * scale), colour, axes=(u, fh), sharp=0.85, k=0.08)


# ---------------------------------------------------------------- clothing
def slops(sc, f, colour, flare=0.45, to=0.24, th=0.42, noise=(0.05, 3, 0)):
    """Slops: wide, baggy sailor's breeches gathered at the waist and ending open just below the knee, the shin
    bare. Call after the legs and before the torso."""
    lm = min(f.m, 1.18)
    for s in (R, L):
        hip, kn, an = f.J["hip" + s], f.J["knee" + s], f.J["ankle" + s]
        r_hip, r_kn = 1.25 * lm + th + 0.15, 0.82 * lm + th + 0.22
        end = kn + (an - kn) * to
        r_end = 0.72 * lm + th + flare
        f._folds(hip, kn, end, r_hip, r_kn, r_end, colour, 0.8)
        sc.capsule(hip, kn, r_hip, r_kn, colour, sharp=GARMENT_SHARP, k=0.5, noise=noise)
        sc.capsule(kn, end, r_kn, r_end, colour, sharp=GARMENT_SHARP, k=0.3, noise=noise)
        sc.torus(end, an - kn, r_end - 0.06, 0.12, colour=colour, sharp=0.9, k=0.08)  # hem
    sc.ellipsoid(f.J["pelvis"] + [0, 0, 0.1], (2.0 * f.w + th + 0.15, 1.45 + th + 0.1, 1.5 + th), colour, sharp=0.8,
                 k=0.6, noise=noise)
    sc.ellipsoid(f.J["pelvis"] - [0, 0, 1.0], (1.5 * f.w, 1.25, 1.0), colour, sharp=0.8, k=0.5)  # baggy seat


def sash(sc, f, colour, z=17.6, side=R, back=0.5, tails=(3.4, 2.7), wide=0.42):
    """A cloth sash wrapped twice round the waist over everything at body height z, knotted at one hip (`side`,
    pushed `back` toward the back), its two ends hanging. Its size is probed from the body built so far.
    Returns (centre, x, y half-sizes, ex, ez, fw) so pistols and axes can be tucked through it."""
    ex, ez, fw = torso_axes(f, z)
    c = f.t(0, 0.08, z)
    rx = ry = None
    q = sc.surface(c + ex * 6, -ex, reach=6)
    rx = np.linalg.norm(q - c) if q is not None else 2.3
    q = sc.surface(c + fw * 6, -fw, reach=6)
    ryf = np.linalg.norm(q - c) if q is not None else 1.7
    q = sc.surface(c - fw * 6, fw, reach=6)
    ryb = np.linalg.norm(q - c) if q is not None else 1.7
    ry = (ryf + ryb) / 2
    cc = c + fw * (ryf - ryb) / 2
    for dz, r in ((-wide * 0.55, wide), (wide * 0.6, wide * 0.92)):
        # stands off the probed cloth by SASH_CLEAR: an ellipse is rounder than the waist, whose corners and
        # coat noise otherwise poke through the wraps in blotches
        sc.torus(cc + ez * dz, ez, rx + SASH_CLEAR, r, Rv=ry + SASH_CLEAR, u=ex, colour=colour, sharp=GARMENT_SHARP,
                 k=0.12, noise=(0.035, 6, 2))
    s = sgn(side)
    a = np.arctan2(-back, 1.0)
    out = unit(ex * s * np.cos(a) - fw * np.sin(a))
    kp = cc + ex * s * rx * np.cos(a) * 1.02 - fw * ry * np.sin(a) * 1.02 + out * 0.3 - ez * 0.1
    sc.ellipsoid(kp, (0.5, 0.55, 0.5), colour, axes=(out, ez), sharp=0.9, k=0.15, noise=(0.04, 6, 2))
    for i, ln in enumerate(tails):  # the two ends, hanging and splaying a little
        sp = unit(np.cross(ez, out)) * (0.35 if i else -0.35)
        pts = [kp - ez * 0.2 + sp * 0.3, kp - ez * ln * 0.5 + out * 0.35 + sp * 0.6,
               kp - ez * ln + out * 0.45 + sp * 0.85 + fw * 0.05 * i]
        for j in (1, 2):  # hang clear of the cloth below (a flared coat skirt), not half sunk into it in blotches
            q = sc.surface(pts[j] + out * 4, -out, reach=6)
            if q is not None and np.dot(q - pts[j], out) > -0.2:
                pts[j] = pts[j] + out * (np.dot(q - pts[j], out) + 0.2)
        for p0, p1 in zip(pts, pts[1:]):
            d = unit(p1 - p0)
            sc.box((p0 + p1) / 2, (0.42 - 0.05 * i, np.linalg.norm(p1 - p0) / 2 + 0.12, 0.13), 0.08, colour,
                   axes=(unit(np.cross(d, out)), d), sharp=0.9, k=0.12, noise=(0.03, 6, 0))
        sc.box(pts[-1] - ez * 0.1, (0.4 - 0.05 * i, 0.12, 0.13), 0.06, colour, axes=(unit(np.cross(ez, out)), ez),
               sharp=0.9, k=0.05, noise=(0.05, 14, 0))  # frayed end
    return cc, rx, ry, ex, ez, fw


def short_jacket(sc, f, colour, hem=16.4, gap=(0.3, 1.15), th=0.34, edge=None, buttons=None, collar=True,
                 noise=(0.035, 5, 0), skirt_r=None, folds=6, famp=0.12):
    """A short wool sea jacket (body only) hanging open over the shirt down to the hips: back and shoulders, two
    front panels whose edges part toward the hem, rolled front edges, a low collar and a row of buttons on the
    left front. Call after f.torso()/f.shirt() and before the arms; then jacket_sleeves() after the arms.
    A long coat is the same with a low hem (about 11), wider skirts (skirt_r ~3.3) and deeper folds; a waistcoat is
    a short one with a small gap and no collar, under the coat."""
    w, m = f.w, f.m
    rb = skirt_r or 2.3 * w + 0.3
    ex, ez, fw = torso_axes(f, 21.0)
    mantle(sc, f, colour, thick=th, k=0.4, noise=noise)
    top_z = 24.0
    g0, g1 = gap
    a = (g0 - g1) / (top_z - hem)
    panels = []
    for s in (-1, 1):  # front panels: a plane through the opening edge, leaning apart toward the hem
        n = unit(-ex * s + ez * a)
        panels.append((n, f.t(s * g0, 0, top_z)))
    bodies = [(f.J["chest"], (2.4 * w + th, 1.55 * min(m, 1.12) + th, 2.1 + th), 0.7),
              (f.t(0, 0.05, 19.4), (1.75 * w + th, 1.3 + th, 2.0 + th), 0.7)]
    # Stand clear of whatever is already worn (shirt, a waistcoat under a coat): a layer only `th` out from the
    # torso can sit a few hundredths over a thick shirt or waistcoat, and their surface noise then interleaves
    # along the opening, so the colours swap back and forth in ragged smears. Probe the clothes built so far.
    for i, (c, r, k) in enumerate(bodies):
        rx, ry, rz = r
        for dx in (0.0, -0.8, 0.8):  # off-centre too: a waistcoat's panels sit either side of its own opening
            q = sc.surface(c + np.array([dx, -6.0, 0]), (0, 1, 0), reach=7)
            if q is not None and abs(dx) < 0.9 * rx:
                ry = max(ry, (c[1] - q[1] + LAYER_STEP) / np.sqrt(1 - (dx / rx) ** 2))
        for dx in (0.0, -0.9, 0.9):  # and the back (shoulder blades)
            q = sc.surface(c + np.array([dx, 6.0, 0]), (0, -1, 0), reach=7)
            if q is not None and abs(dx) < 0.9 * rx:
                ry = max(ry, (q[1] - c[1] + LAYER_STEP) / np.sqrt(1 - (dx / rx) ** 2))
        for sx in (-1, 1):
            q = sc.surface(c + np.array([6.0 * sx, 0, 0]), (-sx, 0, 0), reach=7)
            if q is not None:
                rx = max(rx, abs(q[0] - c[0]) + LAYER_STEP)
        bodies[i] = (c, (rx, ry, rz), k)
    if m > 1.1:  # cover the lats the torso and shirt add on muscular builds
        for s in (-1, 1):
            sc.ellipsoid(f.t(s * 1.5 * w, 0.75, 21.0), (0.7 + th + 0.22, 2.0 + th + 0.22, 0.8 + th + 0.22), colour,
                         axes=((1, 0, 0), (0, 0, 1)), sharp=GARMENT_SHARP, k=0.7, noise=noise)
    rt = 1.95 * w
    if hem < 15.0:  # long skirts: clear a skirt or coat-tails already worn under them, the same way
        zt, ax = 17.0, f.t(0, 0.1, 17.0)
        t = (zt - hem) / (18.8 - hem)
        for d, sq in ((fw * -1, 1.15), (ex, 1.0), (ex * -1, 1.0)):  # back (squashed axis), both sides
            q = sc.surface(ax + d * 6, d * -1, reach=7)
            if q is not None:
                need = (np.linalg.norm((q - ax)[:2]) + LAYER_STEP) * sq
                rt = max(rt, rb + (need - rb) / t)
    with sc.detail(EDGE_SPACING):  # fine samples so the colour line follows the cut, not a 0.3 mm grid
        for c, r, k in bodies:
            # unrotated like torso()/shirt() (twist moves the joints, not these ellipsoids), so nothing pokes through
            sc.ellipsoid(c, r, colour, sharp=GARMENT_SHARP, k=k, noise=noise, clip=(fw, c - fw * 0.2), clipk=0.3)
            for n, p in panels:  # low k: the opening is a real step over the shirt, not a fillet both colours fight over
                sc.ellipsoid(c, r, colour, sharp=GARMENT_SHARP, k=EDGE_K, noise=noise, clip=(n, p), clipk=0.08)
        for n, p in panels:  # the skirts below the waist, flaring a little
            skirt(sc, f, 18.8, hem, rt, rb, colour, folds=folds, famp=famp, shell=0.18, k=EDGE_K, noise=noise,
                  clip=(n, p), clipk=0.08, sharp=GARMENT_SHARP)
        skirt(sc, f, 18.8, hem, rt, rb, colour, folds=folds, famp=famp, shell=0.18, k=0.4, noise=noise,
              clip=(fw, f.t(0, 0.4, 17.0)), clipk=0.1, sharp=GARMENT_SHARP)
    # rolled front edges, probed onto the cloth along each opening
    ec = edge or shade(colour, 0.85)
    for s in (-1, 1):
        pts = []
        for z in np.linspace(top_z - 0.3, hem + 0.15, 9):
            x = s * (g0 + (g1 - g0) * (top_z - z) / (top_z - hem) + 0.07)
            q = sc.surface(f.t(x, -6, z), -fw, reach=7)
            if q is not None:
                pts.append(q - fw * 0.02)
        if len(pts) > 2:  # straddles the cut; dense + fine samples so the colour line is clean, not faceted
            with sc.dense(1.75), sc.detail(0.08):
                sc.chain(pts, [0.17] * len(pts), ec, k=0.06, sharp=GARMENT_SHARP)
        if buttons and s > 0:
            for p in pts[1:-2:2]:
                sc.sphere(p + ex * 0.28 - fw * 0.05, 0.17, buttons, k=0.03, sharp=1.0)
    if collar:
        sc.torus(f.t(0, 0.45, 24.15), unit(ez + fw * -0.3), 1.62, 0.3, Rv=1.4, u=ex, colour=colour, sharp=0.9,
                 k=0.25, noise=noise, clip=(fw, f.t(0, -0.55, 24.0)), clipk=0.15)
    return ex, ez, fw


def jacket_sleeves(f, colour, shirt=None, to=0.74, cuff=None, th=0.3, cuff_r=0.14, cuff_len=0.1):
    """The jacket's sleeves with turned-back cuffs; `shirt`: the linen shirt sleeve showing loose at the wrist."""
    for sd in (R, L):
        if shirt:
            f.sleeve(sd, shirt, thick=0.12, to=0.9, flare=0.0, folds=False)
        f.sleeve(sd, colour, thick=th, to=to, sharp=GARMENT_SHARP)
        el, wr = f.J["elbow" + sd], f.J["wrist" + sd]
        end = el + (wr - el) * to
        f.sc.capsule(end - (wr - el) * cuff_len, end + (wr - el) * 0.03, 0.5 * f.m + th + cuff_r, None,
                     cuff or shade(colour, 0.72), sharp=0.95, k=0.06)  # turned-back cuff


def vest_armholes(sc, f, colour, th=0.4, inset=-0.2):
    """Re-cover the chest and back side of each shoulder after the shirt sleeves, so a sleeveless waistcoat or
    jerkin reads with a clean armhole edge instead of the sleeve cap bulging through it. Call after f.sleeve()."""
    ex, ez, fw = torso_axes(f, 22.0)
    m = f.m
    for sd in (R, L):
        sh, el = f.J["shoulder" + sd], f.J["elbow" + sd]
        a = unit(el - sh)
        out = unit(ex * sgn(sd))
        sc.ellipsoid(sh + a * 0.45 * m, (0.88 * m + 0.2 + th, 0.92 * m + 0.2 + th, 1.45 * m + 0.2 + th), colour,
                     axes=perp_frame(a), sharp=0.9, k=0.3, clip=(out, sh - out * inset), clipk=0.1)


def patch(sc, p, out, size=(0.55, 0.45), colour="#000000", up=(0, 0, 1), reach=4.0):
    """A sewn-on cloth patch: a thin slab probed onto the surface under p from `out`, with a darker stitched rim."""
    out = unit(out)
    q = sc.surface(np.asarray(p, float) + out * reach, -out, reach=reach + 2)
    if q is None:
        return
    u = unit(np.cross(up, out))
    v = np.cross(out, u)
    with sc.detail(0.08):
        sc.box(q, (size[0], size[1], 0.1), 0.06, colour, axes=(u, v), sharp=1.0, k=0.05)
        sc.box(q + out * 0.04, (size[0] + 0.03, size[1] + 0.03, 0.08), 0.05, shade(colour, 0.7), axes=(u, v),
               sharp=1.0, k=0.03, clip=(out, q + out * 0.06))


def neckerchief(sc, f, colour, knot=True):
    """A kerchief knotted round the neck: a soft roll round the throat, a knot at the front and two short ends."""
    ex, ez, fw = torso_axes(f, 24.4)
    n = f.J["neck"]
    nrm = unit(ez + fw * 0.4)
    c = n + ez * 0.45
    sc.torus(c, nrm, 0.98, 0.36, Rv=0.92, u=ex, colour=colour, sharp=0.9, k=0.15, noise=(0.035, 7, 2))
    if knot:
        fr = unit(fw - nrm * np.dot(fw, nrm))
        kp = c + fr * 1.1 - nrm * 0.15
        sc.ellipsoid(kp, (0.4, 0.3, 0.34), colour, axes=(ex, nrm), sharp=0.9, k=0.1)
        for s in (-1, 1):
            a, b = kp - ez * 0.15, kp - ez * 1.35 + ex * s * 0.38 + fw * 0.12
            d = unit(b - a)
            sc.box((a + b) / 2, (0.3, np.linalg.norm(b - a) / 2, 0.1), 0.06, colour, axes=(np.cross(d, fw), d),
                   sharp=0.9, k=0.08)


def _hf(f):
    hc = f.J["head"]
    return hc, unit(f.hp(0, 0, 1) - hc), unit(f.hp(0, -1, 0) - hc), unit(f.hp(1, 0, 0) - hc)


def knit_cap(sc, f, colour, slouch=1.0, band=None):
    """A knitted sailor's cap pulled down over the hair, a rolled brim round the brow and the top slouched back."""
    hp = f.hp
    hc, up, fwd, x = _hf(f)
    knit = (0.03, 10, 0)
    rim_n = unit(f.hp(0, 0.38, 1) - hc)  # the brim plane: higher at the brow, lower at the nape
    with sc.dense(1.3):
        sc.ellipsoid(hp(0, 0.26, 0.4), (1.76, 2.0, 1.95), colour, sharp=0.95, k=0.15, noise=knit,
                     clip=(-rim_n, hp(0, 0.12, 0.2)), clipk=0.1)
        sc.ellipsoid(hp(0.55, 1.2 + 0.35 * slouch, 1.45), (1.25, 1.4, 0.95), colour,
                     axes=(unit(x - up * 0.25), unit(-fwd * 0.75 - up * 0.6)), sharp=0.95, k=0.4,
                     noise=knit)  # the slouched crown, falling back and to one side
        sc.torus(hp(0, 0.17, 0.3), rim_n, 1.72, 0.25, Rv=1.96, u=x, colour=band or colour, sharp=0.95, k=0.14,
                 noise=(0.025, 12, 0))


def tricorn(sc, f, colour, trim=None, cock=0.0):
    """A battered three-cornered hat: a low crown, the broad brim turned up all round into three walls that peak at
    three corners, one point to the front (turned `cock` radians off the nose); `trim`: a tape bound round the
    brim's edge."""
    hp = f.hp
    hc, up, fwd, x = _hf(f)
    c = hp(0, 0.15, 0.72)
    th = np.arctan2(fwd[1], fwd[0]) + cock
    phase = np.pi / 2 - 3 * th
    with sc.dense(1.3):
        sc.ellipsoid(hp(0, 0.15, 1.2), (1.6, 1.8, 1.15), colour, sharp=0.95, k=0.12, noise=(0.03, 6, 0),
                     clip=(-up, hp(0, 0, 0.62)), clipk=0.08)
        sc.brim(c, 2.7, 0.1, droop=-0.13, wave=0.36, phase=phase, colour=colour, k=0.1, noise=(0.02, 5, 0))
        if trim:
            sc.brim(c + np.array([0, 0, 0.03]), 2.8, 0.035, droop=-0.13, wave=0.36, phase=phase, colour=trim, k=0.02)


def queue(sc, f, colour, length=3.0, tie=None):
    """A tarred pigtail from the nape, hanging down the back of the collar."""
    hp = f.hp
    a, b = hp(0, 1.35, -0.75), hp(0, 1.7, -1.6)
    c = b + np.array([0, 0.35, -length])
    sc.chain([a, b, c], [0.36, 0.28, 0.16], colour, k=0.15, sharp=0.97, noise=(0.03, 9, 1))
    if tie:
        sc.torus(b + (c - b) * 0.08, c - b, 0.28, 0.09, colour=tie, k=0.03)


# ---------------------------------------------------------------- weapons (heroic scale)
def cutlass(sc, g, h, b, L=6.2, W=0.56, steel=STEEL, edge=STEEL_LT, hilt=IRON, grip=WOOD_DK):
    """A sea cutlass through the fist at g, blade along h, edge toward b: a broad, short, slightly curved blade, a
    dished iron shell guard and a flat knuckle bow, a ribbed wooden grip and a cap pommel."""
    h = unit(h)
    b = unit(b - h * np.dot(b, h))
    n = np.cross(h, b)
    sc.capsule(g - h * 0.72, g + h * 0.58, 0.23, 0.21, grip, k=0.04, noise=(0.03, 12, 2))
    sc.ellipsoid(g - h * 0.85, (0.3, 0.3, 0.22), hilt, axes=(b, n), k=0.04, sharp=1.0)
    with sc.detail(0.1):
        sc.ellipsoid(g + h * 0.78 + b * 0.25, (1.05, 0.75, 0.32), hilt, axes=(b, n), shell=0.07, k=0.04, sharp=1.0,
                     clip=(h, g + h * 0.82), clipk=0.03)  # dished shell guard, open toward the blade
        sc.chain([g + h * 0.72 + b * 1.0, g + h * 0.1 + b * 1.0, g - h * 0.6 + b * 0.75, g - h * 0.86 + b * 0.18],
                 [0.12, 0.12, 0.12, 0.12], hilt, k=0.04, sharp=1.0)  # knuckle bow
    prev = None
    ts = np.arange(0.9, L, 0.16)
    with sc.dense(1.5):  # a blade 0.2 thick needs the finer mesh to keep its edge straight
        for t in ts:
            c = g + h * t - b * 0.018 * t * t
            tan = unit(h - b * 0.036 * t)
            bt = unit(b - tan * np.dot(b, tan))
            w = W - 0.012 * t
            sc.box(c, (w, 0.2, 0.1), 0.05, steel, axes=(bt, tan), k=0.08, sharp=1.0, mat="metal")
            prev = (c, tan, bt, w)
        c, tan, bt, w = prev
        sc.box(c + tan * 0.5, (w, 0.55, 0.1), 0.04, steel, axes=(bt, tan), k=0.05, sharp=1.0, mat="metal",
               clip=(unit(tan - bt * 1.1), c + tan * 0.45 + bt * 0.2), clipk=0.02)  # clipped point
        with sc.detail(0.08):
            sc.chain([g + h * t - b * 0.018 * t * t + unit(b - h * 0.036 * t) * (W - 0.012 * t - 0.09) for t in ts],
                     [0.09] * len(ts), edge, k=0.08, sharp=1.0, mat="metal")  # bright edge
    return g + h * (L + 0.4) - b * 0.018 * L * L


def flintlock(sc, grip, g, d, s=1.5, wood=WOOD, iron=IRON, cap=PEWTER, hook=True, barrel=2.9):
    """A sea-service flintlock pistol, grip at `grip` (butt toward -g, the lock up along g), barrel along d, drawn s
    times bigger about the grip: curved wooden butt with a pewter cap, a lock plate and cock, a long iron barrel and
    the belt hook on the side (barrel: its length before scaling). Returns the muzzle."""
    side = unit(np.cross(d, g))
    with sc.scaled(s, pivot=grip):
        sc.capsule(grip - g * 0.6 - d * 0.28, grip + g * 0.5, 0.23, 0.2, wood, k=0.05)
        sc.ellipsoid(grip - g * 0.72 - d * 0.32, (0.3, 0.3, 0.24), cap, axes=(d, side), k=0.04, sharp=1.0)
        top = grip + g * 0.75
        sc.capsule(top - d * 0.3, top + d * (barrel - 1.0) - g * 0.05, 0.22, 0.16, wood, k=0.05)   # fore-stock
        sc.capsule(top + d * 0.2 + g * 0.14, top + d * barrel + g * 0.14, 0.13, 0.12, iron, k=0.03, sharp=1.0)
        sc.cylinder(top + d * (barrel - 0.05) + g * 0.14, d, 0.16, 0.08, 0.03, iron, k=0.02)
        sc.box(top + d * 0.15 + side * 0.18, (0.06, 0.38, 0.16), 0.03, iron, axes=(side, d), k=0.02)  # lock plate
        sc.chain([top - d * 0.1 + side * 0.2, top - d * 0.05 + side * 0.22 + g * 0.42,
                  top + d * 0.14 + side * 0.22 + g * 0.52], [0.08, 0.07, 0.09], iron, k=0.02)  # cock
        sc.torus(grip + g * 0.3 + d * 0.38, side, 0.24, 0.06, colour=iron, k=0.02)           # trigger guard
        if hook:
            sc.chain([top + d * 0.3 - side * 0.2, top + d * 1.2 - side * 0.28 - g * 0.05,
                      top + d * 1.6 - side * 0.2 - g * 0.15], [0.06, 0.06, 0.05], iron, k=0.02)  # belt hook
    return grip + (top + d * (barrel + 0.05) + g * 0.14 - grip) * s


def boarding_axe(sc, g, h, b, below=1.0, above=4.6, wood=WOOD, iron=IRON, edge=STEEL_LT):
    """A boarding axe gripped (or tucked) at g, haft along h toward the head, edge toward b: a short ash haft, a
    narrow bearded blade, a spike on the back and iron langets running down the haft."""
    h = unit(h)
    b = unit(b - h * np.dot(b, h))
    n = np.cross(h, b)
    sc.capsule(g - h * below, g + h * above, 0.22, 0.2, wood, k=0.05, noise=(0.02, 8, 1))
    top = g + h * (above - 0.55)
    sc.box(top, (0.36, 0.55, 0.3), 0.08, iron, axes=(b, h), k=0.04, sharp=1.0)               # eye
    sc.box(top + b * 0.95 - h * 0.05, (0.75, 0.38, 0.09), 0.05, iron, axes=(b, h), k=0.05, sharp=1.0)
    sc.box(top + b * 1.55 - h * 0.35, (0.18, 0.95, 0.1), 0.06, iron, axes=(b, h), k=0.05, sharp=1.0)  # bearded edge
    sc.capsule(top + b * 1.72 + h * 0.5, top + b * 1.72 - h * 1.25, 0.07, None, edge, k=0.02, mat="metal")
    sc.capsule(top - b * 0.3, top - b * 1.7 - h * 0.25, 0.24, 0.04, iron, k=0.04, sharp=1.0)        # back spike
    for s_ in (-1, 1):
        sc.box(top - h * 1.2 + n * s_ * 0.2, (0.12, 0.75, 0.05), 0.03, iron, axes=(b, h), k=0.02)   # langets


# ---------------------------------------------------------------- pirate_deckhand
DH = dict(SKIN="#7b4f35", HAIR="#1b1512", BEARD="#3a2f28", SHIRT="#d2c8b2", SLOPS="#a39780", JACKET="#3b4757", KERCHIEF="#7a2c24",
          SASH="#8c6a38", CAP="#5a5046", BUTTON="#4a3e30",
          PATCH="#7e735e", PATCH2="#6a604e")


def pirate_deckhand(sc):
    """Boarding: a deckhand stepping up onto a coiled hawser with his bare left foot, leaning in, cutlass cocked
    high over his right shoulder for a downward cut, left hand thrust ahead to fend. Linen shirt under an open
    faded-blue sea jacket, canvas slops to below the knee, a madder neckerchief, an ochre sash with a pistol
    through it, a boarding axe hung at his back, a knitted cap and a tarred queue; bare feet on a plank deck."""
    C = DH
    materials(sc)
    sc.material("matte", C["SHIRT"], C["SLOPS"], C["JACKET"], C["KERCHIEF"], C["SASH"], C["CAP"], C["PATCH"],
                C["PATCH2"], C["BUTTON"])
    deck_base(sc, seed=11, angle=0.35)
    top = rope_coil(sc, (2.7, -4.7, 3.05), tail=(7.6, -4.8))
    drop = 1.3
    legs = stance(drop, 1.0, (((-2.7, 4.3, 4.1), (-0.15, -1, 0.0), (-0.35, -1, 0.0)),
                              ((2.55, -4.15, top + 1.05), (0.25, -1, 0.35), (0.25, -1, 0.06))))
    f = Figure(sc, C["SKIN"], build="avg", drop=drop, lean=0.2, twist=-0.38, head_turn=0.42, head_tilt=0.02,
               nose=1.1, eye="#1e140e")
    for side, (kn, an, ft) in zip((R, L), legs):
        f.leg(side, kn, an, foot=ft, grounded=False)
    bare_foot(f, R, C["SKIN"])
    bare_foot(f, L, C["SKIN"], floor=top)
    slops(sc, f, C["SLOPS"])
    f.torso(colour=C["SHIRT"])
    f.shirt(C["SHIRT"], thick=0.2, noise=(0.03, 4, 0))
    short_jacket(sc, f, C["JACKET"], buttons=C["BUTTON"])

    # arms: cutlass cocked high over the right shoulder, left hand thrust out ahead
    h = unit(rot(f, (-0.4, 0.5, 0.77)))
    gR = f.J["shoulderR"] + rot(f, (-1.5, 1.2, 4.5))
    grip_on(f, R, gR, h, rot(f, (0.6, -0.6, -0.2)), pole=(-1, 0.4, -0.4))
    ex, ez, fw = torso_axes(f, 22.0)
    gL = f.J["shoulderL"] + rot(f, (1.1, -5.4, -1.0))
    place_hand(f, L, gL, unit(rot(f, (0.15, -1, 0.3))), rot(f, (-0.1, -0.35, -1)), "open", pole=(1, 0.3, -1))
    jacket_sleeves(f, C["JACKET"], shirt=C["SHIRT"])

    fr = sash(sc, f, C["SASH"], z=17.7, side=R, back=0.6)
    tuck_pistol(sc, fr, -0.45)          # a pistol under the sash at the front right, butt up and out
    tuck_axe(sc, fr, np.pi - 0.75)      # boarding axe hooked over the sash at the back left

    cutlass(sc, f.J["gripR"], h, rot(f, (0.1, -1, 0.25)))
    # patched: the slops over the right thigh, the jacket at the left elbow
    hip, kn = f.J["hipR"], f.J["kneeR"]
    patch(sc, hip + (kn - hip) * 0.55, (-0.6, -0.8, 0.1), (0.6, 0.5), C["PATCH"], up=unit(hip - kn))
    el, sh = f.J["elbowL"], f.J["shoulderL"]
    patch(sc, el + (sh - el) * 0.12, unit(el - f.J["wristL"]) * 0.3 + (0.4, 0.2, -0.8), (0.45, 0.4), C["PATCH2"],
          up=unit(sh - el))

    f.head()
    soft_eyes(sc, f)
    f.brows(C["HAIR"], 1.1)
    f.hair("short", C["HAIR"])
    f.beard("short", C["BEARD"])
    queue(sc, f, C["HAIR"], length=2.6, tie=C["KERCHIEF"])
    neckerchief(sc, f, C["KERCHIEF"])
    knit_cap(sc, f, C["CAP"])
    return f


# ---------------------------------------------------------------- more shared kit
def paints(sc, C, leather=(), satin=(), metal=(), gloss=()):
    """Materials for a model's colour dict: listed keys get leather/satin/metal/gloss, the rest matte (SKIN and
    HAIR are left to the Figure)."""
    groups = dict(leather=leather, satin=satin, metal=metal, gloss=gloss)
    for name, keys in groups.items():
        if keys:
            sc.material(name, *[C[k] for k in keys])
    taken = set(sum(map(list, groups.values()), [])) | {"SKIN", "HAIR", "BEARD", "GLOW"}
    sc.material("matte", *[v for k, v in C.items() if k not in taken])


def sash_spot(frame, a, dz=0.0):
    """A point on a sash (the frame sash() returns) at angle a round the waist (0 = front, + toward the figure's
    left), with the outward normal and the tangent (toward + a) there."""
    cc, rx, ry, ex, ez, fw = frame
    p = cc + ex * rx * np.sin(a) + fw * ry * np.cos(a) + ez * dz
    nrm = unit(ex * np.sin(a) / rx + fw * np.cos(a) / ry)
    tan = unit(ex * np.cos(a) * rx - fw * np.sin(a) * ry)
    return p, nrm, tan, ez


def tuck_pistol(sc, frame, a, tilt=0.3, out=0.55, s=1.5, barrel=2.1, **kw):
    """A pistol pushed down under the sash wraps at angle a: the barrel lies along the body under the cloth, the
    lock and the curved butt stand clear above it, angled up and out for the draw."""
    p, nrm, tan, ez = sash_spot(frame, a)
    d = unit(-ez + nrm * 0.42 + tan * tilt)  # out from the hip flaring below the sash
    bd = unit(ez * 0.6 + nrm * out - tan * tilt * 0.4)
    g = -unit(bd - d * np.dot(bd, d))
    top = p + nrm * 0.3 + ez * 0.45
    grip = top - g * 0.75 * s
    flintlock(sc, grip, g, d, s=s, barrel=barrel, hook=False, **kw)
    return grip


def tuck_axe(sc, frame, a, **kw):
    """A boarding axe hung from the sash at angle a: the head hooked over the wraps (edge and spike along the
    waist, so neither cuts into the body), the haft hanging down outside the hip."""
    p, nrm, tan, ez = sash_spot(frame, a)
    # the haft angles out from the waist as it hangs, so it clears the hip and seat that bulge out below the sash
    boarding_axe(sc, p + nrm * 0.4 + ez * 0.05, unit(ez - nrm * 0.36), tan, below=3.6, above=1.3, **kw)


def breeches(sc, f, colour, stockings, thick=0.3):
    """Knee breeches over stockings: the stockings cover the legs, the breeches end in a band below the knee."""
    f.trousers(stockings, thick=0.06, folds=False)
    f.trousers(colour, thick=thick, to=0.14)
    for s in (R, L):
        kn, an = f.J["knee" + s], f.J["ankle" + s]
        sc.torus(kn + (an - kn) * 0.14, an - kn, 0.82 * min(f.m, 1.18) + thick - 0.02, 0.13, colour=shade(colour, 0.8),
                 k=0.05)


def shoes(f, colour, buckle=None):
    """Low shoes with a square buckle on the instep."""
    for s in (R, L):
        f.foot(s, colour, 1.06)
        if buckle:
            sc_, sz = f.sc, 1.06 * 1.12
            an, ft = f.J["ankle" + s], f.J["foot" + s]
            fh = unit(ft - [0, 0, ft[2]])
            g = an[2] - 3.0
            c = an + fh * 0.75 * sz - [0, 0, g - 0.5 * sz]
            q = sc_.surface(c - fh * 0.15 + np.array([0, 0, 2.0]), (0, 0, -1), reach=3)
            if q is not None:
                sc_.box(q, (0.3, 0.24, 0.08), 0.04, buckle, axes=(np.cross(fh, (0, 0, 1)), fh), k=0.02, sharp=1.0)


def tall_boots(f, colour, height=0.92, top_r=1.25, cuff=None):
    """Tall riding boots with wide turned-down bucket tops, wide enough to swallow breeches or slops."""
    for s in (R, L):
        kn, an = f.J["knee" + s], f.J["ankle" + s]
        top = an + (kn - an) * height
        f.sc.capsule(an - [0, 0, 0.3], top, 0.86, top_r, colour, sharp=0.9, k=0.3)
        f.sc.torus(top + unit(kn - an) * 0.05, kn - an, top_r + 0.05, 0.24, colour=cuff or shade(colour, 1.15),
                   sharp=0.95, k=0.08)
        f.foot(s, colour, 1.12)


def baldric(sc, f, colour, over=R, width=0.75, top_z=24.5, low_z=16.6):
    """A broad shoulder belt from one shoulder across the chest and back to the other hip. Returns the front and
    back hip ends."""
    s = sgn(over)
    path = [(s * (1.75 - 0.6 * t) - s * 4.3 * t * t * 0.0 - s * 3.9 * t, top_z - (top_z - low_z) * t)
            for t in np.linspace(0, 1, 7)]
    fr = ribbon(sc, f, path, width, colour, hang=False, thick=0.12)
    bk = ribbon(sc, f, path, width, colour, back=True, hang=False, thick=0.12)
    return (fr[-1] if fr else None), (bk[-1] if bk else None)


def cutlass_hilt(sc, g, h, b, hilt=IRON, grip=WOOD_DK):
    """The cutlass hilt alone (grip through g, the blade side along h): for a sword in its scabbard."""
    h = unit(h)
    b = unit(b - h * np.dot(b, h))
    n = np.cross(h, b)
    sc.capsule(g - h * 0.72, g + h * 0.58, 0.23, 0.21, grip, k=0.04, noise=(0.03, 12, 2))
    sc.ellipsoid(g - h * 0.85, (0.3, 0.3, 0.22), hilt, axes=(b, n), k=0.04, sharp=1.0)
    with sc.detail(0.1):
        sc.ellipsoid(g + h * 0.78 + b * 0.25, (1.05, 0.75, 0.32), hilt, axes=(b, n), shell=0.07, k=0.04, sharp=1.0,
                     clip=(h, g + h * 0.82), clipk=0.03)
        sc.chain([g + h * 0.72 + b * 1.0, g + h * 0.1 + b * 1.0, g - h * 0.6 + b * 0.75, g - h * 0.86 + b * 0.18],
                 [0.12, 0.12, 0.12, 0.12], hilt, k=0.04, sharp=1.0)


def sheathed(sc, mouth, d, b, L=5.6, leather="#2e2218", chape=IRON, **hilt):
    """A sword in a leather scabbard hanging from `mouth` along d (edge toward b), the hilt standing out of it.
    Returns the grip point (for a hand resting on it)."""
    d = unit(d)
    sc.capsule(mouth, mouth + d * L, 0.36, 0.24, leather, k=0.05, sharp=0.95)
    sc.capsule(mouth + d * (L - 0.7), mouth + d * (L + 0.05), 0.29, 0.22, chape, k=0.04, sharp=1.0)
    sc.torus(mouth + d * 0.15, d, 0.38, 0.1, colour=chape, k=0.03)
    g = mouth - d * 0.95
    cutlass_hilt(sc, g, -d, b, **hilt)
    return g


def head_scarf(sc, f, colour, tails=True, knot=None):
    """A cloth tied tight over the head, knotted at the nape with two short ends hanging."""
    hp = f.hp
    hc, up, fwd, x = _hf(f)
    n = unit(f.hp(0, -0.75, -0.66) - hc)
    with sc.dense(1.3):
        sc.ellipsoid(hp(0, 0.24, 0.42), (1.7, 1.96, 1.86), colour, sharp=0.95, k=0.15, noise=(0.035, 6, 0),
                     clip=(n, hp(0, -0.55, 0.78)), clip2=(-up, hp(0, 0, -0.75)), clipk=0.12)
        kp = hp(0, 1.95, -0.35)
        sc.ellipsoid(kp, (0.5, 0.4, 0.42), knot or colour, axes=(x, up), sharp=0.95, k=0.12)
        if tails:
            for s in (-1, 1):
                a, b = kp - up * 0.1, kp + x * s * 0.45 - up * 1.7 + (hp(0, 1, 0) - hc) * 0.35
                dd = unit(b - a)
                sc.box((a + b) / 2, (0.3, np.linalg.norm(b - a) / 2, 0.09), 0.06, knot or colour,
                       axes=(np.cross(dd, fwd), dd), sharp=0.95, k=0.08)


def slouch_hat(sc, f, colour, brim=2.9, droop=0.05, wave=0.12, band=None, crown=1.15):
    """A soft broad-brimmed hat, the brim drooping (a tarred round hat with brim ~2.3)."""
    hp = f.hp
    hc, up, fwd, x = _hf(f)
    with sc.dense(1.3):
        sc.ellipsoid(hp(0, 0.15, 1.15), (1.62, 1.82, crown), colour, sharp=0.95, k=0.15, noise=(0.03, 6, 0),
                     clip=(-up, hp(0, 0, 0.55)), clipk=0.08)
        sc.sphere(hp(0, 0.1, 1.15 + crown), 0.5, None, op="s", k=0.2)  # pinched crown
        sc.brim(hp(0, 0.12, 0.72), brim, 0.1, droop=droop, wave=wave, phase=0.6, colour=colour, k=0.1)
        if band:
            sc.torus(hp(0, 0.15, 0.85), up, 1.6, 0.13, Rv=1.8, u=x, colour=band, k=0.04)


def scar(sc, f, pts, colour):
    """A pale scar painted across the face along head-space points."""
    hc = f.J["head"]
    with sc.detail(0.05):
        for a, b in zip(pts, pts[1:]):
            for t in np.linspace(0, 1, 6):
                p = f.hp(*(np.asarray(a) + (np.asarray(b) - a) * t))
                d = unit(p - hc)
                q = sc.surface(hc + d * 4, -d, reach=4)
                if q is not None:
                    sc.point(q, colour, 1.0)


def hand_on_hip(f, side, z=18.0, pole=None):
    """A fist set on the hip, elbow out to the side."""
    s = sgn(side)
    ex, ez, fw = torso_axes(f, z)
    c = f.t(0, 0.2, z)
    q = f.sc.surface(c + ex * s * 6, -ex * s, reach=6)
    q = q if q is not None else c + ex * s * 2.4
    place_hand(f, side, q + ex * s * 0.5 + ez * 0.2, unit(-ez * 0.55 - fw * 0.45 - ex * s * 0.3), unit(-ex * s + fw * 0.3),
               "fist", pole=pole or (s, 0.5, -0.1))


def spyglass(sc, eye, d, L=5.4, tube="#3a2a20", ring=PEWTER, lens="#20262a"):
    """A three-draw spyglass from the eyepiece at `eye` along d, leather-cased main tube, pewter rings."""
    d = unit(d)
    for t0, t1, r in ((0.0, 1.3, 0.2), (1.2, 2.6, 0.27), (2.5, L, 0.36)):
        sc.capsule(eye + d * t0, eye + d * t1, r, r, tube if r > 0.3 else ring, k=0.04, sharp=1.0)
        sc.torus(eye + d * t1, d, r + 0.02, 0.08, colour=ring, k=0.02)
    sc.cylinder(eye + d * L, d, 0.44, 0.15, 0.05, ring, k=0.03)
    sc.cylinder(eye + d * (L + 0.1), d, 0.32, 0.06, 0.02, lens, k=0.02)


def belaying_pin(sc, g, h, wood=WOOD):
    """A wooden belaying pin gripped by its handle at g, the heavy body along h (a ready club)."""
    h = unit(h)
    sc.capsule(g - h * 1.0, g + h * 0.8, 0.25, 0.27, wood, k=0.05, noise=(0.02, 8, 1))
    sc.torus(g + h * 0.95, h, 0.36, 0.14, colour=wood, k=0.06)
    sc.capsule(g + h * 1.0, g + h * 4.2, 0.46, 0.34, wood, k=0.08, noise=(0.02, 8, 1))


def boarding_pike(sc, a, b, wood=WOOD, iron=IRON, edge=STEEL_LT):
    """A boarding pike from butt a to point b: ash shaft, an iron socket with langets and a long square spike."""
    d = unit(b - a)
    u, _ = perp_frame(d)
    sc.capsule(a, b - d * 2.6, 0.25, 0.23, wood, k=0.04, noise=(0.02, 8, 1))
    sc.capsule(b - d * 3.0, b - d * 2.0, 0.3, 0.27, iron, k=0.03, sharp=1.0)
    for s_ in (-1, 1):
        sc.box(b - d * 3.6 + u * s_ * 0.24, (0.06, 0.08, 0.7), 0.03, iron, axes=(u, np.cross(d, u)), k=0.02)
    sc.capsule(b - d * 2.05, b, 0.3, 0.05, edge, k=0.03, sharp=1.0, mat="metal")
    sc.capsule(a, a + d * 0.5, 0.29, 0.27, iron, k=0.03)  # butt shoe


def lantern(sc, ring_at, glow, frame=IRON, h=2.0, w=0.75):
    """A small iron lantern hanging from the ring at `ring_at` (held in the fist), glazed panes lit from inside."""
    z = np.array([0, 0, 1.0])
    top = ring_at - z * 0.45
    sc.torus(ring_at, (1, 0, 0), 0.38, 0.1, colour=frame, k=0.03)
    sc.ellipsoid(top - z * 0.25, (w + 0.15, w + 0.15, 0.45), frame, k=0.05, sharp=1.0,
                 clip=(-z, top - z * 0.4), clipk=0.03)                                  # cap
    c = top - z * (0.5 + h / 2)
    sc.box(c, (w * 0.92, w * 0.92, h / 2), 0.08, glow, k=0.03, sharp=1.0, mat="glow")     # the lit glass
    for sx in (-1, 1):
        for sy in (-1, 1):
            sc.capsule(c + (sx * w, sy * w, h / 2), c + (sx * w, sy * w, -h / 2), 0.11, None, frame, k=0.03)
    for zz in (h / 2, -h / 2):
        sc.box(c + z * zz, (w + 0.1, w + 0.1, 0.12), 0.05, frame, k=0.03, sharp=1.0)
    sc.cylinder(c - z * (h / 2 + 0.2), z, w + 0.05, 0.12, 0.05, frame, k=0.03)


def shell_charm(sc, p, d, s=1.0, colour="#d8ccb0"):
    """A cowrie shell hanging along d at p (a charm): domed back, a dark slit."""
    d = unit(d)
    u, v = perp_frame(d)
    sc.ellipsoid(p, (0.32 * s, 0.24 * s, 0.45 * s), colour, axes=(u, v), k=0.05, sharp=1.0, mat="gloss")
    sc.capsule(p + v * 0.22 * s - d * 0.3 * s, p + v * 0.22 * s + d * 0.3 * s, 0.05, None, "#3a3228", k=0.01)


def bone_charm(sc, p, d, s=1.0, colour="#d6cbb0"):
    """A small knobbed bone hanging along d at p."""
    d = unit(d)
    u, _ = perp_frame(d)
    sc.capsule(p, p + d * 0.9 * s, 0.13 * s, 0.11 * s, colour, k=0.04)
    for e in (0.0, 0.9):
        for o in (-1, 1):
            sc.sphere(p + d * e * s + u * o * 0.12 * s, 0.14 * s, colour, k=0.04)


def cord(sc, pts, colour, r=0.12, knots=(), knot_r=0.24):
    """A cord through the given points, with knots at the given indices."""
    sc.chain(pts, [r] * len(pts), colour, k=0.05, sharp=0.95)
    for i in knots:
        sc.sphere(pts[i], knot_r, colour, k=0.05, sharp=0.95)


def parrot(sc, perch, fwd, s=1.0, body="#7d8084", head="#9ea1a4", tail="#a3362a", beak="#26262a", face="#dcdad4"):
    """A grey parrot perched at `perch` (its feet), looking along fwd: a plump body leaning forward, folded wings
    with darker primaries, a pale face patch, a hooked dark beak and a short red tail angled down behind."""
    fwd = unit(np.asarray(fwd, float) * (1, 1, 0))
    z = np.array([0, 0, 1.0])
    side = np.cross(z, fwd)
    up = unit(z * 0.85 + fwd * 0.3)
    c = perch + up * 1.0 * s
    with sc.dense(1.4):
        for o in (-1, 1):  # feet gripping the perch
            sc.capsule(perch + side * o * 0.25 * s + z * 0.35 * s, perch + side * o * 0.28 * s + fwd * 0.25 * s,
                       0.1 * s, 0.08 * s, beak, k=0.05)
        sc.ellipsoid(c, (0.62 * s, 0.6 * s, 1.0 * s), body, axes=(side, unit(fwd - up * np.dot(fwd, up))), k=0.2,
                     sharp=0.95, noise=(0.03, 12, 0))
        hc = c + up * 1.05 * s + fwd * 0.1 * s
        sc.sphere(hc, 0.5 * s, head, k=0.25, sharp=0.95, noise=(0.025, 12, 0))
        sc.chain([hc + fwd * 0.35 * s + z * 0.05 * s, hc + fwd * 0.72 * s - z * 0.1 * s, hc + fwd * 0.62 * s - z * 0.42 * s],
                 [0.2 * s, 0.13 * s, 0.05 * s], beak, k=0.06, sharp=1.0)
        for o in (-1, 1):
            e = hc + side * o * 0.36 * s + fwd * 0.18 * s + z * 0.05 * s
            sc.sphere(e, 0.17 * s, face, k=0.05, sharp=1.0)
            sc.sphere(e + side * o * 0.08 * s + fwd * 0.04 * s, 0.09 * s, "#141414", k=0.02, sharp=1.0, mat="gloss")
            w0 = c + side * o * 0.5 * s + up * 0.5 * s
            sc.ellipsoid(w0 - up * 0.45 * s - fwd * 0.1 * s, (0.2 * s, 0.45 * s, 1.05 * s), shade(body, 0.85),
                         axes=(side, unit(fwd + up * 0.15)), k=0.15, sharp=0.95)  # folded wing
        tb = c - up * 0.8 * s - fwd * 0.25 * s
        sc.box(tb - up * 0.55 * s - fwd * 0.3 * s, (0.3 * s, 0.6 * s, 0.08 * s), 0.08 * s, tail,
               axes=(side, unit(up + fwd * 0.5)), k=0.12, sharp=1.0)


def peg_leg(sc, f, side, kn, tip, colour, wood=WOOD, iron=IRON, strap="#2e2218"):
    """A wooden peg strapped to a stump below the knee: the thigh in skin to the knee, a leather-lined socket cup,
    a turned peg down to an iron-shod tip on the deck. Call instead of f.leg for that side; slops/trousers then
    cover the knee (the side's ankle is set just below it)."""
    hip, kn, tip = f.J["hip" + side], np.asarray(kn, float), np.asarray(tip, float)
    lm = min(f.m, 1.18)
    f.J["knee" + side], f.J["ankle" + side], f.J["foot" + side] = kn, kn + unit(tip - kn) * 1.6, unit((0, -1, 0))
    sc.capsule(hip, kn, 1.25 * lm, 0.82 * lm, colour, sharp=0.8, k=0.5)
    sc.sphere(kn, 0.8 * lm, colour, sharp=0.8, k=0.3)
    d = unit(tip - kn)
    sc.capsule(kn + d * 0.2, kn + d * 1.7, 1.0, 0.62, wood, k=0.15, sharp=0.95, noise=(0.02, 8, 1))  # socket
    sc.capsule(kn + d * 1.6, tip, 0.52, 0.34, wood, k=0.1, sharp=0.95, noise=(0.02, 8, 1))
    sc.torus(kn + d * 1.65, d, 0.66, 0.12, colour=iron, k=0.04)
    sc.cylinder(tip - d * 0.2, d, 0.36, 0.22, 0.06, iron, k=0.04)
    for t in (0.55, 0.8):
        sc.torus(hip + (kn - hip) * t, kn - hip, 1.35 * lm, 0.12, colour=strap, k=0.04)  # straps over the slops


def clay_pipe(sc, f, colour="#d8d0bc"):
    """A short cutty clay pipe clenched in the corner of the mouth, the bowl out by the chin."""
    m = f.hp(-0.28, -1.75, -1.02)
    a = f.hp(-0.95, -3.3, -1.85)
    sc.capsule(m - (a - m) * 0.15, a, 0.12, 0.13, colour, k=0.03, sharp=1.0)
    up = unit(f.hp(0, 0, 1) - f.J["head"])
    sc.cylinder(a + up * 0.3, up, 0.25, 0.32, 0.06, colour, k=0.04, sharp=1.0)
    sc.cylinder(a + up * 0.6, up, 0.16, 0.05, 0.02, "#2a2420", k=0.02)  # the dottle


def knife(sc, g, h, b, L=2.4, steel=STEEL, handle=WOOD_DK):
    """A sailor's knife in a fist: a wooden handle and a stout blade with a straight edge toward b."""
    h = unit(h)
    b = unit(b - h * np.dot(b, h))
    sc.capsule(g - h * 0.7, g + h * 0.55, 0.22, 0.2, handle, k=0.04)
    sc.box(g + h * 0.62, (0.32, 0.08, 0.2), 0.04, IRON, axes=(b, h), k=0.03)
    sc.box(g + h * (0.7 + L / 2), (0.3, L / 2, 0.08), 0.03, steel, axes=(b, h), k=0.04, sharp=1.0, mat="metal",
           clip=(unit(h + b * 1.2), g + h * (0.7 + L - 0.25) + b * 0.1), clipk=0.02)


def hang_pistol(sc, q, nrm, down, s=1.3):
    """A pistol hung flat on a bandolier ribbon at q (on the body, outward normal nrm), muzzle along `down`."""
    nrm = unit(nrm)
    d = unit(down - nrm * np.dot(down, nrm))
    g = unit(np.cross(nrm, d))
    grip = q + nrm * 0.42 - g * 0.6 * s
    flintlock(sc, grip, g, d, s=s, barrel=2.3, hook=False)
    return grip


# ---------------------------------------------------------------- the captain (m)
CM = dict(SKIN="#3e271b", HAIR="#2c2826", BEARD="#3e3a36", SHIRT="#dcd4c2", COAT="#5a1e22", CUFF="#24242a",
          WAIST="#a8946a", BREECH="#2e2a26", STOCK="#57534c", SHOE="#1e1a18", SASH="#2a3448", HAT="#1e1c1a",
          TAPE="#bdb6a2", BALDRIC="#2a2018", SCAB="#2e2218", BUTTON="#8c8a84")


def pirate_captain_m(sc):
    """'Take her!': a heavy, grizzled captain planted wide on his quarterdeck, sword arm flung out to point his
    blade at the prize, the other fist on his hip. A long claret coat with deep dark cuffs over a buff waistcoat, a
    blue sash over the coat with a brace of pistols in it, a black baldric and empty scabbard, knee breeches,
    stockings and buckled shoes, a tricorn bound with pale tape."""
    C = CM
    materials(sc)
    paints(sc, C, leather=("SHOE", "BALDRIC", "SCAB"), metal=("BUTTON",))
    deck_base(sc, seed=21, angle=-0.2)
    drop, w = 0.9, 1.22
    legs = stance(drop, w, (((-3.0, -1.6, 4.1), (-0.4, -1, 0.1), (-0.45, -1, 0)),
                            ((3.0, 2.0, 4.1), (0.5, -1, 0.0), (0.5, -1, 0))))
    f = Figure(sc, C["SKIN"], build="heavy", drop=drop, lean=0.04, twist=0.3, head_turn=-0.2, head_tilt=-0.1,
               nose=1.15, eye="#1a120c")
    for side, (kn, an, ft) in zip((R, L), legs):
        f.leg(side, kn, an, foot=ft)
    breeches(sc, f, C["BREECH"], C["STOCK"])
    shoes(f, C["SHOE"], buckle=STEEL_LT)
    f.torso(colour=C["SHIRT"], chest=False)
    f.shirt(C["SHIRT"], thick=0.2)
    short_jacket(sc, f, C["WAIST"], hem=16.2, gap=(0.12, 0.5), th=0.24, collar=False, buttons=C["BUTTON"])
    short_jacket(sc, f, C["COAT"], hem=11.4, gap=(1.0, 2.3), th=0.48, skirt_r=3.5, folds=7, famp=0.28,
                 buttons=C["BUTTON"])
    # sword arm out at the prize, left fist on the hip
    h = unit(rot(f, (0.05, -1, -0.32)))
    gR = f.J["shoulderR"] + rot(f, (-0.5, -5.5, -1.7))
    grip_on(f, R, gR, h, rot(f, (1, 0, 0.3)), pole=(-1, 0.4, -0.8))
    fr = sash(sc, f, C["SASH"], z=17.5, side=L, back=0.9, tails=(3.0, 2.4))
    hand_on_hip(f, L, z=17.9)
    jacket_sleeves(f, C["COAT"], shirt=C["SHIRT"], to=0.68, cuff=C["CUFF"], th=0.4, cuff_r=0.32, cuff_len=0.24)
    cutlass(sc, f.J["gripR"], h, rot(f, (0, 0, -1)), L=6.8, W=0.42, steel=STEEL, hilt=STEEL_LT, grip=WOOD_DK)
    for a in (-0.45, 0.45):
        tuck_pistol(sc, fr, a, tilt=0.25 * np.sign(a) * -1)
    front, back = baldric(sc, f, C["BALDRIC"], over=R, width=0.6)
    p, nrm, tan, ez = sash_spot(fr, 2.0)
    sc.capsule(p + nrm * 0.5 + ez * 0.3, p + nrm * 0.6 + unit(-ez * 0.85 + tan * 0.5) * 5.2, 0.36, 0.24, C["SCAB"],
               k=0.05)  # the empty scabbard
    f.head()
    soft_eyes(sc, f)
    f.brows(C["BEARD"], 1.2)
    f.hair("short", C["HAIR"])
    f.beard("full", C["BEARD"], 0.9)
    tricorn(sc, f, C["HAT"], trim=C["TAPE"])
    return f


# ---------------------------------------------------------------- the captain (f)
CF = dict(SKIN="#eac4a6", HAIR="#6a2e1a", SHIRT="#e2dacb", COAT="#243a30", CUFF="#3e2e22", BREECH="#8a7a5a",
          BOOT="#3a281c", SASH="#5a2438", HAT="#2a241e", BALDRIC="#3a281c", SCAB="#2e2218", BUTTON="#8c8a84")


def pirate_captain_f(sc):
    """Side-on like a duellist, a young captain levels a pistol at arm's length, sighting along it, her other hand
    on the hilt of her sheathed sword. A fitted bottle-green coat with brown cuffs, a wine sash with a second
    pistol in it, buff breeches and tall bucket-topped boots, a rakishly cocked tricorn over a long auburn braid,
    freckles."""
    C = CF
    materials(sc)
    paints(sc, C, leather=("BOOT", "BALDRIC", "SCAB"), metal=("BUTTON",))
    deck_base(sc, seed=22, angle=0.9)
    drop, w = 1.4, 0.88
    legs = stance(drop, w, (((-1.4, -3.4, 4.1), (-0.2, -1, 0.2), (-0.2, -1, 0)),
                            ((2.7, 2.6, 4.1), (0.6, -0.6, 0.1), (0.9, -0.45, 0))), female=True)
    f = Figure(sc, C["SKIN"], build="slim", female=True, drop=drop, lean=-0.04, twist=0.75, head_turn=-0.62,
               head_tilt=0.02, nose=0.92, eye="#3e2c1c")
    for side, (kn, an, ft) in zip((R, L), legs):
        f.leg(side, kn, an, foot=ft)
    f.trousers(C["BREECH"], thick=0.22)
    tall_boots(f, C["BOOT"], height=0.9, top_r=1.2)
    f.torso(colour=C["SHIRT"])
    f.shirt(C["SHIRT"], thick=0.18)
    short_jacket(sc, f, C["COAT"], hem=13.6, gap=(0.35, 1.6), th=0.32, skirt_r=2.9, folds=6, famp=0.2,
                 buttons=C["BUTTON"])
    # the pistol levelled along her line of sight
    d = unit(np.array([-0.12, -1, 0.04]))
    g = unit(np.array([0, 0, 1.0]) + d * 0.3)
    g = unit(g - d * np.dot(g, d))
    gR = f.J["shoulderR"] + d * 5.6 - g * 1.1
    grip_on(f, R, gR, g, np.cross(g, d) * -1, pole=(-1, 0.3, -1))
    fr = sash(sc, f, C["SASH"], z=17.6, side=R, back=1.2, tails=(2.6, 2.0))
    tuck_pistol(sc, fr, 0.35, tilt=-0.2)
    front, back = baldric(sc, f, C["BALDRIC"], over=R, width=0.6)
    p, nrm, tan, ez = sash_spot(fr, 1.35)
    ds = unit(-ez * 0.75 + tan * 0.65 + nrm * 0.1)
    gh = sheathed(sc, p + nrm * 0.55 - ez * 0.2, ds, nrm, L=5.4, leather=C["SCAB"])
    grip_on(f, L, gh, -ds, nrm * -1 + ez * 0.3, pole=(1, 0.3, -0.6))
    jacket_sleeves(f, C["COAT"], shirt=C["SHIRT"], to=0.72, cuff=C["CUFF"], th=0.3, cuff_r=0.26, cuff_len=0.2)
    flintlock(sc, f.J["gripR"], g, d, s=1.55)
    f.head()
    soft_eyes(sc, f)
    f.brows(C["HAIR"], 0.75)
    f.hair("braid", C["HAIR"], length=1.1)
    tricorn(sc, f, C["HAT"], cock=0.35)
    return f


# ---------------------------------------------------------------- the first mate (m)
MM = dict(SKIN="#d2a67c", HAIR="#141210", JACKET="#283040", SHIRT="#b8ae98", SLOPS="#5a4a38", SHOE="#2a2018",
          SASH="#1e1e22", SCAR="#e2bc98", SCARF="#5a2420")


def pirate_mate_m(sc):
    """A stocky first mate driving a boarding pike forward in a low lunge, both fists on the shaft, the left foot
    stamped forward; a dark short jacket and brown slops, a black sash with a pistol, a dark red head-cloth, a short
    beard and an old scar down the cheek."""
    C = MM
    materials(sc)
    paints(sc, C, leather=("SHOE",))
    deck_base(sc, seed=23, angle=0.0)
    drop, w = 2.6, 1.14
    legs = stance(drop, w, (((-2.6, 4.8, 4.1), (-0.3, -1, -0.1), (-0.6, -1, 0)),
                            ((2.4, -5.0, 4.1), (0.3, -1, 0.3), (0.2, -1, 0))))
    f = Figure(sc, C["SKIN"], build="muscular", drop=drop, lean=0.3, twist=-0.35, head_turn=0.35, head_tilt=-0.12,
               nose=0.95, eye="#140e0a")
    for side, (kn, an, ft) in zip((R, L), legs):
        f.leg(side, kn, an, foot=ft)
    slops(sc, f, C["SLOPS"], to=0.3, flare=0.3)
    shoes(f, C["SHOE"])
    f.torso(colour=C["SHIRT"], chest=False)
    f.shirt(C["SHIRT"], thick=0.2)
    short_jacket(sc, f, C["JACKET"], hem=16.6, gap=(0.2, 0.8), th=0.36)
    h = unit(np.array([0.05, -1, 0.14]))
    gR = f.J["shoulderR"] + rot(f, (-0.6, -1.9, -4.1))
    h = unit(np.array([0.22, -1, 0.14]))
    gL = gR + h * 4.4
    take(f, gR, gL, poleR=(-1, 0.4, -0.6), poleL=(1, -0.2, -1))
    jacket_sleeves(f, C["JACKET"], shirt=C["SHIRT"], to=0.7, th=0.34)
    boarding_pike(sc, gR - h * 2.6, gL + h * 9.5)
    fr = sash(sc, f, C["SASH"], z=17.4, side=L, back=0.8, tails=(2.4, 1.9))
    tuck_pistol(sc, fr, -0.5)
    f.head()
    soft_eyes(sc, f)
    f.brows(C["HAIR"], 1.0)
    f.hair("short", C["HAIR"])
    f.beard("short", C["HAIR"], 0.8)
    scar(sc, f, [(0.4, -1.5, -0.15), (0.75, -1.3, -0.5), (1.0, -1.0, -0.85)], C["SCAR"])
    head_scarf(sc, f, C["SCARF"])
    return f


# ---------------------------------------------------------------- the first mate (f)
MF = dict(SKIN="#68432e", HAIR="#1a1210", SHIRT="#cfc4ac", VEST="#4a3424", SLOPS="#4a525a", SHOE="#2a2018",
          SASH="#7a3a22", SCARF="#a8562a", ROPE=HEMP)


def pirate_mate_f(sc):
    """A powerful first mate striding in with a belaying pin swung up to club, the left fist reaching to seize a
    collar, a coil of rope slung over her shoulder. Rolled shirt sleeves under a leather waistcoat, blue-grey slops,
    a rust sash with a pistol, a head-scarf knotted at the nape."""
    C = MF
    materials(sc)
    paints(sc, C, leather=("SHOE", "VEST"))
    deck_base(sc, seed=24, angle=-0.6)
    drop, w = 1.3, 1.14
    legs = stance(drop, w, (((-2.4, 3.4, 4.1), (-0.2, -1, 0.0), (-0.4, -1, 0)),
                            ((2.0, -3.6, 4.1), (0.25, -1, 0.25), (0.2, -1, 0))), female=True)
    f = Figure(sc, C["SKIN"], build="muscular", female=True, drop=drop, lean=0.16, twist=-0.32, head_turn=0.3,
               head_tilt=-0.04, nose=1.05, eye="#1a100a")
    for side, (kn, an, ft) in zip((R, L), legs):
        f.leg(side, kn, an, foot=ft)
    slops(sc, f, C["SLOPS"], to=0.3)
    shoes(f, C["SHOE"])
    f.torso(colour=C["SHIRT"])
    f.shirt(C["SHIRT"], thick=0.2)
    short_jacket(sc, f, C["VEST"], hem=16.8, gap=(0.25, 0.6), th=0.52, collar=False, buttons="#8c8a84")
    h = unit(rot(f, (0.15, 0.6, 0.78)))
    gR = f.J["shoulderR"] + rot(f, (-0.9, 0.7, 4.6))
    grip_on(f, R, gR, h, rot(f, (0.8, -0.5, 0)), pole=(-1, 0.3, -0.3))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (0.2, -5.2, -0.6)), unit(rot(f, (-0.1, -1, 0.1))),
               rot(f, (-1, 0, 0.2)), "fist", pole=(1, 0.3, -1))
    for sd in (R, L):
        f.sleeve(sd, C["SHIRT"], thick=0.2, to=0.45, cuff=C["SHIRT"])
    vest_armholes(sc, f, C["VEST"], th=0.62, inset=-0.5)  # the raised arm swings the sleeve cap over the back
    belaying_pin(sc, f.J["gripR"], h)
    fr = sash(sc, f, C["SASH"], z=17.5, side=R, back=0.4, tails=(2.6, 2.0))
    tuck_pistol(sc, fr, 0.5, tilt=-0.25)
    # a coil of rope slung from the left shoulder across to the right hip
    top, low = f.t(1.4, 0.3, 25.0), f.t(-2.3, 0.15, 17.2)
    c = (top + low) / 2
    u = unit(top - low)
    ex, ez, fw = torso_axes(f, 21.0)
    n = unit(np.cross(u, fw))
    for o in (-0.5, -0.17, 0.17, 0.5):
        sc.torus(c + n * o, n, np.linalg.norm(top - low) / 2 + 0.1 + 0.08 * o, 0.27, Rv=2.5 + 0.1 * o, u=u,
                 colour=C["ROPE"], k=0.03, sharp=0.95, noise=(0.04, 10, 0))
    f.head()
    soft_eyes(sc, f)
    f.brows(C["HAIR"], 0.9)
    f.hair("short", C["HAIR"])
    head_scarf(sc, f, C["SCARF"])
    return f


# ---------------------------------------------------------------- the lookout
LO = dict(SKIN="#a06a46", HAIR="#151210", SHIRT="#c8bfa8", JERKIN="#6a5a40", SLOPS="#7a7462", BAND="#7a3a26",
          MAST="#5e4a36", HOOP=IRON)


def pirate_lookout(sc):
    """The lookout at the masthead, braced with the right palm flat on the mast, the left hand holding a spyglass to
    the eye and sweeping the horizon off the bow. Lean and long-limbed, barefoot, a loose linen shirt and a leather
    jerkin, canvas slops, a cloth band round the brow and a long braid down the back."""
    C = LO
    materials(sc)
    paints(sc, C, leather=("JERKIN",), satin=("MAST",))
    deck_base(sc, seed=25, angle=1.2)
    mc = np.array([-4.9, 1.9, 3.0])  # the mast, iron-hooped, rising beside him on his right
    sc.capsule(mc, mc + [0.2, 0.3, 28.0], 1.55, 1.35, C["MAST"], k=0.1, noise=(0.02, 7, 1))
    for z in (8.0, 15.0, 27.0):
        sc.torus(mc + [0.2 * z / 28, 0.3 * z / 28, z], (0.007, 0.011, 1), 1.55 - 0.2 * z / 28, 0.16, colour=C["HOOP"],
                 k=0.04)
    sc.box(mc + [1.5, 0.0, 9.5], (0.25, 0.35, 1.1), 0.1, C["MAST"], k=0.1)  # a cleat
    sc.ellipsoid(mc + [0.2, 0.3, 28.0], (1.6, 1.6, 0.6), C["MAST"], k=0.2)  # the mast cap
    drop, w = 0.6, 0.88
    legs = stance(drop, w, (((-2.4, 0.6, 4.1), (-0.3, -1, 0), (-0.5, -1, 0)),
                            ((2.0, -1.8, 4.1), (0.3, -1, 0.1), (0.2, -1, 0))))
    f = Figure(sc, C["SKIN"], build="slim", drop=drop, lean=0.1, twist=0.15, head_turn=0.3, head_tilt=-0.06,
               nose=1.0, eye="#160e08")
    for side, (kn, an, ft) in zip((R, L), legs):
        f.leg(side, kn, an, foot=ft, grounded=False)
        bare_foot(f, side, C["SKIN"])
    slops(sc, f, C["SLOPS"], flare=0.35)
    f.torso(colour=C["SHIRT"], chest=False)
    f.shirt(C["SHIRT"], thick=0.26, noise=(0.04, 4, 0))
    short_jacket(sc, f, C["JERKIN"], hem=17.0, gap=(0.5, 0.9), th=0.44, collar=False)
    # palm on the mast at head height
    z_ = 24.5
    axis = mc + np.array([0.2, 0.3, 28.0]) * (z_ - 3.0) / 28.0
    toward = unit((axis - f.J["shoulderR"]) * (1, 1, 0))
    q = axis - toward * (1.55 - 0.2 * z_ / 28)
    place_hand(f, R, q + toward * 0.3, unit(np.array([0, -0.3, 1.0])), toward, "open", pole=(-1, 0.2, -1))
    # spyglass to the left eye
    hc = f.J["head"]
    look = unit(f.hp(0.3, -1, 0.08) - hc)
    eye = f.hp(0.52, -1.85, 0.0)
    gL = eye + look * 2.7 - np.array([0, 0, 0.1])
    grip_on(f, L, gL, look, np.array([-0.6, 0.0, -0.8]), pole=(1, 0.1, -0.8))
    for sd in (R, L):
        f.sleeve(sd, C["SHIRT"], thick=0.28, to=0.85, cuff=C["SHIRT"], flare=0.15)
    vest_armholes(sc, f, C["JERKIN"], th=0.44)
    spyglass(sc, eye + look * 0.15, look, L=6.4)
    f.head()
    soft_eyes(sc, f)
    f.brows(C["HAIR"], 0.8)
    f.hair("short", C["HAIR"])
    queue(sc, f, C["HAIR"], length=4.2, tie=C["BAND"])
    hp = f.hp
    sc.torus(hp(0, 0.15, 0.65), unit(f.hp(0, 0.3, 1) - hc), 1.66, 0.2, Rv=1.9, colour=C["BAND"], k=0.08,
             noise=(0.02, 10, 0))
    return f


# ---------------------------------------------------------------- the cook
CK = dict(SKIN="#946240", HAIR="#141010", SHIRT="#8a8a82", APRON="#b4a88c", SLOPS="#5a4a38", SHOE="#2a2018",
          RAG="#7a4a34", POT="#2e2c2a", STEW="#5a3e24", BRICK="#7a4a36", MORTAR="#6a5444", EMBER="#5e2418",
          GRIME="#6a5a44")


def pirate_cook(sc):
    """The ship's cook at his galley hearth, stirring the great iron pot with a ladle in one hand and brandishing
    a cleaver in the other, shouting the crew away. Heavy and bald, a thick moustache, a grimy apron over rolled
    shirt sleeves and slops, a rag round his neck, a knife thrust in his apron strings."""
    C = CK
    materials(sc)
    paints(sc, C, leather=("SHOE",), metal=("POT",), gloss=("STEW",))
    deck_base(sc, seed=26, angle=0.2)
    hb = np.array([3.4, -4.4, 5.8])  # the brick hearth, the pot on top (figure part: they stand proud)
    sc.box(hb, (2.1, 2.0, 2.8), 0.2, C["BRICK"], k=0.1, noise=(0.03, 5, 0))
    for z in (4.2, 5.6, 7.0):
        sc.box(hb + [0, 0, z - 5.8], (2.15, 2.05, 0.05), 0.03, C["MORTAR"], k=0.03)
    sc.box(hb + [0, -2.0, -1.4], (1.0, 0.25, 0.7), 0.15, C["EMBER"], k=0.05)  # the firebox mouth
    pc = hb + [0, 0, 2.8]
    sc.cylinder(pc + [0, 0, 1.5], (0, 0, 1), 1.75, 1.5, 0.3, C["POT"], k=0.1)
    sc.torus(pc + [0, 0, 3.0], (0, 0, 1), 1.75, 0.16, colour=C["POT"], k=0.05)
    for s_ in (-1, 1):
        sc.torus(pc + [s_ * 1.85, 0, 2.6], (0, 1, 0), 0.35, 0.1, colour=C["POT"], k=0.03)
    sc.cylinder(pc + [0, 0, 2.75], (0, 0, 1), 1.6, 0.06, 0.03, C["STEW"], k=0.02)
    drop, w = 0.6, 1.22
    legs = stance(drop, w, (((-2.6, 0.6, 4.1), (-0.3, -1, 0), (-0.45, -1, 0)),
                            ((2.2, -0.9, 4.1), (0.4, -1, 0.1), (0.3, -1, 0))))
    f = Figure(sc, C["SKIN"], build="heavy", drop=drop, lean=0.12, twist=-0.3, head_turn=0.15, head_tilt=-0.12,
               nose=1.2, eye="#160e08")
    for side, (kn, an, ft) in zip((R, L), legs):
        f.leg(side, kn, an, foot=ft)
    slops(sc, f, C["SLOPS"], to=0.32, flare=0.35)
    shoes(f, C["SHOE"])
    f.torso(colour=C["SHIRT"])
    f.shirt(C["SHIRT"], thick=0.22)
    apron(sc, f, C["APRON"], hem=10.8, waist=18.0, r0=3.1, bib_z=20.6, bib_out=2.05, tilt=True, noise=(0.04, 4, 0))
    # ladle into the pot (left), cleaver brandished (right)
    bowl = pc + np.array([-0.4, 0.3, 2.6])
    gL = f.J["shoulderL"] + rot(f, (0.6, -2.8, -5.2))
    hl = unit(gL - bowl)
    grip_on(f, L, gL, hl, np.array([-0.6, 0.3, -0.7]), pole=(1, 0.4, -0.6))
    gR = f.J["shoulderR"] + rot(f, (-1.6, -1.6, 2.2))
    hc_ = unit(rot(f, (-0.1, -0.15, 1)))
    grip_on(f, R, gR, hc_, rot(f, (0.7, -0.6, 0)), pole=(-1, 0.3, -0.6))
    for sd in (R, L):
        f.sleeve(sd, C["SHIRT"], thick=0.22, to=0.4, cuff=C["SHIRT"])
    sc.capsule(bowl, gL + hl * 0.5, 0.16, 0.18, IRON, k=0.03)
    sc.sphere(bowl, 0.55, IRON, k=0.05)
    cleaver(sc, f.J["gripR"], hc_, rot(f, (0, -1, 0)), L=3.0, W=1.8, steel=STEEL, edge=STEEL_LT, handle=WOOD_DK,
            rivet=PEWTER)
    # galley grime on the apron, a knife in the apron strings
    with sc.detail(0.08):
        rng = np.random.default_rng(6)
        for _ in range(9):
            p = f.t(rng.uniform(-1.8, 1.8), -6, rng.uniform(12.0, 20.5))
            q = sc.surface(p, (0, 1, 0), reach=8)
            if q is not None:
                sc.ellipsoid(q + [0, 0.02, 0], (rng.uniform(0.2, 0.45), 0.06, rng.uniform(0.2, 0.5)), C["GRIME"],
                             k=0.03, sharp=1.0)
    ex, ez, fw = torso_axes(f, 18.0)
    q = sc.surface(f.t(-1.4, -6, 18.0), fw * -1, reach=8)
    if q is not None:
        knife(sc, q + fw * 0.05 + ez * 0.7, unit(ez - ex * 0.3), fw, L=2.0)
    f.head()
    soft_eyes(sc, f)
    f.brows(C["HAIR"], 1.3)
    f.beard("moustache", C["HAIR"])
    sc.torus(f.J["neck"] + ez * 0.75, unit(ez + fw * 0.3), 1.1, 0.36, Rv=1.0, u=ex, colour=C["RAG"], k=0.12,
             noise=(0.04, 7, 2))
    return f


# ---------------------------------------------------------------- the sea-witch
HX = dict(SKIN="#3a2418", HAIR="#8e8a84", BROW="#55514c", COAT="#4e5448", DRESS="#3a3030", SHIRT="#6a4a3a", SCARF="#26304a",
          SASH="#5a4630", CORD="#8a7a5a", SHELL="#d8ccb0", BONE="#d0c4a6", GLOW="#62e8b0", PATCH="#5e5848")


def pirate_hexer(sc):
    """The ship's sea-witch stepping forward into the wind, a lantern of sea-green witch-light held high before her,
    a knotted wind-cord streaming from her other hand. An old, patched sailcloth coat over a long dark skirt, a
    head-cloth over grey locs, shells and bones on cords at her neck and hanging from her sash, bare feet."""
    C = HX
    materials(sc)
    paints(sc, C, gloss=("SHELL",))
    sc.material("glow", C["GLOW"])
    deck_base(sc, seed=27, angle=-0.9)
    drop, w = 0.35, 0.88
    legs = stance(drop, w, (((-1.3, 0.9, 4.1), (-0.2, -1, 0), (-0.3, -1, 0)),
                            ((1.1, -0.4, 4.1), (0.2, -1, 0.1), (0.15, -1, 0))), female=True)
    f = Figure(sc, C["SKIN"], build="slim", female=True, drop=drop, lean=0.1, twist=0.2, head_turn=-0.1,
               head_tilt=0.0, nose=1.1, eye="#1a120c")
    for side, (kn, an, ft) in zip((R, L), legs):
        f.leg(side, kn, an, foot=ft, grounded=False)
        bare_foot(f, side, C["SKIN"])
    skirt(sc, f, 18.4, 4.3, 2.25, 4.4, C["DRESS"], folds=8, famp=0.3, k=0.4, noise=(0.04, 4, 0))
    f.torso(colour=C["SHIRT"])
    f.shirt(C["SHIRT"], thick=0.2)
    short_jacket(sc, f, C["COAT"], hem=8.5, gap=(0.5, 1.6), th=0.38, skirt_r=4.1, folds=8, famp=0.35, collar=True)
    # lantern high before her (left), wind-cord streaming from the right
    gL = f.J["shoulderL"] + rot(f, (-0.5, -4.9, 2.2))
    grip_on(f, L, gL, np.array([1.0, 0, 0]), np.array([0, 0, -1.0]), pole=(1, 0.3, -0.8))
    gR = f.J["shoulderR"] + rot(f, (-2.2, 1.6, -4.6))
    grip_on(f, R, gR, np.array([0, 0, 1.0]), np.array([1.0, 0, 0]), pole=(-1, 0.4, -0.3))
    jacket_sleeves(f, C["COAT"], shirt=C["SHIRT"], to=0.7, th=0.32, cuff_r=0.22, cuff_len=0.2)
    lantern(sc, f.J["gripL"], C["GLOW"])
    g = f.J["gripR"]
    pts = [g + [0, 0, -0.2], g + [-1.1, 0.9, -0.3], g + [-2.0, 2.1, 0.1], g + [-3.0, 3.0, -0.2],
           g + [-3.8, 4.2, 0.2], g + [-4.4, 5.3, -0.2], g + [-4.7, 6.2, 0.1]]
    cord(sc, pts, C["CORD"], r=0.15, knots=(1, 2, 3, 4, 5), knot_r=0.29)
    shell_charm(sc, pts[-1] + [-0.1, 0.2, -0.45], (0, 0.3, -1), 1.0, C["SHELL"])
    fr = sash(sc, f, C["SASH"], z=17.6, side=R, back=0.2, tails=(3.6, 3.0))
    for i, a in enumerate((0.5, 0.9, 1.3)):  # charms hanging from the sash on her left
        p, nrm, tan, ez = sash_spot(fr, a, dz=-0.3)
        e = p + nrm * 0.5 - ez * (1.2 + 0.4 * i)
        cord(sc, [p + nrm * 0.35, e], C["CORD"], r=0.11)
        (shell_charm if i % 2 == 0 else bone_charm)(sc, e - ez * 0.35, -ez, 1.0, C["SHELL"] if i % 2 == 0 else C["BONE"])
    # a necklace of shells and small bones on the chest
    ex, ez, fw = torso_axes(f, 22.0)
    for i, t in enumerate(np.linspace(-1, 1, 5)):
        q = sc.surface(f.t(t * 0.95, -6, 22.6 - 1.0 * (1 - t * t)), -fw, reach=8)
        if q is not None:
            (shell_charm if i % 2 == 0 else bone_charm)(sc, q + fw * 0.2, -ez, 0.75,
                                                        C["SHELL"] if i % 2 == 0 else C["BONE"])
    patch(sc, f.t(-1.6, 1.0, 12.5), (-0.5, -0.9, 0), (0.6, 0.55), C["PATCH"])
    patch(sc, f.t(1.4, 1.0, 20.0), (0.2, 1.0, 0), (0.55, 0.5), C["PATCH"])
    f.head()
    soft_eyes(sc, f)
    f.brows(C["BROW"], 0.8)
    f.hair("long", C["HAIR"], length=0.9)
    head_scarf(sc, f, C["SCARF"], tails=False)
    return f


# ---------------------------------------------------------------- the salty dog
SD = dict(SKIN="#e2ae90", HAIR="#d8d4cc", JACKET="#5a4e3e", SHIRT="#7a8aa0", SLOPS="#3e3a34", SHOE="#2a2018",
          HAT="#2a2824", BELT="#2e2218", RUDDY="#d08a74")


def pirate_salty(sc):
    """An old tar on his peg leg, leaning back at his ease with a cutty pipe clamped in his teeth and his knife out,
    a grey parrot on his shoulder. Weather-beaten and ruddy, a white beard, a tarred round hat, a faded brown
    jacket over a blue check shirt, tarred slops, a broad belt."""
    C = SD
    materials(sc)
    paints(sc, C, leather=("SHOE", "BELT"))
    deck_base(sc, seed=28, angle=0.5)
    drop, w = 0.7, 0.88
    legs = stance(drop, w, (((-2.1, 1.6, 4.1), (-0.3, -1, 0.1), (-0.4, -1, 0)),
                            ((2.2, -2.8, 4.1), (0.1, -1, 0.1), (0.2, -1, 0))))
    f = Figure(sc, C["SKIN"], build="slim", drop=drop, lean=-0.06, twist=0.18, head_turn=-0.3, head_tilt=-0.05,
               nose=1.25, eye="#4a5a68")
    kn, an, ft = legs[0]
    f.leg(R, kn, an, foot=ft)
    kL = np.array(legs[1][0]) + np.array([0, 0, 0.2])
    peg_leg(sc, f, L, kL, np.array([2.3, -3.2, 3.15]), C["SKIN"])
    slops(sc, f, C["SLOPS"], to=0.28, flare=0.3)
    f.foot(R, C["SHOE"], 1.06)
    f.torso(colour=C["SHIRT"])
    f.shirt(C["SHIRT"], thick=0.2)
    short_jacket(sc, f, C["JACKET"], hem=16.2, gap=(0.35, 1.0), th=0.34, buttons="#4a3e30")
    f.belt(17.4, C["BELT"], IRON, thick=0.38)
    # knife low in the right hand, left thumb hooked in the belt
    hk = unit(rot(f, (-0.1, -1, 0.35)))
    gR = f.J["shoulderR"] + rot(f, (-0.6, -3.2, -5.2))
    grip_on(f, R, gR, hk, rot(f, (1, 0, 0)), pole=(-1, 0.5, -0.4))
    hand_on_hip(f, L, z=17.6)
    jacket_sleeves(f, C["JACKET"], shirt=C["SHIRT"], to=0.76, th=0.3)
    knife(sc, f.J["gripR"], hk, rot(f, (0, 0, -1)), L=2.4)
    patch(sc, f.t(-2.0, -1, 21.5), (-0.8, -0.6, 0), (0.5, 0.45), "#4a4034")
    f.head()
    soft_eyes(sc, f)
    f.brows(C["HAIR"], 1.4)
    f.hair("short", C["HAIR"])
    f.beard("full", C["HAIR"], 0.85)
    queue(sc, f, C["HAIR"], length=2.0, tie=C["BELT"])
    with sc.detail(0.06):  # sun-reddened nose and cheeks
        hc = f.J["head"]
        for x, z in ((0, -0.4), (0, -0.55), (-0.8, -0.35), (0.8, -0.35), (-0.7, -0.5), (0.7, -0.5)):
            dd = unit(f.hp(x, -2, z) - hc)
            q = sc.surface(hc + dd * 4, -dd, reach=4)
            if q is not None:
                sc.point(q, C["RUDDY"], 1.0)
    clay_pipe(sc, f)
    slouch_hat(sc, f, C["HAT"], brim=2.75, droop=0.07, wave=0.14, crown=0.95)
    sh = f.J["shoulderL"]
    q = sc.surface(sh + np.array([-0.1, 0.1, 4.0]), (0, 0, -1), reach=5)
    parrot(sc, (q if q is not None else sh + [0, 0, 1.0]) - np.array([0, 0, 0.1]), rot(f, (0.2, -1, 0)), s=1.15)
    return f


# ---------------------------------------------------------------- the dread pirate
DR = dict(SKIN="#b48a62", HAIR="#141212", COAT="#1c1c1e", SHIRT="#4e4c48", WAIST="#3e1a1a", BREECH="#1a1a1a",
          BOOT="#161414", HAT="#161616", MASK="#2a2826", RIBBON="#4a1618", BAND="#3a3a3a", SCAR="#d0aa86")


def pirate_dread(sc):
    """The dread pirate walking slowly in, head lowered, face lost between a broad black hat and a dark scarf drawn
    over nose and mouth; a cutlass trailing low in one hand, a pistol hanging in the other, and four more pistols
    slung on crossed ribbons over a long black coat. Tall boots, a dark red waistcoat, long black hair."""
    C = DR
    materials(sc)
    paints(sc, C, leather=("BOOT",), satin=("RIBBON",))
    deck_base(sc, seed=29, angle=-0.3)
    drop, w = 0.9, 1.14
    legs = stance(drop, w, (((-1.8, -3.2, 4.1), (-0.2, -1, 0.2), (-0.2, -1, 0)),
                            ((2.0, 2.8, 4.1), (0.3, -1, 0.0), (0.3, -1, 0))))
    f = Figure(sc, C["SKIN"], build="muscular", drop=drop, lean=0.08, twist=0.15, head_turn=-0.1, head_tilt=0.36,
               nose=1.1, eye="#120c08")
    for side, (kn, an, ft) in zip((R, L), legs):
        f.leg(side, kn, an, foot=ft)
    f.trousers(C["BREECH"], thick=0.22)
    tall_boots(f, C["BOOT"], height=0.88, top_r=1.25)
    f.torso(colour=C["SHIRT"], chest=False)
    f.shirt(C["SHIRT"], thick=0.2)
    short_jacket(sc, f, C["WAIST"], hem=16.2, gap=(0.15, 0.45), th=0.24, collar=False, buttons="#5a5a58")
    short_jacket(sc, f, C["COAT"], hem=9.6, gap=(1.1, 2.6), th=0.48, skirt_r=3.7, folds=8, famp=0.32)
    # crossed bandolier ribbons with two pistols each
    for over in (R, L):
        s = sgn(over)
        path = [(s * (1.7 - 3.9 * t), 24.4 - 7.4 * t) for t in np.linspace(0, 1, 7)]
        pts = ribbon(sc, f, path, 0.55, C["RIBBON"], hang=False, thick=0.1)
        ribbon(sc, f, path, 0.55, C["RIBBON"], back=True, hang=False, thick=0.1)
        sc.capsule(f.J["shoulder" + over] + [0, 0.1, 0.75], f.J["shoulder" + over] + [s * 0.3, 0.1, 0.55], 0.3, None,
                   C["RIBBON"], k=0.2)
        ex, ez, fw = torso_axes(f, 21.0)
        for i in (1, 5):
            if i < len(pts):
                hang_pistol(sc, pts[i], fw + ex * s * 0.25, -ez + ex * s * 0.15, s=1.25)
    # cutlass trailing low (right), pistol hanging (left)
    h = unit(rot(f, (-0.25, -0.75, -0.6)))
    gR = f.J["shoulderR"] + rot(f, (-0.4, -1.3, -6.0))
    grip_on(f, R, gR, h, rot(f, (1, 0, 0)), pole=(-1, 0.5, -0.3))
    d = unit(rot(f, (0.1, -0.45, -0.9)))
    g = unit(rot(f, (0, -1, 0.5)))
    g = unit(g - d * np.dot(g, d))
    gL = f.J["shoulderL"] + rot(f, (0.4, -0.8, -6.1))
    grip_on(f, L, gL, g, rot(f, (-1, 0, 0)), pole=(1, 0.5, -0.3))
    jacket_sleeves(f, C["COAT"], shirt=C["SHIRT"], to=0.74, th=0.4, cuff_r=0.3, cuff_len=0.24)
    cutlass(sc, f.J["gripR"], h, rot(f, (0, -0.4, -1)), L=6.6)
    flintlock(sc, f.J["gripL"], g, d, s=1.5)
    f.head()
    soft_eyes(sc, f)
    f.brows(C["HAIR"], 1.3)
    f.hair("long", C["HAIR"], length=0.9)
    scar(sc, f, [(-0.3, -1.7, 1.0), (-0.55, -1.7, 0.4), (-0.75, -1.55, -0.1)], C["SCAR"])
    hp = f.hp
    hc, up, fwd, x = _hf(f)
    with sc.dense(1.4):  # the scarf drawn up over nose and mouth, wound round the neck
        sc.ellipsoid(hp(0, -0.3, -1.0), (1.62, 1.82, 1.3), C["MASK"], sharp=0.95, k=0.12, noise=(0.035, 6, 0),
                     clip=(up, hp(0, 0, -0.3)), clipk=0.06)
        sc.torus(f.J["neck"] + np.array([0, 0, 0.6]), (0, 0.15, 1), 1.05, 0.38, Rv=1.0, colour=C["MASK"], k=0.2,
                 noise=(0.035, 6, 2))
    slouch_hat(sc, f, C["HAT"], brim=3.4, droop=0.09, wave=0.18, band=C["BAND"], crown=1.2)
    return f


PIRATES = {"pirate_deckhand": pirate_deckhand, "pirate_captain_m": pirate_captain_m,
           "pirate_captain_f": pirate_captain_f, "pirate_mate_m": pirate_mate_m, "pirate_mate_f": pirate_mate_f,
           "pirate_lookout": pirate_lookout, "pirate_cook": pirate_cook, "pirate_hexer": pirate_hexer,
           "pirate_salty": pirate_salty, "pirate_dread": pirate_dread}
