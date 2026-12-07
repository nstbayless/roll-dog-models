"""The deep-wood fae: pine and cedar folk who half-remember a war from aeons ago and have grown it back wrong.
  fae_bean_sidhe   the wailing woman, shroud and white hair streaming, on a flight stand
  fae_elk_knight   a druidic knight on a bull elk; not quite a person: a bark mask with nothing behind it but amber light
  fae_knight       the same knight on foot
  fae_grenade_fairy a fern-army fairy on a flight stand, straining to haul an acorn bomb bigger than she is
  fae_owl_wizard   elk-antlered owl-headed wizard calling something up out of a whirl of leaves (what, unclear)
  fae_fern_*       antlered fern-soldier women with wooden copies of modern weapons:
                   sword, bow (longbow), rifle, rocket (a hollow log, a pinecone warhead), bramble (cedar
                   flamethrower spraying tangled brambles)
Shared pieces: fae_base, antlers, frond, fern_soldier, pinecone_helmet, kit; weapons cedar_sword, longbow,
wood_rifle, log_launcher, bramble_thrower. See GUIDE.md."""
import numpy as np

from body import Figure, base, sgn, R, L, flight_stand, scale_joints
from monsters import Frame
from scene import unit, shade, perp_frame, rot_point
from characters2 import std_material, legs, _beast_fig
from squad import place_hand, hold, KNEEL, KNEEL_DROP
from marines import aim_dir, rot, shouldered, hip_ready, STRIDE, BRACED, LUNGE, CROUCH
from horde import hold_shaft
from specialists import wisp, WISPS

PINE, PINE_DK, NEEDLE = "#3e5c32", "#2a4224", "#2c4a26"
CEDAR, CEDAR_LT, CEDAR_DK = "#9a5a36", "#c4845a", "#6a3a22"
BARK, BARK_LT = "#4a3424", "#6e5238"
MOSS, FERN, FERN_LT, LICHEN = "#5a7a2e", "#5a8a32", "#8ab04a", "#a8b890"
ANTLER, AMBER, BERRY, CONE = "#d8c8a4", "#f0a020", "#9a1830", "#7a4a2a"
FAE_SKIN = ("#c8b088", "#a88a64", "#b8a27c", "#8e7656", "#c0a684")  # (unused by soldiers: no skin may show)
# no skin shows on a fern soldier: what the rig would draw as skin (hands, wrists, neck) is gloves and wrappings
GLOVES = ("#4e3826", "#62442e", "#9c9a96", "#56402c", "#8a7a64")  # bark leather, cedar leather, gauze wrap, ...


def no_skin(sc, seed):
    """The rig's skin colour for a fern soldier: a glove/wrapping colour, with a non-skin material."""
    return GLOVES[seed % len(GLOVES)]


def gloved(sc, f):
    """Give the rig's 'skin' a glove/wrap material (call right after Figure(), which registers it as skin)."""
    sc.material("matte" if f.skin in (GLOVES[2], GLOVES[4]) else "leather", f.skin)


def wrist_wraps(sc, f):
    """Wrappings where glove meets sleeve: a few turns of nightgown gauze or bark strip round each wrist."""
    fr = 0.62 * f.m ** 0.8 + 0.2
    for k_, sd in enumerate((R, L)):
        if "wrist" + sd not in f.J or "elbow" + sd not in f.J:
            continue
        w, e = f.J["wrist" + sd], f.J["elbow" + sd]
        ax = unit(w - e)
        col = (GAUZE, BARK_LT, GAUZE_DK)[(getattr(f, "_seed", 0) + k_) % 3]
        for t in (0.0, 0.45):
            sc.torus(w - ax * t, ax, fr * 0.78, 0.17, colour=col, k=0.06, noise=(0.03, 7, 0))
GAUZE, GAUZE_DK, BRAMBLE, THORN = "#9c9a96", "#7e7c78", "#4a2a30", "#c8b898"  # ash and dove grey nightgown
GAUZE_MD, GAUZE_TIP = "#8c8a86", "#bcbab4"  # a mid grey for some scraps, off-white for the odd tattered tip
# (rendered matte: in satin the light greys read as white)
LEAF, LEAF_LT = "#24421d", "#2a4a22"  # close greens: an even dark leaf colour, not speckle
GOURD = "#b8a050"
BRONZE, BRONZE_DK, VERDI, DUST ="#84703f", "#6e5c38", "#66704c", "#968660"  # dusty, low-contrast old bronze


def materials(sc):
    std_material(sc)
    sc.material("matte", PINE, PINE_DK, BARK, BARK_LT, MOSS, LICHEN, CONE)
    sc.material("satin", CEDAR, CEDAR_LT, CEDAR_DK, ANTLER, FERN, FERN_LT)
    sc.material("glow", AMBER)
    sc.material("gloss", BERRY)
    sc.material("matte", GAUZE, GAUZE_DK, GAUZE_MD, GAUZE_TIP)
    sc.material("matte", BRAMBLE, THORN)
    sc.material("satin", LEAF, LEAF_LT)
    sc.texture((0.05, 5, 0), PINE, PINE_DK)
    sc.texture((0.06, 3, 1), BARK, BARK_LT)


def fae_base(sc, seed=0, radius=10.5):
    rng = np.random.default_rng(seed + 40)
    base(sc, ground="#4a5634", rock="#6a6a58", grass="#4a7a2a", radius=radius,
         rocks=[(rng.uniform(5, 7) * rng.choice([-1, 1]), rng.uniform(4, 7), 1.3, 1.0, 0.5)],
         tufts=[(-6.5, -5, 5, 1.3), (6, -6, 4, 1.1)])
    with sc.part("base"):
        for i in range(3):  # fallen needles and a pinecone
            a = rng.uniform(0, 2 * np.pi)
            p = np.array([8.2 * np.cos(a), 8.2 * np.sin(a), 3.1])
            for j in range(5):
                b = a + rng.uniform(-1, 1)
                sc.capsule(p, p + (1.0 * np.cos(b), 1.0 * np.sin(b), 0), 0.08, None, "#7a5a32", k=0.03)
        p = np.array([-7.6 if seed % 2 else 7.6, -3.5, 3.5])
        pinecone(sc, p, unit((0.8, 0.2, 0.25)), 1.0)


def pinecone(sc, c, d, s=1.0):
    """A pinecone lying along d: a core with spiralling scales."""
    d = unit(d)
    u, v = perp_frame(d)
    sc.ellipsoid(c, (0.75 * s, 0.75 * s, 1.15 * s), CONE, axes=(u, v), k=0.1 * s)
    for i in range(22):
        t = i / 21
        a = i * 2.4
        r = (0.55 + 0.35 * np.sin(np.pi * t)) * s
        p = c + d * (t - 0.5) * 2.0 * s + (u * np.cos(a) + v * np.sin(a)) * r
        out = unit(u * np.cos(a) + v * np.sin(a))
        sc.ellipsoid(p, (0.32 * s, 0.24 * s, 0.1 * s), shade(CONE, 1.1), axes=(np.cross(out, d), unit(out * 0.5 - d)),
                     k=0.05 * s)


def antlers(sc, c, fwd, up, size=1.0, tines=4, colour=ANTLER, asym=0.15, spread=1.0):
    """A pair of branching antlers rooted at c (the top of the head): beams sweep out, back and up, tines rake forward."""
    fwd, up = unit(fwd), unit(up)
    right = unit(np.cross(fwd, up))
    for k_, s in enumerate((-1, 1)):
        side = right * s
        g = size * (1 + asym * (k_ - 0.5))
        P = [c + side * 0.3 * g,
             c + (side * 1.3 * spread + up * 1.1 - fwd * 0.2) * g,
             c + (side * 2.3 * spread + up * 2.6 - fwd * 0.7) * g,
             c + (side * 2.8 * spread + up * 4.2 - fwd * 1.1) * g,
             c + (side * 2.6 * spread + up * 5.6 - fwd * 1.5) * g]
        rad = [max(r * g ** 0.7, 0.12) for r in (0.34, 0.27, 0.22, 0.17, 0.11)]
        sc.chain(P, rad, colour, k=0.15 * g)
        sc.torus(P[0] + side * 0.1 * g, side, 0.36 * g ** 0.7, 0.12 * g ** 0.7, colour=shade(colour, 0.85), k=0.05,
                 noise=(0.04, 8, 0))  # burr
        for i in range(1, min(tines, 4) + 1):
            b = P[i]
            L_ = (1.5 - 0.15 * i) * g
            tip = b + (fwd * 0.8 + up * 0.75 + side * 0.15 * (i % 2)) * L_
            sc.capsule(b, tip, rad[i] * 0.95, max(0.06, 0.05 * g), colour, k=0.08 * g)


def frond(sc, root, d, up, L, colour=FERN, n=8, curl=0.25):
    """A fern frond: arched rachis with paired leaflets shrinking to the tip."""
    d, up = unit(d), unit(up)
    side = unit(np.cross(d, up))
    pts = [root + d * L * t + up * L * (curl * np.sin(np.pi * t * 0.9) - 0.25 * t * t) for t in np.linspace(0, 1, n)]
    sc.chain(pts, list(np.linspace(0.13, 0.08, n)), shade(colour, 0.8), k=0.05)
    for i, p in enumerate(pts[1:-1], 1):
        t = i / (n - 1)
        w = L * 0.2 * (1 - t) + 0.18
        tang = unit(pts[i + 1] - pts[i - 1])
        for s in (-1, 1):
            sc.ellipsoid(p + side * s * w * 0.6 + tang * 0.08, (w * 0.65, 0.17, 0.07), colour,
                         axes=(side, tang), k=0.06)


# ---------------------------------------------------------------- the fern soldiers
def fern_soldier(sc, seed, stance, drop=0.4, build="slim", lifted=None, **kw):
    materials(sc)
    fae_base(sc, seed)
    f = Figure(sc, no_skin(sc, seed), build=build, female=True, drop=drop, eye=AMBER, nose=0.85,
               lips="#7a4a3a", **kw)
    gloved(sc, f)
    f._seed = seed
    for side, (kn, an, ft) in zip((R, L), stance):
        f.leg(side, kn, an, foot=ft, grounded=(side != lifted))
    if stance is KNEEL:
        sc.ellipsoid(np.array(stance[0][0]) + (0, 1.2, -0.25), (0.8, 2.6, 0.5), PINE, k=0.4)
    f.trousers(LEAF, thick=0.24)
    if lifted is None:
        f.boots(BARK, height=0.55, cuff=BARK_LT)
    else:  # the lifted foot gets its boot drawn along the shin instead of planted on the base
        for sd in (R, L):
            kn, an = f.J["knee" + sd], f.J["ankle" + sd]
            top = an + (kn - an) * 0.55
            sc.capsule(an - ((0, 0, 0.3) if sd != lifted else unit(kn - an) * 0.2), top, 0.62, 0.72, BARK, sharp=0.9,
                       k=0.3)
            sc.torus(top, kn - an, 0.74, 0.2, colour=BARK_LT, sharp=1.0, k=0.1)
            if sd == lifted:
                fd = unit(np.cross(unit(kn - an), (1, 0, 0)) * -1)
                sc.ellipsoid(an + fd * 0.9 + unit(an - kn) * 0.3, (0.7, 1.5, 0.6), BARK, axes=((1, 0, 0), fd), k=0.3,
                             sharp=0.9)
            else:
                f.foot(sd, BARK, scale=1.12)
    f.torso(colour=PINE)
    f.shirt(PINE, thick=0.22)
    f.shirt(CEDAR_DK, thick=0.42, noise=(0.07, 5, 1))  # cedar-bark flak vest
    return f


def kit(sc, f, seed=0, fronds=True):
    """Braided-vine belt, acorn-cap pouches, pine-needle epaulettes, fern fronds tucked in."""
    f.belt(17.4, BARK_LT, CEDAR_LT, thick=0.3)
    wrist_wraps(sc, f)
    for x in (-1.6, 1.4):
        q = sc.surface(f.t(x, -5, 16.9), (0, 1, 0))
        p = (q if q is not None else f.t(x, -1.6, 16.9)) + np.array([0, -0.25, 0])
        sc.ellipsoid(p, (0.6, 0.42, 0.62), BARK_LT, k=0.15)
        sc.ellipsoid(p + (0, 0, 0.35), (0.68, 0.5, 0.35), CONE, k=0.08, noise=(0.05, 9, 0))  # acorn-cap flap
    for sd in (R, L):  # pine-needle epaulettes
        sh = f.J["shoulder" + sd]
        for j in range(7):
            a = (j - 3) * 0.28
            out = unit(rot(f, (sgn(sd) * np.cos(a), np.sin(a) * 0.9, -0.55)))
            sc.capsule(sh + (0, 0, 0.75), sh + (0, 0, 0.75) + out * 1.4, 0.13, 0.05, NEEDLE, k=0.05)
    if fronds:  # fronds tucked behind the belt at the back, arching up
        for j, x in enumerate((-1.2, 0.3, 1.4)):
            q = sc.surface(f.t(x, 6, 17.7), (0, -1, 0))
            r0 = (q if q is not None else f.t(x, 1.6, 17.7)) + np.array([0, -0.1, 0])
            frond(sc, r0, (x * 0.3, 0.55, 1.0), (0, 1, 0.2), 3.2 + 0.5 * (j % 2), FERN if j % 2 else FERN_LT)


def bronze_helm(seed, bronze=None):
    """Whether a soldier's helm is old bronze rather than carved cedar: about one in four, deterministic per seed.
    bronze: None = seed-driven, True/False = force."""
    if bronze is not None:
        return bool(bronze)
    h = (int(seed) * 2246822519 + 7 * 3266489917) % 4294967296
    h ^= h >> 15
    return h % 4 == 0


def pinecone_helmet(sc, f, seed=0, tines=3, size=0.62, bronze=None):
    """An ancient, Corinthian-style helm: a close skull cap, long cheek guards sweeping to the jaw, a nasal between
    narrow eye slits lit amber from inside, a T-shaped opening down to the chin, a flared neck guard, a brush crest
    of pine needles on a bark ridge running front to back, antlers rising through the crown. Mostly carved dark
    cedar with pinecone scales on the cheeks; about one in four (bronze_helm) is dusty old bronze instead, dull
    verdigris in the creases and dust on the crown. (The old name is kept so callers don't change.)"""
    hp, hc = f.hp, f.J["head"]  # no face under it: the helm is solid (and painted eyes would bleed through)
    hn = unit(hp(0, 0, 1) - hc)
    fw = unit(hp(0, -1, 0) - hc)
    sd_ = np.cross(fw, hn)  # toward the wearer's left
    brz = bronze_helm(seed, bronze)
    if brz:
        HELM, TRIM = BRONZE, BRONZE_DK
        sc.material("satin", BRONZE, BRONZE_DK)  # low shine; registered here so every caller's model gets it
        sc.material("matte", VERDI, DUST)
    else:
        HELM, TRIM = CEDAR_DK, CEDAR
    with sc.dense(1.6):
        sc.ellipsoid(hp(0, 0.1, 0.35), (1.72, 1.98, 1.95), HELM, k=0.2, noise=(0.03, 7, 1))  # skull cap
        sc.ellipsoid(hp(0, -0.5, -0.95), (1.58, 1.72, 1.42), HELM, k=0.35, noise=(0.03, 7, 1))  # cheek guards
        sc.ellipsoid(hp(0, 1.35, -1.75), (1.62, 0.75, 0.9), HELM, axes=(sd_, unit(-fw * 0.8 - hn * 0.6)), k=0.3)  # neck
        sc.torus(hp(0, 1.55, -2.15), unit(-hn * 0.8 - fw * 0.5), 1.55, 0.13, Rv=0.7, u=sd_, colour=TRIM, k=0.08)
        for x in (-0.62, 0.62):  # eye slits, glowing inside
            sc.box(hp(x, -1.95, 0.1), (0.44, 0.55, 0.1), 0.03, None, axes=(sd_, fw), op="s", k=0.03)
            sc.ellipsoid(hp(x, -1.45, 0.1), (0.42, 0.07, 0.08), AMBER, axes=(sd_, fw), k=0.02, mat="glow")
        sc.box(hp(0, -2.2, -1.55), (0.17, 0.5, 0.78), 0.05, None, axes=(sd_, fw), op="s", k=0.04)  # the opening
        sc.ellipsoid(hp(0, -1.72, -1.55), (0.16, 0.06, 0.72), "#1a120c", axes=(sd_, fw), k=0.02)
        sc.chain([hp(-1.35, -1.4, 0.42), hp(-0.65, -1.86, 0.48), hp(0, -1.95, 0.52), hp(0.65, -1.86, 0.48),
                  hp(1.35, -1.4, 0.42)], [0.11, 0.13, 0.14, 0.13, 0.11], TRIM, k=0.08)  # brow ridge
        sc.capsule(hp(0, -1.94, 0.45), hp(0, -2.12, -0.72), 0.17, 0.14, TRIM, k=0.08)  # nasal
        if brz:
            sc.ellipsoid(hp(0, 0.15, 0.62), (1.6, 1.86, 1.74), DUST, k=0.35)  # dust settled on the crown
            sc.chain([hp(-1.3, -1.33, 0.29), hp(-0.62, -1.8, 0.33), hp(0, -1.88, 0.36), hp(0.62, -1.8, 0.33),
                      hp(1.3, -1.33, 0.29)], [0.07] * 5, VERDI, k=0.06)  # verdigris in the crease under the brow
        for sg in (-1, 1):  # cheek-guard edge and a few pinecone scales on each guard
            sc.chain([hp(sg * 0.25, -2.12, -0.8), hp(sg * 0.45, -2.05, -1.6), hp(sg * 0.5, -1.85, -2.3)],
                     [0.1, 0.1, 0.1], TRIM, k=0.05)
            if brz:
                sc.capsule(hp(sg * 0.19, -2.0, -0.1), hp(sg * 0.17, -2.1, -0.7), 0.07, 0.06, VERDI, k=0.05)
                sc.capsule(hp(sg * 0.36, -2.15, -0.85), hp(sg * 0.56, -1.93, -1.6), 0.07, 0.07, VERDI, k=0.05)
            for i, (y, z) in enumerate(((-0.9, -1.0), (-0.3, -1.1), (-0.7, -1.6), (0.0, -1.7))):
                q = sc.surface(hp(sg * 4.0, y, z), -sd_ * sg)
                if q is not None:
                    col = (TRIM if i % 2 else HELM) if brz else shade(CONE, 1.1 - 0.06 * i)
                    sc.ellipsoid(q + sd_ * sg * 0.05, (0.36, 0.26, 0.09), col,
                                 axes=(fw, unit(-hn * 0.8 + sd_ * sg * 0.4)), k=0.05)
        ridge = [hp(0, -1.75, 1.5), hp(0, -1.0, 2.2), hp(0, 0.1, 2.45), hp(0, 1.2, 2.15), hp(0, 1.95, 1.2)]
        sc.chain(ridge, [0.2, 0.24, 0.24, 0.22, 0.18], BARK, k=0.1)  # crest ridge
        for i in range(22):  # brush of pine needles standing up from the ridge, raked back
            t = i / 21
            j = min(int(t * 4), 3)
            p = ridge[j] + (ridge[j + 1] - ridge[j]) * (t * 4 - j)
            o = unit(p - hc) * 0.8 - fw * 0.5
            for sg in (-1, 1):
                tipp = p + unit(o + sd_ * sg * 0.18) * (1.1 + 0.5 * np.sin(np.pi * t))
                sc.capsule(p, tipp, 0.14, 0.06, NEEDLE if i % 3 else PINE, k=0.04)
    antlers(sc, hp(0.0, 0.25, 1.9), fw, hn, size=size, tines=tines, asym=0.2)


def gauze(sc, top, d, side, L, w, colour, rng, wind=None, floor=None, n=4):
    """A flat, gauzy nightgown strip hanging from top along d, drifting with wind, ending in tattered wisps."""
    d = unit(d)
    wind = np.zeros(3) if wind is None else np.asarray(wind, float)
    pts, p = [np.asarray(top, float)], np.asarray(top, float)
    for i in range(n):
        p = p + unit(d + wind * (0.25 + 0.2 * i)) * L / n
        if floor is not None:
            p[2] = max(p[2], floor)
        pts.append(p.copy())
    for i in range(n):
        a, b = pts[i], pts[i + 1]
        tg = b - a
        if np.linalg.norm(tg) < 1e-3:
            continue
        tg = unit(tg)
        sd = side - tg * np.dot(side, tg)
        sd = unit(sd) if np.linalg.norm(sd) > 1e-3 else perp_frame(tg)[0]
        ww = w * (1 + 0.15 * i)
        sc.ellipsoid((a + b) / 2, (ww, np.linalg.norm(b - a) * 0.65 + 0.1, 0.14), colour, axes=(sd, tg), k=0.15,
                     noise=(0.03, 6, 0))
    end, tg = pts[-1], unit(pts[-1] - pts[-2] + np.array([0, 0, -1e-3]))
    sd = unit(side - tg * np.dot(side, tg) + np.array([1e-4, 0, 0]))
    tip = int(abs(end[0] * 7.0 + end[1] * 13.0 + end[2] * 3.0)) % 3 == 0  # now and then an off-white tip
    for j in (-1, 0, 1):  # tattered hem wisps
        sc.capsule(end + sd * j * w * 0.5, end + sd * j * w * 0.9 + tg * rng.uniform(0.6, 1.3), 0.16, 0.1,
                   GAUZE_TIP if tip and j == 0 else colour, k=0.08)


def bramble_twine(sc, a, b, r, turns=1.5, phase=0.0, rng=None):
    """A thorny bramble stem spiralling round the segment a-b at radius r."""
    rng = rng or np.random.default_rng(0)
    a, b = np.asarray(a, float), np.asarray(b, float)
    ax = unit(b - a)
    u, v = perp_frame(ax)
    n = 14
    pts = []
    for i in range(n):
        t = i / (n - 1)
        th = phase + 2 * np.pi * turns * t
        pts.append(a + (b - a) * t + (u * np.cos(th) + v * np.sin(th)) * r)
    sc.chain(pts, [0.15] * n, BRAMBLE, k=0.06)
    for i in range(1, n - 1):
        q = pts[i]
        o = unit(q - (a + ax * np.dot(q - a, ax)))
        tg = unit(pts[i + 1] - pts[i - 1])
        if i % 2:
            sc.capsule(q + o * 0.08, q + o * 0.45 + tg * 0.15, 0.1, 0.03, THORN, k=0.02)
        elif i % 4 == 0:
            sc.ellipsoid(q + o * 0.3, (0.3, 0.1, 0.18), FERN, axes=(o, tg), k=0.05)
        if i == n // 2:
            sc.sphere(q + o * 0.2, 0.2, BERRY, k=0.04, mat="gloss")


def leaf_scales(sc, a, b, ra, rb, rng, rows=4, per=5):
    """Overlapping leaf scales round a limb segment a-b (surface radius ra..rb), pointing down the limb."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ax = unit(b - a)
    u, v = perp_frame(ax)
    for i, t in enumerate(np.linspace(0.1, 0.9, rows)):
        r = ra + (rb - ra) * t
        for j in range(per):
            th = (j + 0.5 * (i % 2)) * 2 * np.pi / per + rng.uniform(-0.15, 0.15)
            o = u * np.cos(th) + v * np.sin(th)
            p = a + (b - a) * t + o * (r - 0.04)
            lv = unit(ax * 0.9 + o * 0.35)
            sc.ellipsoid(p + lv * 0.25, (0.42, 0.7, 0.11), LEAF_LT if (i * per + j) % 7 == 0 else LEAF,
                         axes=(np.cross(o, ax), lv), k=0.06)


def night_and_wood(sc, f, seed, down=(0, 0, -1), wind=True):
    """The night-gown and the wood: a pale gauzy shift hanging in tatters below the bark vest, gauze trailing
    from the forearms; carved cedar pauldrons, vambraces and greaves; brambles twining round a shin and an arm."""
    rng = np.random.default_rng(seed + 90)
    sc.material("matte", GAUZE, GAUZE_DK, GAUZE_MD, GAUZE_TIP)  # here too, for callers in other modules
    down = unit(down)
    flat = abs(down[2] + 1) < 1e-6
    wd = rot(f, (0.35, 1.0, 0.0)) if wind else None
    floor = 3.3 if flat else None
    lm, m = min(f.m, 1.18), f.m
    for sd in (R, L):  # dark leaf scales over the sleeves and leggings
        sh, el, wr = f.J["shoulder" + sd], f.J["elbow" + sd], f.J["wrist" + sd]
        hip, kn, an = f.J["hip" + sd], f.J["knee" + sd], f.J["ankle" + sd]
        for a_, b_, ra, rb in ((sh, el, 0.8 * m + 0.2, 0.62 * m + 0.2), (el, el + (wr - el) * 0.8, 0.62 * m + 0.2,
                                                                       0.5 * m + 0.2),
                               (hip, kn, 1.25 * lm + 0.24, 0.82 * lm + 0.24), (kn, kn + (an - kn) * 0.5,
                                                                              0.76 * lm + 0.24, 0.65 * lm + 0.24)):
            leaf_scales(sc, a_, b_, ra, rb, rng)
    # only wisps of the nightgown, snagged on the limbs: a strip wound round a forearm, rags off an elbow and a
    # knee, a scrap caught on a thigh, all trailing in the breeze
    for k_, sd in enumerate((R, L)):
        el, wr = f.J["elbow" + sd], f.J["wrist" + sd]
        ax = unit(wr - el)
        dn = unit(down - ax * np.dot(down, ax) + np.array([1e-4, 0, 0]))
        if k_ == seed % 2:  # a strip wound round the forearm, one end trailing
            fr = 0.62 * m ** 0.8 + 0.2
            c = el + (wr - el) * 0.2
            sc.torus(c, ax + dn * 0.3, fr + 0.28, 0.15, colour=GAUZE, k=0.06, noise=(0.03, 7, 0))
            gauze(sc, c + dn * (fr + 0.2), down, ax, rng.uniform(2.2, 3.2), 0.4, GAUZE, rng, wind=wd, floor=floor,
                  n=3)
        gauze(sc, el + dn * 0.7, down, ax, rng.uniform(1.8, 2.8), 0.45, GAUZE_DK, rng, wind=wd, floor=floor, n=3)
        hip, kn, an = f.J["hip" + sd], f.J["knee" + sd], f.J["ankle" + sd]
        th = unit(kn - hip)
        out = unit(np.array([sgn(sd), -0.6, 0]) - th * np.dot((sgn(sd), -0.6, 0), th))
        if k_ != seed % 2:  # a scrap caught on the thigh
            q = hip + (kn - hip) * 0.55 + out * (1.25 * lm + 0.1)
            gauze(sc, q, down + out * 0.3, unit(np.cross(th, out)), rng.uniform(1.6, 2.4), 0.55, GAUZE, rng,
                  wind=wd, floor=floor, n=2)
        else:  # a rag knotted below the knee
            sh_ = unit(an - kn)
            c = kn + (an - kn) * 0.12
            sc.torus(c, sh_, 0.82 * lm + 0.4, 0.14, colour=GAUZE_DK, k=0.06, noise=(0.03, 7, 0))
            gauze(sc, c + out * (0.82 * lm + 0.35), down + out * 0.3, unit(np.cross(sh_, out)), rng.uniform(1.4, 2.2),
                  0.4, GAUZE_DK, rng, wind=wd, floor=floor, n=2)
    for i in range(9):  # a short torn shift hem showing below the vest
        a = i * 2 * np.pi / 9 + 0.3 + rng.uniform(-0.15, 0.15)
        top = f.t((2.0 * f.w + 0.25) * np.cos(a), 0.1 + 1.65 * np.sin(a), 17.3)
        side = f.t(-np.sin(a), np.cos(a), 17.3) - f.t(0, 0, 17.3)
        out = f.t(np.cos(a), np.sin(a), 17.3) - f.t(0, 0, 17.3)
        Lg = rng.uniform(2.2, 4.2)
        if flat:
            Lg = min(Lg, max(1.4, top[2] - 3.3 + 1.0))
        gauze(sc, top, down + out * 0.25, side, Lg, 0.7, (GAUZE_DK, GAUZE, GAUZE_MD)[i % 3], rng, wind=wd, floor=floor,
              n=3)
    # a light gauze scarf over the left shoulder, the vest showing beneath
    sc.ellipsoid(f.t(0, 0.3, 23.1), (2.6 * f.w + 0.7, 2.0, 1.7), GAUZE, k=0.4, noise=(0.05, 5, 0),
                 clip=(unit(rot(f, (-0.8, 0, -1.0))), f.t(0, 0, 23.0)), clipk=0.3)
    for i in range(4):
        a = -0.6 + i * 0.5
        x = (2.6 * f.w + 0.4) * np.cos(a)
        top = f.t(x, 0.3 - 1.7 * np.sin(a) * (1 if i % 2 else -1), 23.0 - 0.8 * x)
        gauze(sc, top, down, rot(f, (1, 0, 0)), rng.uniform(1.6, 2.8), 0.5, GAUZE, rng, wind=wd, floor=floor, n=3)
    for sd in (R, L):  # carved cedar armour
        sh, el, wr = f.J["shoulder" + sd], f.J["elbow" + sd], f.J["wrist" + sd]
        a = unit(el - sh)
        for j, (o, sz) in enumerate(((1.0, 1.0), (1.1, 0.8))):  # pauldron: two overlapping lames
            hint = np.array([sgn(sd), 0, 0.9]) - down * 0.0
            n_out = hint - a * np.dot(hint, a)
            n_out = unit(n_out) if np.linalg.norm(n_out) > 1e-3 else perp_frame(a)[0]
            c = sh + a * (0.35 + 0.55 * j) + n_out * o
            sc.ellipsoid(c, (1.05 * sz, 1.0 * sz, 0.28), CEDAR_DK if j else CEDAR, axes=(a, np.cross(n_out, a)),
                         k=0.15, noise=(0.03, 6, 1))
        fr = 0.62 * m ** 0.8 + 0.2
        sc.capsule(el + (wr - el) * 0.3, el + (wr - el) * 0.88, fr + 0.36, fr + 0.24, CEDAR, k=0.1,
                   noise=(0.03, 7, 1))  # vambrace
        sc.torus(el + (wr - el) * 0.32, wr - el, fr + 0.4, 0.1, colour=CEDAR_DK, k=0.03)
        kn, an = f.J["knee" + sd], f.J["ankle" + sd]
        s_ = kn - an
        sc.capsule(an + s_ * 0.3, an + s_ * 0.88, 0.9, 1.12, CEDAR, k=0.12, noise=(0.03, 7, 1))  # greave
        fd = f.J.get("foot" + sd, np.array([0, -1.0, 0]))
        fh = unit(fd - unit(s_) * np.dot(fd, unit(s_)) + np.array([0, 0, 1e-4]))
        sc.ellipsoid(kn + fh * 0.55, (0.8, 0.8, 0.4), CEDAR_LT, axes=(np.cross(fh, unit(s_)), unit(s_)), k=0.15)  # knee
    kn, an = f.J["kneeR"], f.J["ankleR"]
    bramble_twine(sc, an + (kn - an) * 0.25, an + (kn - an) * 0.95, 1.08, turns=1.4, phase=seed * 0.7, rng=rng)
    sh, el = f.J["shoulderL"], f.J["elbowL"]
    bramble_twine(sc, sh + (el - sh) * 0.35, el + (f.J["wristL"] - el) * 0.25, 0.95 * m + 0.15, turns=1.2,
                  phase=seed * 1.3, rng=rng)


FRUITS = ("pear", "apple", "berries", "gourd", "fig", "quince", "plum")
FRUIT_PLACES = ("hip", "strap", "back", "crest", "gauze")
FRUIT_COL = {"pear": "#a8a444", "apple": "#8e2e24", "berries": "#3a1838", "gourd": GOURD, "fig": "#4e2c40",
             "quince": "#c0a03c", "plum": "#3e2c5c"}


def fruit_pick(seed, fruit=None):
    """Which fruit a soldier carries and where, or None. Deterministic per seed: about one soldier in three.
    fruit: None = seed-driven, False = none, True = always (seed picks kind and place), a kind name, or
    (kind, place) to force both."""
    if fruit is False:
        return None
    h = (int(seed) * 2654435761 + 11 * 40503) % 4294967296
    h ^= h >> 13
    kind, place = FRUITS[(h >> 7) % 7], FRUIT_PLACES[(h >> 17) % 5]
    if fruit is None:
        return (kind, place) if h % 3 == 0 else None
    if fruit is True:
        return kind, place
    if isinstance(fruit, str):
        return fruit, place
    return tuple(fruit)


def draw_fruit(sc, a, dn, kind):
    """One fruit (or a bunch) hanging from the point a along dn on a short stalk."""
    dn = unit(dn)
    sd = perp_frame(dn)[0]
    c = FRUIT_COL[kind]
    s0 = a + dn * 0.3
    sc.capsule(a, s0 + dn * 0.1, 0.08, 0.06, BARK, k=0.04)  # stalk
    if kind == "pear":
        sc.sphere(s0 + dn * 0.3, 0.36, c, k=0.1)
        sc.sphere(s0 + dn * 0.95, 0.6, c, k=0.35)
    elif kind == "apple":
        sc.sphere(s0 + dn * 0.55, 0.6, c, k=0.1)
        sc.ellipsoid(s0 + sd * 0.4 - dn * 0.05, (0.4, 0.18, 0.06), FERN, axes=(sd, np.cross(dn, sd)), k=0.05)
    elif kind == "quince":
        sc.sphere(s0 + dn * 0.2, 0.3, c, k=0.1)
        sc.sphere(s0 + dn * 0.7, 0.66, c, k=0.3, noise=(0.05, 3, 0))
        sc.ellipsoid(s0 - sd * 0.42 - dn * 0.05, (0.42, 0.2, 0.06), FERN, axes=(sd, np.cross(dn, sd)), k=0.05)
    elif kind == "fig":
        sc.sphere(s0 + dn * 0.2, 0.22, c, k=0.1)
        sc.sphere(s0 + dn * 0.68, 0.5, c, k=0.35)
    elif kind == "gourd":
        sc.capsule(a, s0, 0.15, None, CEDAR_DK, k=0.05)  # stopper
        sc.sphere(s0 + dn * 0.3, 0.4, c, k=0.1)
        sc.sphere(s0 + dn * 1.0, 0.66, c, k=0.3)
    elif kind == "plum":  # a pair on forked stalks
        for sg, r_ in ((1, 0.45), (-1, 0.42)):
            p = s0 + dn * 0.55 + sd * sg * 0.38
            sc.capsule(s0, p, 0.06, None, BARK, k=0.04)
            sc.sphere(p, r_, c, k=0.05)
    else:  # berries: a dangling bunch
        w = np.cross(dn, sd)
        sc.capsule(s0, s0 + dn * 0.9, 0.07, None, BARK, k=0.04)
        for i in range(8):
            th = i * 2.4
            p = s0 + dn * (0.15 + 0.11 * i) + (sd * np.cos(th) + w * np.sin(th)) * (0.3 - 0.02 * i)
            sc.sphere(p, 0.25, c, k=0.05)


def carry_fruit(sc, f, seed, fruit=None, down=(0, 0, -1)):
    """Some soldiers carry a fruit: pear, apple, berries, a small gourd, fig, quince or plums, tied at the hip, to a
    shoulder strap, at the back of the belt, hanging from the helm's crest or bundled in a scrap of nightgown."""
    pick = fruit_pick(seed, fruit)
    if pick is None:
        return
    kind, place = pick
    sc.material("gloss", FRUIT_COL["apple"], FRUIT_COL["plum"], FRUIT_COL["berries"])
    sc.material("satin", FRUIT_COL["pear"], FRUIT_COL["fig"], FRUIT_COL["quince"], GOURD)
    dn = unit(down)
    sg = 1 if seed % 2 else -1
    t = f.t

    def probe(outer, inner, fallback):
        q = sc.surface(outer, unit(inner - outer))
        return q if q is not None else fallback

    if place == "hip":
        o, i_ = t(sg * 6, 0.6, 16.8), t(0, 0.6, 16.8)
        a = probe(o, i_, t(sg * 2.3, 0.6, 16.8)) + unit(o - i_) * 0.15
        draw_fruit(sc, a, dn, kind)
    elif place == "back":
        o, i_ = t(-2.3 * sg, 6, 17.1), t(-2.3 * sg, 0, 17.1)
        a = probe(o, i_, t(-2.3 * sg, 1.7, 17.1)) + unit(o - i_) * 0.15
        draw_fruit(sc, a, dn, kind)
    elif place == "strap":  # a bark strap over one shoulder across the chest, the fruit tied high on it
        pts = []
        for u_ in np.linspace(0, 1, 6):
            x, z = sg * (2.0 - 4.0 * u_), 23.6 - 6.2 * u_
            o, i_ = t(x, -6, z), t(x, 0, z)
            pts.append(probe(o, i_, t(x, -1.8, z)) + unit(o - i_) * 0.1)
        sc.chain(pts, [0.2] * 6, BARK_LT, k=0.1)
        a = pts[2] + unit(t(0, -6, 21) - t(0, 0, 21)) * 0.1
        sc.torus(a, unit(pts[3] - pts[1]), 0.24, 0.08, colour=CEDAR_DK, k=0.04)  # the tie
        draw_fruit(sc, a, dn, kind)
    elif place == "crest":  # on a cord from the back of the helm's crest
        hp = f.hp
        a = hp(0.9 * sg, 2.45, -0.4)
        sc.chain([hp(0, 1.95, 1.2), hp(0.45 * sg, 2.3, 0.45), a], [0.08, 0.07, 0.07], BARK_LT, k=0.05)
        draw_fruit(sc, a, dn, kind)
    else:  # bundled in a knotted scrap of nightgown at the front of the belt
        o, i_ = t(sg * 2.6, -6, 16.6), t(sg * 2.6, 0, 16.6)
        out = unit(o - i_)
        a = probe(o, i_, t(sg * 2.6, -1.8, 16.6)) + out * 0.35
        draw_fruit(sc, a, dn, kind)
        c = a + dn * 1.05 + out * 0.1
        sc.ellipsoid(c, (0.78, 0.7, 0.62), GAUZE, k=0.25, noise=(0.03, 6, 0))
        sc.sphere(a + dn * 0.35 + out * 0.05, 0.22, GAUZE_DK, k=0.15)  # the knot
        for j in (-1, 1):
            e = c + perp_frame(dn)[0] * j * 0.5
            sc.capsule(e, e + dn * 0.9 + out * 0.2, 0.16, 0.08, GAUZE, k=0.08)


def finish(sc, f, seed, tines=3, fronds=True, hair=True, down=(0, 0, -1), wind=True, fruit=None, bronze=None):
    """fruit: None = seed-driven (about one in three), False = none, True = always, a kind, or (kind, place).
    bronze: None = seed-driven (about one helm in four is bronze, the rest carved cedar), True/False = force."""
    for sd in (R, L):
        f.sleeve(sd, LEAF, thick=0.2, to=0.8, cuff=BARK_LT)
    night_and_wood(sc, f, seed, down, wind)
    kit(sc, f, seed, fronds)
    pinecone_helmet(sc, f, seed, tines=tines, bronze=bronze)
    if hair:  # moss-green braid out the back of the helmet
        hp = f.hp
        sc.chain([hp(0, 1.0, -0.3), hp(0.2, 1.9, -1.3), hp(0.4, 2.3, -2.6), hp(0.3, 2.5, -3.7)], [0.5, 0.42, 0.34, 0.2],
                 MOSS, k=0.2, noise=(0.05, 7, 0))
    if not bronze_helm(seed, bronze):
        for x, z in ((-1.0, 1.5), (0.9, 1.8)):  # lichen spots on a cedar helm's crown
            q = sc.surface(f.hp(x, -4, z), unit(f.J["head"] - f.hp(0, -1, 0)))
            if q is not None:
                sc.sphere(q, 0.16, LICHEN, k=0.04)
    carry_fruit(sc, f, seed, fruit, down)


# weapons
def cedar_sword(sc, g, d, face, L=6.2):
    """A cedar blade, grain running its length, branch crossguard sprouting a sprig, vine-wrapped hilt, acorn pommel."""
    d = unit(d)
    face = unit(np.asarray(face, float) - d * np.dot(face, d))
    w = unit(np.cross(d, face))
    sc.capsule(g - d * 0.9, g + d * 0.7, 0.2, None, BARK_LT, k=0.04)
    for t in np.linspace(-0.8, 0.6, 5):
        sc.torus(g + d * t, d, 0.22, 0.06, colour=MOSS, k=0.02)
    sc.ellipsoid(g - d * 1.05, (0.3, 0.3, 0.36), CONE, axes=perp_frame(d), k=0.05)  # acorn pommel
    gd = g + d * 0.85
    sc.chain([gd - w * 1.3 + d * 0.15, gd - w * 0.4, gd + w * 0.5, gd + w * 1.2 + d * 0.3], [0.14, 0.2, 0.2, 0.12],
             BARK, k=0.08)  # crooked branch guard
    frond(sc, gd + w * 1.1 + d * 0.3, w + d * 0.8, face, 1.4, FERN_LT, n=5)
    sc.capsule(g, gd + d * 0.3, 0.2, None, BARK_LT, k=0.05)
    b0 = gd - d * 0.1
    sc.box(b0 + d * L / 2, (0.12, 0.42, L / 2), 0.06, CEDAR, axes=(face, w), k=0.05, noise=(0.03, 7, 1))
    sc.capsule(b0 + d * (L - 0.1), b0 + d * (L + 0.7), 0.36, 0.05, CEDAR, k=0.05, sharp=0.95)  # tip
    for o in (-0.18, 0.0, 0.2):  # grain lines
        sc.capsule(b0 + w * o + face * 0.12, b0 + w * o * 0.8 + face * 0.12 + d * L * 0.95, 0.03, None, CEDAR_DK,
                   k=0.01)


def longbow(sc, c, up, fwd, L=12.0):
    """A cedar longbow held at c (grip), limbs along up, bending away from fwd (towards the archer); vine string."""
    up, fwd = unit(up), unit(fwd)
    pts = [c + up * (L / 2) * t - fwd * (1.1 * t * t - 0.15 * t ** 4) for t in np.linspace(-1, 1, 11)]
    r = [0.12, 0.17, 0.22, 0.26, 0.3, 0.32, 0.3, 0.26, 0.22, 0.17, 0.12]
    sc.chain(pts, r, CEDAR, k=0.1)
    sc.capsule(c - up * 0.6, c + up * 0.6, 0.36, None, MOSS, k=0.08)  # moss-wrapped grip
    return pts[0], pts[-1]


def wood_rifle(sc, P0, d, u, scope_right=False):
    """A carved rifle, remembered wrong: cedar stock and furniture, a straight ash-twig barrel, pinecone magazine,
    a hollow reed scope with a dewdrop lens (scope_right: mounted on the right side, uselessly), a vine sling."""
    d, u = unit(d), unit(u)
    s = unit(np.cross(d, u))  # the shooter's right
    sv = s if scope_right else u
    sc.box(P0 - d * 2.4 - u * 0.25, (0.22, 0.55, 1.6), 0.18, CEDAR, axes=(s, u), k=0.1, noise=(0.03, 6, 1))  # stock
    sc.capsule(P0 - d * 0.6 - u * 0.15, P0 + d * 1.8 - u * 0.05, 0.38, 0.32, CEDAR_LT, k=0.1)  # receiver
    sc.capsule(P0 - d * 0.25 - u * 0.35, P0 - d * 0.6 - u * 1.25, 0.24, 0.2, CEDAR_DK, k=0.05)  # pistol grip
    sc.capsule(P0 + d * 1.5, P0 + d * 6.0, 0.16, 0.14, BARK_LT, k=0.05)  # twig barrel
    sc.sphere(P0 + d * 3.4, 0.2, BARK, k=0.05)  # a knot
    sc.capsule(P0 + d * 3.4, P0 + d * 3.4 + u * 0.5 + s * 0.4, 0.07, 0.04, BARK_LT, k=0.03)  # a sprouting twig
    sc.ellipsoid(P0 + d * 3.45 + u * 0.75 + s * 0.6, (0.3, 0.1, 0.18), FERN_LT, axes=(s, d), k=0.04)  # leaf
    pinecone(sc, P0 + d * 0.5 - u * 1.2, unit(-u + d * 0.25), 0.6)  # magazine
    sc.capsule(P0 + d * 0.0 + sv * 0.75, P0 + d * 1.9 + sv * 0.75, 0.24, None, "#b8b070", k=0.05)  # reed scope
    for t in (0.0, 1.9):
        sc.torus(P0 + d * t + sv * 0.75, d, 0.26, 0.07, colour=CEDAR_DK, k=0.02)
    sc.capsule(P0 + d * 0.9 + sv * 0.3, P0 + d * 0.9 + sv * 0.55, 0.12, None, CEDAR_DK, k=0.03)  # mount
    sc.sphere(P0 + d * 2.05 + sv * 0.75, 0.2, "#d8f0ff", k=0.03, mat="gloss")  # dewdrop lens
    sc.chain([P0 - d * 3.6 - u * 0.4, P0 - d * 1.2 - u * 1.5 - s * 0.2, P0 + d * 2.5 - u * 0.5],
             [0.1, 0.1, 0.1], MOSS, k=0.03)  # vine sling


def log_launcher(sc, c, d, u):
    """A hollowed log on the shoulder (tube centre c along d), bark on, a branch grip, a twig sight, pinecone warhead."""
    d, u = unit(d), unit(u)
    s = unit(np.cross(d, u))
    sc.cylinder(c, d, 0.85, 3.3, 0.2, BARK, k=0.15, noise=(0.05, 5, 1))
    sc.cylinder(c + d * 3.3, d, 0.62, 0.6, 0.1, None, op="s", k=0.05)  # bore, front
    sc.cylinder(c - d * 3.3, d, 0.62, 0.6, 0.1, None, op="s", k=0.05)  # and back
    for t in (-2.0, 1.6):
        sc.torus(c + d * t, d, 0.9, 0.12, colour=MOSS, k=0.04)
    sc.capsule(c - d * 0.3 - u * 0.7, c - d * 0.5 - u * 1.9, 0.22, 0.2, CEDAR_DK, k=0.06)  # grip
    sc.capsule(c + d * 1.2 - u * 0.7, c + d * 1.3 - u * 1.7, 0.2, 0.18, CEDAR_DK, k=0.06)  # fore grip
    sc.capsule(c + d * 0.4 + u * 0.6 - s * 0.3, c + d * 0.6 + u * 1.5 - s * 0.7, 0.1, 0.08, CEDAR_DK, k=0.04)  # sight
    sc.torus(c + d * 0.6 + u * 1.6 - s * 0.7, d, 0.22, 0.06, colour=CEDAR_DK, k=0.02)
    tip = c + d * 3.3
    pinecone(sc, tip + d * 0.6, d, 0.95)  # warhead poking out, wedged in the bore
    frond(sc, c - d * 2.4 + u * 0.8, -d + u * 0.6 + s * 0.3, u, 2.2, FERN, n=6)  # foliage stuck on the tube
    return tip


def bramble_spray(sc, tip, d, seed=0, n=8, L=10.0):
    """A stiff, thorny spray of brambles thrusting out of a nozzle, the stems spreading and barely sagging."""
    rng = np.random.default_rng(seed)
    d = unit(d)
    u, v = perp_frame(d)
    for i in range(n):
        a = i * 2 * np.pi / n + rng.uniform(-0.3, 0.3)
        spread = rng.uniform(0.15, 0.4)
        pts, p, dd = [tip], tip.copy(), d.copy()
        m = 9
        for j in range(m):
            dd = unit(dd + (u * np.cos(a) + v * np.sin(a)) * spread * 0.25 + rng.normal(0, 0.1, 3)
                      + np.array([0, 0, -0.035 * j]))  # stiff: thrusting out, barely sagging
            p = p + dd * L / m
            p[2] = max(p[2], 3.3)
            pts.append(p.copy())
        rr = list(np.linspace(0.4, 0.18, len(pts)))
        sc.chain(pts, rr, "#4a2a30" if i % 2 else "#5a3a24", k=0.12)
        for j in range(1, len(pts) - 1):  # thorns, several per node, raking back like hooks
            q = pts[j]
            t_ = unit(pts[j + 1] - pts[j - 1])
            for kk in range(3):
                o = unit(np.cross(t_, rng.normal(0, 1, 3)))
                sc.capsule(q + o * rr[j] * 0.6, q + o * (rr[j] + 0.5) - t_ * 0.2, 0.12, 0.03, "#c8b898", k=0.02)
            if rng.random() < 0.3:
                sc.sphere(q + o * rr[j] * 1.2, 0.17, BERRY, k=0.04, mat="gloss")  # berries
            if rng.random() < 0.35:
                sc.ellipsoid(q - o * (rr[j] + 0.2), (0.28, 0.1, 0.16), FERN, axes=(o, t_), k=0.05)  # leaves
        if pts[-1][2] < 3.6:
            sc.sphere(pts[-1], 0.3, "#4a2a30", k=0.2)  # root where it touches the ground


def bramble_tank(sc, f):
    """A cedar cask on the back, hooped with vine, a twisted vine hose over the shoulder."""
    c = f.t(0, 2.9, 20.0)
    sc.cylinder(c, rot(f, (0, 0, 1)), 1.4, 2.4, 0.5, CEDAR, k=0.3, noise=(0.03, 6, 1))
    for z in (-1.6, 0.0, 1.6):
        sc.torus(c + (0, 0, z), rot(f, (0, 0, 1)), 1.45, 0.14, colour=MOSS, k=0.04)
    sc.capsule(c + (0, 0, 2.4), c + (0, 0, 3.0), 0.4, 0.3, BARK, k=0.1)  # bung
    for sd in (R, L):
        sh = f.J["shoulder" + sd]
        sc.chain([sh + (0, -0.2, 0.7), sh + rot(f, (0, 1.4, 0.4)), c + rot(f, (sgn(sd) * 0.9, -1.4, 1.6))],
                 [0.16, 0.16, 0.16], MOSS, k=0.05)  # straps
    return c + rot(f, (-1.1, 0.4, -2.0))


HEROIC = 1.5  # weapons are drawn at heroic scale: 1.5x length and girth, grown about the hand that holds them


def big_hold(f, P0, d, u, fore=2.6, S=HEROIC, poleR=None, poleL=None, shift=3.4):
    """Two-hand hold for a gun that will be drawn inside sc.scaled(S, pivot=H): the gun is pushed forward so its
    butt stays at the shoulder, the trigger hand H stays put and the fore hand goes where the scaled handguard is.
    Returns (P0, H)."""
    d, u = unit(d), unit(u)
    P0 = P0 + d * (S - 1) * shift
    hold(f, P0, d, u, fore=fore, left=False, poleR=poleR)
    H = P0 - unit(u - d * 0.25) * 0.85
    place_hand(f, L, H + (P0 + d * fore - H) * S, np.cross(d, u), u,
               pole=poleL if poleL is not None else (1, 0.2, -1))
    return P0, H


def fae_fern_sword(sc):
    """Charging, cedar blade swung high and back for the cut, free hand thrown forward."""
    f = fern_soldier(sc, 1, LUNGE, drop=1.2, lean=0.22, twist=-0.55, head_tilt=0.08, head_turn=0.3)
    g = f.J["shoulderR"] + rot(f, (-0.4, 0.6, 3.0))
    place_hand(f, R, g, rot(f, (0.4, 0.3, 1.0)), rot(f, (1, 0, 0)), "grip", pole=(-1, 0.6, -0.2))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (0.8, -4.4, -1.0)), rot(f, (0, -1, 0.1)), (0, 0, -1), "open",
               pole=(1, 0.2, -1))
    with sc.scaled(HEROIC, pivot=f.J["gripR"]):
        cedar_sword(sc, f.J["gripR"], f.J["gripaxisR"], rot(f, (0, -1, 0)), L=6.0)
    finish(sc, f, 1)
    return f


def fae_fern_bow(sc):
    """Drawing a cedar longbow, the arrow leaf-headed, fletched with jay feathers."""
    f = fern_soldier(sc, 2, BRACED, drop=0.8, lean=0.05, twist=-1.1, head_turn=1.0, head_tilt=0.04)
    aim = aim_dir(f.twist + 1.0, 0.08)  # out over the left hand
    side = unit(np.cross(aim, (0, 0, 1)))
    grip = f.J["shoulderL"] + aim * 5.6 + np.array([0, 0, -0.1])
    up = unit(np.array([0, 0, 1.0]) - side * 0.5)  # canted out to her left, so the string clears the helm
    place_hand(f, L, grip, -side, -aim, "grip", pole=(0.4, 1, -1))
    gL = f.J["gripL"]
    with sc.scaled(HEROIC, pivot=gL):
        a0, a1 = longbow(sc, gL, up, aim, L=11.0)
    a0, a1 = gL + (a0 - gL) * HEROIC, gL + (a1 - gL) * HEROIC
    nock = f.J["shoulderR"] + rot(f, (0.6, -0.9, -1.1)) + aim * 0.9  # drawn to the chin strap, below the helm
    place_hand(f, R, nock, aim, -side, "grip", pole=(-0.4, 1, 0))
    nock = f.J["gripR"]
    for e in (a0, a1):  # the string, drawn back under the jaw of the helm
        sc.capsule(e, nock, 0.11, None, "#d8d0b0", k=0.02)
    ad = unit(gL + up * 0.35 - nock)  # the arrow runs from the nock past the bow hand
    tip = nock + ad * 9.6
    sc.capsule(nock, tip, 0.15, None, CEDAR_LT, k=0.02)
    sc.ellipsoid(tip + ad * 0.6, (0.48, 0.9, 0.1), FERN_LT, axes=(side, ad), k=0.04)  # leaf head
    for s in (-1, 1):  # fletching
        sc.ellipsoid(nock + ad * 1.1 + side * s * 0.3, (0.3, 0.9, 0.1), "#3a6ab0", axes=(side, ad), k=0.03)
    q = f.t(-2.0, 2.4, 19.0)  # quiver of bark on the back
    sc.capsule(q + rot(f, (-0.6, 0.2, -3.0)), q + rot(f, (0.4, 0.1, 2.4)), 0.75, 0.85, BARK, k=0.2)
    for j in range(5):
        a = q + rot(f, (0.4 + 0.25 * (j - 2), 0.1 + 0.15 * (j % 2), 2.4))
        sc.capsule(a, a + rot(f, (0.15 * (j - 2), 0.1, 1.2)), 0.1, None, CEDAR_LT, k=0.03)
        sc.ellipsoid(a + rot(f, (0.15 * (j - 2), 0.1, 1.2)), (0.2, 0.06, 0.4), "#3a6ab0", k=0.03)
    finish(sc, f, 2, fronds=False)
    return f


def fae_fern_rifle(sc):
    """Shouldered and aiming down the reed scope of an oversized carved rifle."""
    f = fern_soldier(sc, 3, BRACED, drop=0.9, lean=0.1, twist=-0.6, head_turn=-0.45, head_tilt=0.12)
    S = 1.7
    P0, d, u = shouldered(f, pitch=0.03)
    P0, H = big_hold(f, P0, d, u, fore=2.4, S=S, poleR=(-1, 0.2, -0.6))
    with sc.scaled(S, pivot=H):
        wood_rifle(sc, P0, d, u)
    finish(sc, f, 3)
    return f


def fae_fern_rocket(sc):
    """Kneeling under a hollow-log launcher, pinecone warhead in the tube."""
    f = fern_soldier(sc, 4, KNEEL, drop=KNEEL_DROP, lean=0.08, twist=-0.85, head_turn=-0.35, head_tilt=0.05)
    d = aim_dir(f.twist, 0.06)
    u = np.array([0, 0, 1.0])
    c = f.J["shoulderR"] + rot(f, (0.2, 0.3, 0.95)) + d * 0.6
    pv = c - u * 0.85  # the tube grows up and away from where it sits on the shoulder
    big = lambda p: pv + (p - pv) * HEROIC  # noqa: E731
    place_hand(f, R, big(c + d * -0.4 - u * 1.85), d, rot(f, (1, 0, 0)) * -1, "grip", pole=(-1, 0.3, -1))
    place_hand(f, L, big(c + d * 1.25 - u * 1.65), d, rot(f, (-1, 0, 0)) * -1, "grip", pole=(1, 0.1, -1))
    with sc.scaled(HEROIC, pivot=pv):
        log_launcher(sc, c, d, u)
    finish(sc, f, 4)
    return f


def fae_fern_bramble(sc):
    """Hosing a tangle of brambles from a cedar-cask thrower; the spray sprawls out and down to the ground."""
    f = fern_soldier(sc, 5, BRACED, drop=1.0, lean=0.14, twist=-0.55, head_turn=-0.3, head_tilt=0.05, build="avg")
    P0, d, u = hip_ready(f, pitch=-0.12)
    P0, H = big_hold(f, P0, d, u, fore=2.6, poleR=(-1, 0.3, -0.8), shift=1.6)
    big = lambda p: H + (p - H) * HEROIC  # noqa: E731
    s = unit(np.cross(d, u))
    with sc.scaled(HEROIC, pivot=H):
        sc.capsule(P0 - d * 1.6 - u * 0.2, P0 + d * 3.4, 0.3, 0.26, CEDAR_DK, k=0.1, noise=(0.04, 6, 1))  # wand
        sc.capsule(P0 - u * 0.2, P0 - u * 1.2 - d * 0.1, 0.22, 0.2, CEDAR_DK, k=0.05)
        for t in (0.4, 2.0, 2.9):
            sc.sphere(P0 + d * t + s * 0.2, 0.28, BARK, k=0.08)  # knots
        sc.cylinder(P0 + d * 3.6, d, 0.48, 0.3, 0.1, CEDAR, k=0.08)  # flared nozzle
    tip = big(P0 + d * 3.6)
    hose0 = bramble_tank(sc, f)
    sc.chain([hose0, hose0 + rot(f, (-0.6, 0.0, -2.6)), big(P0 - d * 1.6 - u * 0.4)], [0.28, 0.28, 0.28], MOSS, k=0.08)
    bramble_spray(sc, tip + d * 0.3, d, seed=5, L=12.0)
    finish(sc, f, 5)
    return f


# ---------------------------------------------------------------- the knight
def knight_body(sc, f, ARM=BARK):
    """Bark-plate armour and a cloak of hanging moss on a too-long, too-thin frame; no human head: a smooth cedar
    mask with a single vertical slit and amber light inside, a crown of young branches."""
    f.torso(colour=ARM)
    f.shirt(BARK, thick=0.3, noise=(0.06, 4, 1))
    rng = np.random.default_rng(11)
    for i in range(18):  # overlapping bark plates on the chest and back
        a = rng.uniform(0, 2 * np.pi)
        z = rng.uniform(17.5, 23.0)
        p = f.t(2.6 * np.cos(a), 1.6 * np.sin(a) + 0.2, z)
        q = sc.surface(p + unit(p - f.t(0, 0.2, z)) * 3, unit(f.t(0, 0.2, z) - p))
        if q is not None:
            n = unit(q - f.t(0, 0.2, z))
            sc.ellipsoid(q, (0.8, 0.6, 0.12), BARK_LT, axes=(np.cross(n, (0, 0, 1)), (0, 0, 1)), k=0.1,
                         noise=(0.05, 6, 1))
    for sd in (R, L):  # pauldrons of shelf fungus
        sh = f.J["shoulder" + sd]
        for j in range(3):
            sc.ellipsoid(sh + (sgn(sd) * (0.4 + 0.2 * j), 0, 0.8 - 0.55 * j), (1.4 - 0.15 * j, 1.3 - 0.1 * j, 0.32),
                         "#c89a5a" if j % 2 else "#a8783a", k=0.2, noise=(0.03, 8, 0))
        f.sleeve(sd, BARK, thick=0.25, to=0.95, noise=(0.05, 5, 1))
    f.belt(17.2, MOSS, ANTLER, thick=0.35)
    hc = f.J["head"]
    fw = unit(f.hp(0, -1, 0) - hc)
    up = unit(f.hp(0, 0, 1) - hc)
    side = np.cross(fw, up)
    sc.ellipsoid(hc + up * 0.2, (1.5, 1.6, 2.2), MOSS, k=0.3, noise=(0.06, 5, 0))  # mossy hood-mass behind
    sc.ellipsoid(hc - fw * 0.3, (1.6, 1.8, 2.3), MOSS, axes=(side, fw), k=0.3, noise=(0.07, 4, 0))
    mask = hc + fw * 0.8 + up * 0.1
    sc.ellipsoid(mask, (1.25, 0.9, 1.9), CEDAR_LT, axes=(side, fw), k=0.3, sharp=0.95)  # the mask: long and smooth
    sc.ellipsoid(mask + fw * 0.75 + up * 0.2, (0.12, 0.5, 1.0), None, axes=(side, fw), op="s", k=0.05)  # the slit
    sc.ellipsoid(mask + fw * 0.35 + up * 0.2, (0.1, 0.2, 0.85), AMBER, axes=(side, fw), k=0.05, mat="glow")
    for j, (x, z) in enumerate(((-0.6, 0.9), (0.35, -1.0))):  # grain and a knot
        sc.capsule(mask + side * x + up * (z - 0.4) + fw * 0.85, mask + side * x * 0.8 + up * (z + 0.4) + fw * 0.82, 0.04,
                   None, CEDAR_DK, k=0.01)
    for i, (x, h, lean) in enumerate(((-0.7, 3.4, -0.5), (0.1, 4.2, 0.1), (0.8, 3.0, 0.6), (-0.2, 2.4, -0.2))):
        b = mask + side * x * 0.9 + up * 1.4 - fw * 0.3  # a crown of young branches
        tip = b + up * h + side * lean * 1.4 - fw * 0.6
        sc.capsule(b, tip, 0.18, 0.06, BARK_LT, k=0.08)
        for t in (0.55, 0.85):
            p = b + (tip - b) * t
            sc.ellipsoid(p + side * 0.3 * (1 if i % 2 else -1), (0.35, 0.12, 0.22), FERN_LT,
                         axes=(side, fw), k=0.04)
    # moss cloak
    sc.cone(0, 1.0, 9.0 - f.drop, 23.2 - f.drop, 4.4, 2.5, MOSS, folds=8, famp=0.5, shell=0.25, expo=1.3, k=0.4,
            clip=((0, -1, 0), (0, -0.2, 0)), clipk=0.3, noise=(0.1, 3, 0))
    # mossy mantle over the shoulders and upper back: the cloak hangs from it, no ledge
    sc.ellipsoid(f.t(0, 0.9, 23.4), (3.4, 2.1, 1.7), MOSS, k=0.5, noise=(0.06, 5, 0),
                 clip=((0, -1, 0), f.t(0, -0.6, 23.4)), clipk=0.4)
    for sd in (-1, 1):  # mantle draped over each shoulder cap
        sc.ellipsoid(f.J["shoulderR" if sd < 0 else "shoulderL"] + (0, 0.5, 0.6), (1.4, 1.5, 0.8), MOSS, k=0.5,
                     noise=(0.06, 5, 0))
    # the cloak grows out of the upper back itself (no gap between back and cloak), and is pinned at the
    # collarbones with antler clasps joined by a vine cord across the chest
    sc.ellipsoid(f.t(0, 1.7, 21.4), (2.7, 1.4, 2.8), MOSS, k=0.6, noise=(0.06, 5, 0))
    sc.ellipsoid(f.t(0, 2.1, 18.6), (2.9, 1.3, 2.4), MOSS, k=0.6, noise=(0.06, 5, 0))
    cl = []
    for x in (-2.0, 2.0):
        o = f.t(x, -6, 23.0)
        q = sc.surface(o, unit(f.t(x, 0, 23.0) - o))
        c = (q if q is not None else f.t(x, -1.4, 23.0)) + unit(o - f.t(x, 0, 23.0)) * 0.15
        sc.sphere(c, 0.38, ANTLER, k=0.1)
        sc.capsule(c, c + unit(f.t(x * 1.6, 1.0, 23.4) - c) * 1.2, 0.3, 0.25, MOSS, k=0.2)  # cloak edge to clasp
        cl.append(c)
    sc.chain([cl[0], (cl[0] + cl[1]) / 2 + rot(f, (0, -0.3, -0.6)), cl[1]], [0.13] * 3, MOSS, k=0.05)
    for i in range(9):  # hanging lichen strands from the cloak hem
        a = np.radians(200 + i * 16)
        p = np.array([4.2 * np.cos(a), 1.0 + 3.6 * np.sin(a) * -1, 9.6 - f.drop])
        sc.capsule(p, p - (0, 0, 1.0 + 0.4 * (i % 3)), 0.18, 0.06, LICHEN, k=0.08)


def ash_spear(sc, g, d, L=17.0, back=4.0):
    """A long spear of living ash, a knapped flint leaf blade lashed on, a sprig still growing from the shaft."""
    d = unit(d)
    u, v = perp_frame(d)
    a, b = g - d * back, g + d * (L - back)
    sc.capsule(a, b, 0.2, 0.17, BARK_LT, k=0.04)
    sc.sphere(g + d * 4.0 + u * 0.15, 0.24, BARK, k=0.05)
    sc.capsule(g + d * 4.0, g + d * 4.0 + (u * 0.7 + d * 0.5), 0.08, 0.04, BARK_LT, k=0.03)
    sc.ellipsoid(g + d * 4.4 + u * 1.0, (0.35, 0.12, 0.2), FERN_LT, axes=(u, d), k=0.04)
    for t in np.linspace(-0.4, 0.4, 4):
        sc.torus(b + d * t, d, 0.24, 0.07, colour=MOSS, k=0.02)
    sc.ellipsoid(b + d * 1.9, (0.55, 0.14, 2.0), "#5a5a62", axes=(u, v), k=0.05, sharp=0.97,
                 noise=(0.05, 6, 0))  # flint blade
    return b


def round_shield(sc, c, n, r=3.2):
    """A slice of tree trunk: bark rim, growth rings on the face."""
    n = unit(n)
    sc.cylinder(c, n, r, 0.3, 0.2, CEDAR_LT, k=0.1)
    sc.torus(c, n, r, 0.32, colour=BARK, k=0.1, noise=(0.05, 6, 1))
    for i, rr in enumerate(np.linspace(0.5, r - 0.5, 6)):
        sc.torus(c + n * 0.27, n, rr, 0.05, colour=CEDAR if i % 2 else CEDAR_DK, k=0.02)
    sc.sphere(c + n * 0.3, 0.4, CEDAR_DK, k=0.1)
    u, v = perp_frame(n)
    sc.capsule(c + n * 0.3 + u * 0.3, c + n * 0.3 + u * (r - 0.4) + v * 0.4, 0.06, None, CEDAR_DK, k=0.02)  # a crack


def fae_knight(sc):
    """On foot: the spear held low and ready, trunk-slice shield up, the long body leaning in."""
    materials(sc)
    fae_base(sc, 7)
    f = Figure(sc, "#6e5a44", build="slim", drop=-0.6, lean=0.1, twist=-0.45, head_tilt=0.12, head_turn=-0.2)
    legs(f, (((-2.0, 1.4, 11.2), (-2.4, 3.0, 4.2), (-0.3, -1, 0)), ((1.9, -2.6, 11.0), (2.2, -3.0, 4.1), (0.3, -1, 0))))
    f.trousers(BARK, thick=0.28, folds=True)
    f.boots(BARK, height=0.7, cuff=MOSS)
    for sd in (R, L):  # root-toes splaying over the ground
        an = f.J["ankle" + sd]
        for j in range(3):
            a = -np.pi / 2 + (j - 1) * 0.5
            sc.capsule(an + (0, -0.6, -0.6), an + (1.3 * np.cos(a), -0.6 + 1.6 * np.sin(a), -1.05), 0.25, 0.1, BARK,
                       k=0.1)
    d = unit(rot(f, (0.15, -1.0, 0.25)))
    g = f.J["shoulderR"] + rot(f, (0.3, -2.2, -4.2))
    place_hand(f, R, g, rot(f, (1, 0, 0)) * -1, -d, "grip", pole=(-1, 0.5, -0.8))
    ash_spear(sc, f.J["gripR"], d, L=17.0, back=5.0)
    sh_c = f.J["shoulderL"] + rot(f, (1.6, -2.6, -2.2))
    sn = unit(rot(f, (0.35, -1, 0.1)))
    place_hand(f, L, sh_c, (0, 0, 1), -sn, "grip", pole=(1, 0.2, -1))
    sc.capsule(f.J["gripL"] - (0, 0, 0.6), f.J["gripL"] + (0, 0, 0.6), 0.16, None, CEDAR_DK, k=0.04)  # handle
    sc.capsule(f.J["gripL"], f.J["gripL"] + sn * 0.7, 0.3, None, CEDAR_DK, k=0.06)
    round_shield(sc, f.J["gripL"] + sn * 0.75, sn)
    knight_body(sc, f)
    return f


def elk_body(sc, J_out=None):
    """A bull elk on the horse rig: darker shaggy neck mane, pale rump, a dewlap, and a big rack of antlers."""
    from mounts import horse, OY
    COAT, MANE = "#7a5a3a", "#3e2c1c"
    J = horse(sc, COAT, MANE, hoof="#2a2018", tail_col="#c8b088")
    sc.ellipsoid((0, 8.3 + OY, 17.6), (3.0, 2.6, 2.8), "#d0b88a", k=0.8)  # pale rump patch
    for t in np.linspace(0, 1, 6):  # shaggy throat mane
        p = J["neck"][0] + (J["neck"][2] - J["neck"][0]) * t
        sc.ellipsoid(p + (0, -0.9, -1.6), (1.4, 1.2, 1.4), MANE, k=0.5, noise=(0.08, 6, 1))
    hf, hu = J["hf"], J["hu"]
    antlers(sc, J["poll"] + hu * 0.6 - hf * 0.2, hf, hu * 0.4 + np.array([0, 0, 1.0]), size=1.6, tines=4, asym=0.1,
            spread=1.15)
    return J


def fae_elk_knight(sc):
    """Riding a bull elk at a walk, spear couched upright, shield on the arm; the moss cloak falls over the elk's back."""
    from mounts import mount_base, rider, saddle, bridle, reins, rein_hand, SEAT
    materials(sc)
    mount_base(sc, "#4a5634", "#6a6a58", grass="#4a7a2a")
    J = elk_body(sc)
    saddle(sc, J, BARK, cloth=MOSS, trim=ANTLER)
    rings = bridle(sc, J, BARK, ANTLER)
    f = rider(sc, J, "#6e5a44", BARK, BARK, iron=CEDAR_DK, build="slim", head_tilt=0.1, head_turn=0.25, lean=0.05)
    hand = rein_hand(f)
    reins(sc, rings, hand, MOSS)
    d = unit((0.05, -0.25, 1.0))
    g = f.J["shoulderR"] + np.array([-0.8, -2.6, -3.2])
    place_hand(f, R, g, (-1, 0, 0), (0, -1, 0), "grip", pole=(-1, 0.4, -0.6))
    ash_spear(sc, f.J["gripR"], d, L=18.0, back=3.5)
    round_shield(sc, f.J["shoulderL"] + np.array([1.6, -0.4, -3.0]), (1, -0.25, 0.1), r=3.0)
    knight_body(sc, f)
    return f


# ---------------------------------------------------------------- the elk-owl wizard
def fae_owl_wizard(sc):
    """The elk-owl wizard calling something up: braced in a wide stride with the robe swirling, right arm thrust
    out and down toward a ring of mushrooms, left arm raised high behind; streams of green light and whirling
    leaves pour from both wide feathered sleeves into a rising vortex, where something branch-limbed with three
    pale eyes is half made. Owl-faced, stern, elk-antlered, in a robe and mantle of layered feathers."""
    materials(sc)
    fae_base(sc, 9)
    FEATHER, FEATHER_LT, DISC, GLOWG = "#7a6248", "#b89a72", "#e8dcc4", "#c8ffb0"
    sc.material("satin", FEATHER, FEATHER_LT, DISC)
    sc.material("glow", GLOWG)
    rng = np.random.default_rng(4)
    C = np.array([-4.6, -5.4, 3.0])  # the summoning, out front on her right
    f = Figure(sc, "#8a7a5a", build="slim", drop=0.4, lean=0.18, twist=-0.6, head_tilt=0.12, head_turn=-0.1,
               eye="#f0a020")
    legs(f, (((-2.4, -2.8, 10.0), (-2.9, -4.6, 4.1), (-0.45, -1, 0)), ((2.3, 2.0, 10.2), (2.8, 3.8, 4.1), (0.3, -1, 0))))
    f.boots(BARK, height=0.4)
    f.torso(colour=FEATHER)
    f.shirt(FEATHER, thick=0.25)
    # robe: a skirt rising into the chest under a feather mantle, its hem kicked back by the stride
    sc.cone(0.0, -0.1, 3.3, 21.0, 4.4, 1.9, FEATHER, folds=9, famp=0.45, expo=1.7, k=0.7, noise=(0.05, 3, 0))
    sc.ellipsoid(f.t(0, 0.1, 19.2), (2.0 * f.w + 0.4, 1.8, 2.8), FEATHER, k=0.6)  # waist, blending robe to torso
    sc.torus(f.t(0, 0.1, 18.6), (0, 0, 1), 2.0 * f.w + 0.5, 0.22, Rv=1.85, colour=BARK_LT, k=0.1)  # cord belt
    with sc.dense(1.2):
        for row in range(6):  # layered feathers down the robe
            z = 16.5 - row * 2.1
            for i in range(10):
                a = np.radians(100 + i * 34 + row * 17)
                p = np.array([4.0 * np.cos(a), -0.1 + 4.0 * np.sin(a), z])
                q = sc.surface(p * np.array([2, 2, 1]) - np.array([0, -0.1, 0]), unit(-(p - (0, -0.1, z))))
                if q is None:
                    continue
                out = unit(q - np.array([0, -0.1, q[2]]))
                sc.ellipsoid(q + out * 0.05 - (0, 0, 0.6), (0.7, 0.14, 1.2), FEATHER_LT if (i + row) % 3 == 0 else FEATHER,
                             axes=(np.cross((0, 0, 1), out), out), k=0.12)
    # arms: right thrust out and down toward the summoning, palm open to it; left raised high, palm up
    tgt = C + (0, 0, 9.0)
    dR = unit(tgt - f.J["shoulderR"])
    place_hand(f, R, f.J["shoulderR"] + dR * 6.7, unit(dR + (0, 0, 0.9)), dR, "open", pole=(-0.6, 0.6, -1))
    dL = unit(rot(f, (0.75, 0.15, 1.0)))  # left arm flung up and out, palm to the sky
    place_hand(f, L, f.J["shoulderL"] + dL * 6.7, unit(dL + rot(f, (0.3, 0, 0.4))), (0, -0.3, 1.0), "open",
               pole=(1, 0.5, -0.6))
    for sd in (R, L):
        f.sleeve(sd, FEATHER, thick=0.28, flare=0.5, to=0.8, noise=(0.03, 8, 0))
        el, wr = f.J["elbow" + sd], f.J["wrist" + sd]
        ax = unit(wr - el)
        sc.torus(el + (wr - el) * 0.72, ax, 0.62 * f.m ** 0.8 + 0.28 + 0.5, 0.16, colour=FEATHER_LT, k=0.08)
        dn = np.array([0, 0, -1.0]) - ax * ax[2] * -1
        for j in range(4):  # long flight feathers hanging from the sleeve
            p = el + (wr - el) * (0.2 + 0.22 * j)
            hang = unit(np.array([0, 0, -1.0]) + rot(f, (0, 0.5, 0)))
            sc.ellipsoid(p + hang * 1.6, (0.22, 0.55, 1.8), FEATHER_LT if j % 2 else FEATHER,
                         axes=(ax, np.cross(hang, ax)), k=0.15)
    # feather mantle over shoulders and chest
    sc.ellipsoid(f.t(0, 0.35, 22.9), (3.2, 2.3, 1.9), FEATHER, k=0.5,
                 clip=((0, 0, -1), f.t(0, 0, 21.0)), clipk=0.3)
    for row, z in enumerate((23.8, 22.9, 22.0)):
        for i in range(12):
            a = i * 2 * np.pi / 12 + row * 0.25
            p = f.t(4.5 * np.cos(a), 0.35 + 3.4 * np.sin(a), z)
            q = sc.surface(p, unit(f.t(0, 0.35, z) - p))
            if q is None:
                continue
            out = unit(q - f.t(0, 0.35, z))
            sc.ellipsoid(q - (0, 0, 0.35), (0.6, 0.12, 0.85), FEATHER_LT if (i + row) % 2 else DISC,
                         axes=(np.cross((0, 0, 1), out), out), k=0.12)
    # head: owl disc, deep-set eyes under heavy brows, hooked beak, ear tufts, elk antlers
    hc = f.J["head"]
    fw = unit(f.hp(0, -1, 0) - hc)
    up = unit(f.hp(0, 0, 1) - hc)
    side = np.cross(fw, up)
    F = Frame(hc, fw, up, 1.0)
    with sc.dense(1.8):
        sc.ellipsoid(hc, (2.0, 1.9, 2.05), FEATHER, k=0.4, noise=(0.03, 9, 0))
        sc.ellipsoid(F(0, 0.95, -0.25), (1.75, 0.6, 1.6), DISC, axes=(side, fw), k=0.4)  # facial disc
        sc.torus(F(0, 1.2, -0.25), fw, 1.7, 0.2, Rv=1.55, u=side, colour=FEATHER, k=0.15)  # ruff
        for x in (-1, 1):
            e = F(x * 0.68, 1.3, 0.0)
            sc.sphere(e, 0.5, "#c87a10", k=0.03, sharp=1.0, mat="glow")
            sc.sphere(e + fw * 0.32, 0.25, "#0c0a08", k=0.02, sharp=1.0, mat="gloss")
            sc.sphere(e + fw * 0.54 + up * 0.1 + side * 0.08 * x, 0.08, "#ffffff", k=0.01, sharp=1.0)
            sc.capsule(F(x * 1.35, 1.25, 0.95), F(x * 0.12, 1.75, 0.35), 0.24, 0.14, FEATHER, k=0.12)  # heavy brow
            sc.capsule(F(x * 1.1, 0.2, 1.5), F(x * 1.45, -0.2, 2.6), 0.32, 0.08, FEATHER, k=0.15)  # ear tufts
        sc.chain([F(0, 1.55, 0.2), F(0, 1.95, -0.35), F(0, 1.9, -0.95), F(0, 1.65, -1.25)], [0.3, 0.26, 0.16, 0.07],
                 "#3a3430", k=0.06)  # hooked beak
    antlers(sc, F(0, -0.1, 1.7), fw, up, size=1.05, tines=4, asym=0.2)
    # the summoning: mushroom ring, a glowing pool, a rising vortex of light and leaves, something forming inside
    with sc.part("base"):
        for i in range(9):
            a = i * 2 * np.pi / 9 + 0.2
            p = C + (2.6 * np.cos(a), 2.2 * np.sin(a), -0.6)
            sc.capsule(p, p + (0, 0, 0.5 + 0.2 * (i % 3)), 0.18, None, "#e8dcc4", k=0.05)
            sc.ellipsoid(p + (0, 0, 0.75 + 0.2 * (i % 3)), (0.45, 0.45, 0.25), "#c84a30", k=0.08)
    sc.ellipsoid(C + (0, 0, 0.3), (1.9, 1.7, 0.45), GLOWG, k=0.3, mat="glow", noise=(0.08, 3, 0))  # glowing pool
    trunk = [C + (0, 0, 0.2), C + (0.3, 0.2, 3.0), C + (-0.2, 0.0, 5.8), C + (0.2, -0.2, 8.2)]
    sc.chain(trunk, [0.95, 0.75, 0.65, 0.55], BARK_LT, k=0.3, noise=(0.05, 5, 1))  # the thing: a twisted trunk
    head = C + (0.3, -0.3, 9.2)
    sc.ellipsoid(head, (1.1, 1.0, 1.25), BARK_LT, k=0.3, noise=(0.04, 6, 1))
    for (x, z, r) in ((-0.45, 0.35, 0.22), (0.4, 0.2, 0.17), (0.0, -0.25, 0.14)):  # three pale eyes
        q = sc.surface(head + (x, -4, z), (0, 1, 0))
        if q is not None:
            sc.sphere(q, r, GLOWG, k=0.03, sharp=1.0, mat="glow")
    sc.ellipsoid(head + (0.1, -0.95, -0.7), (0.6, 0.35, 0.22), None, op="s", k=0.08)  # a gaping jaw
    for sg, pts in ((-1, [C + (0.0, 0, 5.2), C + (-1.6, -0.3, 6.8), C + (-2.2, -0.6, 8.8), C + (-1.9, -0.9, 10.0)]),
                    (1, [C + (0.1, 0, 6.2), C + (1.5, 0.3, 7.4), C + (2.1, 0.5, 9.0)])):
        sc.chain(pts, list(np.linspace(0.45, 0.15, len(pts))), BARK_LT, k=0.2)  # limbs, or branches
        sc.capsule(pts[-1], pts[-1] + (0.4 * sg, -0.3, 0.7), 0.14, 0.08, BARK_LT, k=0.05)
    for j, (x, h) in enumerate(((-0.4, 2.0), (0.5, 1.6))):  # twigs or horns
        sc.capsule(head + (x, 0.2, 0.9), head + (x * 2.4, 0.4, 0.9 + h), 0.2, 0.08, BARK_LT, k=0.08)
    # a whirl of leaves held round it on threads of light (each arc rooted in the trunk)
    for kh, z in enumerate((2.5, 5.0, 7.5)):
        a0 = kh * 2.1
        pts = [C + (0.2 * np.cos(a0), 0.2 * np.sin(a0), z)]
        for t in np.linspace(0.15, 1, 7):
            a = a0 + 3.6 * t
            r = 0.6 + 2.0 * t
            pts.append(C + (r * np.cos(a), r * 0.85 * np.sin(a), z + 1.4 * t))
        sc.chain(pts, list(np.linspace(0.3, 0.16, len(pts))), GLOWG, k=0.12, mat="glow")
        for i, p in enumerate(pts[2:]):
            tg = unit(pts[min(i + 3, len(pts) - 1)] - pts[i + 1] + np.array([1e-3, 0, 1e-3]))
            sc.ellipsoid(p + (0, 0, 0.18), (0.55, 0.26, 0.08), (FERN_LT, "#c8862a", "#a84a22", FERN)[(i + kh) % 4],
                         axes=(tg, unit(np.cross(tg, (0, 0, 1)) + np.array([0, 0, 1e-3]))), k=0.05)
    # the streams: green light pouring from each wide sleeve, curling into the thing
    for sd, e in ((R, C + (-0.2, -0.4, 7.2)),):
        el, wr = f.J["elbow" + sd], f.J["wrist" + sd]
        ax = unit(wr - el)
        s0 = wr - ax * 0.3
        c1 = s0 + ax * 2.6
        c2 = e + np.array([0.8, -1.4, 0.8])
        pts = [(1 - t) ** 3 * s0 + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t * t * c2 + t ** 3 * e
               for t in np.linspace(0, 1, 11)]
        sc.chain(pts, list(np.linspace(0.85, 0.3, len(pts))), GLOWG, k=0.25, mat="glow", noise=(0.08, 2.5, 0))
        for i, p in enumerate(pts[2:-1]):  # wisps peeling off and leaves caught in the flow
            o = unit(rng.normal(0, 1, 3) + np.array([0, 0, 0.6]))
            r0 = 0.75 - 0.045 * (i + 2)
            sc.capsule(p, p + o * (r0 + 0.8), 0.2, 0.1, GLOWG, k=0.08, mat="glow")
            if i % 2 == 0:
                sc.ellipsoid(p + o * (r0 + 0.2), (0.5, 0.24, 0.08), (FERN_LT, "#c8862a", FERN)[i % 3],
                             axes=(o, unit(np.cross(o, (0, 0, 1)) + np.array([0, 0, 1e-3]))), k=0.05)
    # and from the raised left sleeve a spiral of light and leaves climbing into the air
    el, wr = f.J["elbowL"], f.J["wristL"]
    s0 = wr - unit(wr - el) * 0.3
    uu, vv = perp_frame(np.array([0, 0, 1.0]))
    for kh in range(2):
        pts = [s0 + (uu * np.cos(kh * np.pi) + vv * np.sin(kh * np.pi)) * 0.3]
        for t in np.linspace(0.1, 1, 10):
            a = kh * np.pi + 2 * np.pi * 1.6 * t
            pts.append(s0 + (uu * np.cos(a) + vv * np.sin(a)) * (0.4 + 1.5 * t) + np.array([0, 0, 6.5 * t]))
        sc.chain(pts, list(np.linspace(0.5, 0.18, len(pts))), GLOWG, k=0.15, mat="glow")
        for i, p in enumerate(pts[2::2]):
            tg = unit(pts[min(2 + 2 * i + 1, len(pts) - 1)] - p + np.array([1e-3, 0, 1e-3]))
            sc.ellipsoid(p + np.array([0, 0, 0.2]), (0.55, 0.26, 0.08), (FERN_LT, "#c8862a", "#a84a22", FERN)[(i + kh) % 4],
                         axes=(tg, unit(np.cross(tg, (0, 0, 1)) + np.array([0, 0, 1e-3]))), k=0.05)
    return f


# ---------------------------------------------------------------- the bean sidhe
def fae_bean_sidhe(sc):
    """Keening: a tall thin woman in a grey shroud whose hem tatters into mist, white hair streaming up and back,
    hands dragging at her face, mouth stretched open in the wail, eyes red from weeping. No stand: the back of the
    shroud pours down in a great arc and pools on the ground, holding her up."""
    SKIN, SHROUD, SHROUD_LT, HAIR = "#d8e0e4", "#8a949c", "#b8c4cc", "#f0f2f0"
    std_material(sc)
    sc.material("satin", SHROUD, SHROUD_LT)
    sc.material("clear", "#c8d8e0")
    fae_base(sc, 12)
    LIFT = 4.2
    f = Figure(sc, SKIN, build="slim", female=True, drop=-LIFT, lean=-0.12, head_tilt=-0.35, head_turn=0.15,
               eye="#c02020", nose=1.0, lips="#6a6a78")
    for sd in (R, L):
        f.leg(sd, (sgn(sd) * 1.4, -1.2, 10.4 + LIFT), (sgn(sd) * 1.2, 0.4, 4.6 + LIFT), foot=(0, -0.3, -1),
              grounded=False)
    f.torso(colour=SHROUD)
    f.shirt(SHROUD, thick=0.2, noise=(0.05, 4, 0))
    sc.cone(0, 0.4, 7.0, 24.4, 5.6, 1.55, SHROUD, folds=7, famp=0.9, expo=2.2, k=0.6,
            noise=(0.18, 2.0, 0))  # shroud, flaring in the wind, its top running up into the waist
    sc.ellipsoid(f.t(0, 0.1, 19.0), (2.0 * f.w + 0.35, 1.75, 2.6), SHROUD, k=0.6, noise=(0.05, 4, 0))  # bodice
    sc.torus(f.t(0, 0.1, 19.6), (0, 0, 1), 1.9 * f.w + 0.4, 0.2, Rv=1.75, colour=SHROUD_LT, k=0.1)  # girdle
    rng = np.random.default_rng(3)
    for i in range(11):  # tattered tails trailing back and down into mist
        a = np.radians(rng.uniform(-30, 210))
        p = np.array([8.0 * np.cos(a), 0.4 + 8.0 * np.sin(a), 7.6])
        p0 = sc.surface(p, (-np.cos(a), -np.sin(a), 0))
        p = (p0 if p0 is not None else np.array([3.5 * np.cos(a), 0.4 + 3.5 * np.sin(a), 7.6])) - \
            np.array([np.cos(a), np.sin(a), 0]) * 0.4
        q = p + (0.8 * np.cos(a), 2.4 + 1.5 * rng.random(), -1.6 - 1.2 * rng.random())
        sc.capsule(p + (0, 0, 0.6), q, 0.5, 0.08, SHROUD_LT, k=0.3, noise=(0.05, 4, 0))
    for sd in (R, L):  # hands dragging at her cheeks, claw-like
        hpnt = f.hp(sgn(sd) * 1.35, -0.7, -0.6)
        place_hand(f, sd, hpnt, (0, 0.2, 1), (-sgn(sd), -0.3, 0), "relaxed", pole=(sgn(sd), 0.3, -1))
        f.sleeve(sd, SHROUD, thick=0.22, flare=0.9, to=0.7, noise=(0.06, 4, 0))
        el = f.J["elbow" + sd]
        sc.capsule(el, el + (sgn(sd) * 0.6, 1.0, -2.6), 0.6, 0.1, SHROUD_LT, k=0.2, noise=(0.05, 4, 0))  # hanging sleeve
    f.head()
    hp = f.hp
    sc.ellipsoid(hp(0, -1.45, -1.05), (0.42, 0.35, 0.65), None, op="s", k=0.12)  # the wail
    sc.ellipsoid(hp(0, -1.3, -1.05), (0.36, 0.2, 0.55), "#2a1018", k=0.05)
    for x in (-0.5, 0.5):  # tear tracks
        sc.capsule(hp(x, -1.55, -0.25), hp(x * 1.1, -1.5, -1.0), 0.06, 0.03, "#b8c8d0", k=0.02, mat="clear")
    f.brows("#c8ccd0", 0.9)
    for i in range(12):  # hair streaming up and back as if in a gale
        a = np.radians(-80 + i * 15)
        r0 = hp(1.2 * np.sin(a), 0.6 + 0.6 * np.cos(a), 1.0)
        pts = [r0]
        for j in range(5):
            t = (j + 1) / 5
            pts.append(r0 + np.array([1.2 * np.sin(a) * t + 0.4 * np.sin(t * 4 + i), 4.2 * t + 0.4 * np.cos(i),
                                      0.9 * t + 1.0 * np.sin(t * 3 + i * 0.7) * t - 1.2 * t * t]))
        sc.chain(pts, [0.42, 0.36, 0.3, 0.24, 0.16, 0.1], HAIR, k=0.25, mat="satin")
    sc.ellipsoid(hp(0, 0.5, 0.9), (1.6, 1.8, 1.1), HAIR, k=0.3, mat="satin")
    # no stand: the back of the shroud pours down in a great arc to the ground and pools there, holding her up
    sc.ellipsoid((0.2, 5.6, 3.4), (3.0, 2.4, 0.55), SHROUD, k=0.5, noise=(0.12, 2.5, 0))  # the pool of cloth
    for j, x in enumerate((-2.2, -0.8, 0.6, 2.0)):
        top = np.array([x, 0.4 + np.sqrt(max(5.0 ** 2 - x * x, 1.0)) - 0.6, 7.6])
        pts = [top + (0, -0.6, 1.4), top, np.array([x * 1.05, 4.6, 5.6]), np.array([x * 1.1, 5.4, 4.2]),
               np.array([x * 1.15, 5.8 + 0.3 * (j % 2), 3.4])]
        sc.chain(pts, [1.25, 1.2, 1.05, 0.95, 0.85], SHROUD if j % 2 else SHROUD_LT, k=0.5, noise=(0.1, 2.5, 0))
    for i in range(5):  # tatters and mist curling off the pooled hem
        a = np.radians(30 + i * 30)
        p = np.array([0.2 + 2.8 * np.cos(a), 5.6 + 2.2 * np.sin(a), 3.5])
        sc.capsule(p, p + np.array([0.9 * np.cos(a), 1.0 * np.sin(a), 0.9 + 0.3 * (i % 2)]), 0.4, 0.08, SHROUD_LT,
                   k=0.25)
    return f


# ---------------------------------------------------------------- more fern soldiers
SPORE, FLINT = "#d8f070", "#5a5a62"


def beam_pts(c, fwd, up, s, g=1.0, spread=1.0):
    """The five beam points of one antler (s = +1 left, -1 right), as antlers() lays them out."""
    side = unit(np.cross(fwd, up)) * s
    return [c + side * 0.3 * g, c + (side * 1.3 * spread + up * 1.1 - fwd * 0.2) * g,
            c + (side * 2.3 * spread + up * 2.6 - fwd * 0.7) * g, c + (side * 2.8 * spread + up * 4.2 - fwd * 1.1) * g,
            c + (side * 2.6 * spread + up * 5.6 - fwd * 1.5) * g]


def long_rifle(sc, P0, d, u):
    """wood_rifle stretched for a sniper: a longer ash barrel, acorn-cup muzzle, a fat reed scope."""
    d, u = unit(d), unit(u)
    wood_rifle(sc, P0, d, u)
    sc.capsule(P0 + d * 5.6, P0 + d * 9.4, 0.17, 0.15, BARK_LT, k=0.05)
    sc.sphere(P0 + d * 7.4, 0.21, BARK, k=0.05)  # another knot
    sc.cylinder(P0 + d * 9.55, d, 0.3, 0.3, 0.1, CONE, k=0.05, noise=(0.03, 9, 0))  # acorn-cup muzzle
    sc.capsule(P0 - d * 0.5 + u * 0.9, P0 + d * 2.7 + u * 0.9, 0.33, None, "#b8b070", k=0.05)  # long reed scope
    for t in (-0.4, 1.1, 2.6):
        sc.torus(P0 + d * t + u * 0.9, d, 0.35, 0.08, colour=CEDAR_DK, k=0.02)
    sc.sphere(P0 + d * 2.85 + u * 0.9, 0.27, "#d8f0ff", k=0.03, mat="gloss")  # dewdrop lens


def fae_psycho(sc):
    """A psychic who keeps her mind in her chest, as nature misremembers it: staggering on a buckled knee, head
    thrown back inside the full helm, both hands clawing at her breastplate, and electric blue-white psychic wisps
    tearing out of her chest between her fingers, cracks of light running across the bark vest."""
    STAGGER = (((-3.0, 1.8, 9.6), (-3.9, 3.9, 4.2), (-0.6, -1, 0.2)), ((0.9, -3.2, 9.0), (2.9, -3.1, 4.1), (0.55, -1, 0)))
    f = fern_soldier(sc, 6, STAGGER, drop=1.2, lean=0.12, twist=0.3, head_turn=-0.35, head_tilt=-0.3)
    sc.material("glow", SPORE, *WISPS)
    rng = np.random.default_rng(66)
    fwd, upv, rgt = unit(rot(f, (0, -1, 0))), unit(rot(f, (0, 0, 1))), unit(rot(f, (-1, 0, 0)))

    def chest(x, z):  # a point on the front of the vest and the outward normal there
        o = f.t(x, -6, z)
        q = sc.surface(o, unit(f.t(x, 0, z) - o))
        return (q if q is not None else f.t(x, -2.0, z)), unit(o - f.t(x, 0, z))

    core, nrm = chest(0.15, 21.4)  # where the mind is kept
    # right hand clawed over the heart side, left hand lower across the ribs, fingers splayed
    qR, nR = chest(0.9, 22.2)
    place_hand(f, R, qR + nR * 0.55, unit(upv * 0.8 - rgt * 0.5), -nR, "relaxed", pole=(-1, 0.2, -0.8))
    qL, nL = chest(-1.0, 20.0)
    place_hand(f, L, qL + nL * 0.55, unit(upv * 0.5 + rgt * 0.8), -nL, "relaxed", pole=(1, 0.3, -0.8))
    finish(sc, f, 6)
    # cracks of light spreading over the vest from the core
    for i in range(7):
        a = i * 2 * np.pi / 7 + 0.3
        pts = [core]
        for j in (1, 2, 3):
            q, _ = chest(0.15 + np.cos(a) * 0.75 * j, 21.4 + np.sin(a) * 0.75 * j + rng.uniform(-0.2, 0.2))
            pts.append(q + nrm * 0.02)
        sc.chain(pts, [0.12, 0.1, 0.08, 0.06], WISPS[i % len(WISPS)], k=0.03, mat="glow")
    sc.sphere(core + nrm * 0.1, 0.45, WISPS[-1], k=0.1, mat="glow")
    # the burst: wisps tearing outward and up from the chest, branching, motes riding the ends
    o0 = core + nrm * 0.2
    for i in range(10):
        a = -1.0 + i * 0.22
        dd = unit(fwd * 1.0 + upv * (0.35 + 0.35 * np.cos(a * 1.7)) + rgt * 0.9 * np.sin(a) + rng.normal(0, 0.12, 3))
        e = o0 + dd * rng.uniform(3.4, 5.8)
        col = WISPS[i % len(WISPS)]
        wisp(sc, o0, e, col, seed=60 + i, curl=0.6, r0=0.22, r1=0.14)
        for j in range(2):
            e2 = e + unit(dd + rng.normal(0, 0.6, 3) + upv * 0.3) * rng.uniform(1.4, 2.6)
            wisp(sc, e, e2, WISPS[(i + 2 + j) % len(WISPS)], seed=160 + 2 * i + j, curl=0.45, r0=0.15, r1=0.12)
            if (i + j) % 3 == 0:
                sc.sphere(e2, 0.24, WISPS[(i + j) % len(WISPS)], k=0.05, mat="glow")
        sc.sphere(e, 0.2, col, k=0.06, mat="glow")
    return f


def fae_psycho_headache(sc):
    """(The earlier fae_psycho, kept as its own model.) A psychic with a splitting headache: staggering on a buckled knee, head wrenched over, both hands clawing at
    her skull, eyes staring, teeth clenched; one antler cracked and bleeding amber sap, the other snapped off (the
    tip lies on the base), and myriad-coloured psychic wisps curling up out of the split crown."""
    STAGGER = (((-3.0, 1.8, 9.6), (-3.9, 3.9, 4.2), (-0.6, -1, 0.2)), ((0.9, -3.2, 9.0), (2.9, -3.1, 4.1), (0.55, -1, 0)))
    f = fern_soldier(sc, 6, STAGGER, drop=1.2, lean=0.2, twist=0.3, head_turn=-0.5, head_tilt=0.25)
    sc.material("glow", SPORE, *WISPS)
    sc.material("satin", "#f0ead8")
    J, hc = f.J, f.J["head"]
    hv = lambda x, y, z: f.hp(x, y, z) - hc  # noqa: E731
    fw = unit(hv(0, -1, 0))
    up0 = unit(hv(0, 0, 1))
    side0 = np.cross(fw, up0)
    roll, pv = -0.45, J["neck"] + (0, 0, 0.5)
    RP = lambda p: rot_point(p, fw, roll, pv)  # noqa: E731
    rv = lambda v: rot_point(v, fw, roll, (0, 0, 0))  # noqa: E731
    # hands: right heel of the hand ground into the temple, left fingers clawing the side of the crown, elbow high
    place_hand(f, R, RP(f.hp(-1.85, -0.55, 0.15)), rv(hv(0.15, 0.3, 1)), rv(hv(1, 0, 0.1)), "relaxed",
               pole=(-1, -0.6, -0.2))
    place_hand(f, L, RP(f.hp(1.7, 0.35, 0.95)), rv(hv(-0.25, -0.35, 1)), rv(hv(-1, 0, -0.35)), "relaxed",
               pole=(1, 0.6, 0.7))
    for sd in (R, L):
        f.sleeve(sd, LEAF, thick=0.2, to=0.8, cuff=BARK_LT)
    night_and_wood(sc, f, 6)
    kit(sc, f, 6)
    rng = np.random.default_rng(66)
    with sc.rotated(fw, roll, pivot=pv):
        hp = f.hp
        sc.capsule(J["neck"], hp(0, 0.25, -1.35), 0.62, 0.58, f.skin, sharp=0.8, k=0.4)
        f.head()
        with sc.dense(1.6):
            for s in (-1, 1):  # brows knotted down at the middle
                sc.capsule(hp(s * 0.15, -1.62, 0.3), hp(s * 0.95, -1.4, 0.72), 0.13, 0.1, "#3a4a22", sharp=0.97, k=0.08)
                e = hp(s * 0.52, -1.48, 0.02)  # staring eyes: white all round a pinprick pupil
                sc.sphere(e, 0.27, "#f0ead8", k=0.03, sharp=1.0)
                sc.sphere(e + fw * 0.2 + up0 * 0.03, 0.11, "#2a1a10", k=0.02, sharp=1.0, mat="gloss")
            # grimace: lips drawn back off clenched teeth
            sc.ellipsoid(hp(0, -1.66, -1.0), (0.62, 0.36, 0.27), None, op="s", k=0.06)
            sc.box(hp(0, -1.44, -1.0), (0.54, 0.13, 0.23), 0.06, "#f0ead8", axes=(side0, fw), k=0.04, sharp=1.0)
            sc.capsule(hp(-0.5, -1.56, -1.0), hp(0.5, -1.56, -1.0), 0.045, None, "#2a1010", k=0.01, sharp=1.0)
            for x in (-0.3, -0.1, 0.1, 0.3):
                sc.point(hp(x, -1.58, -0.88), "#2a1010")
                sc.point(hp(x, -1.58, -1.12), "#2a1010")
        for i in range(11):  # wild moss hair
            a = i * 2 * np.pi / 11 + rng.uniform(-0.2, 0.2)
            r0 = hp(1.2 * np.cos(a), 0.4 + 1.3 * np.sin(a), 1.2)
            out = unit(r0 - hc + up0 * 0.6)
            pts = [r0, r0 + out * 1.2 + rng.normal(0, 0.3, 3), r0 + out * 2.2 + rng.normal(0, 0.4, 3) - up0 * 0.6]
            sc.chain(pts, [0.42, 0.3, 0.14], MOSS, k=0.25, noise=(0.04, 8, 0))
        sc.ellipsoid(hp(0, 0.35, 0.55), (1.6, 1.85, 1.65), MOSS, k=0.2, noise=(0.05, 7, 1),
                     clip=(unit(hv(0, -0.75, -0.66)), hp(0, -0.6, 0.55)), clipk=0.15)
        # antlers from the skull: left cracked and bleeding sap, right snapped
        c = hp(0, 0.3, 1.75)
        g = 0.62
        P = beam_pts(c, fw, up0, 1, g)
        sc.chain(P, [0.22, 0.18, 0.15, 0.12, 0.12], ANTLER, k=0.1)
        sc.torus(P[0] + side0 * 0.06, side0, 0.25, 0.1, colour=shade(ANTLER, 0.85), k=0.05)
        for i in (1, 2, 3):
            b = P[i]
            sc.capsule(b, b + (fw * 0.8 + up0 * 0.75) * (1.5 - 0.15 * i) * g, 0.13, 0.07, ANTLER, k=0.06)
        crack = (P[1] + P[2]) / 2
        sc.capsule(crack - up0 * 0.4 + fw * 0.12, crack + up0 * 0.5 + fw * 0.12, 0.05, None, "#3a2a1a", k=0.01)
        sap = [crack + fw * 0.12]
        for x, z in ((0.55, 1.2), (0.62, 0.6), (0.7, 0.15), (0.95, -0.45), (1.05, -1.0)):
            q = sc.surface(hp(x, -4, z), -fw)
            if q is not None:
                sap.append(q + fw * 0.05)
        sc.chain(sap, [0.14] * len(sap), AMBER, k=0.08, mat="glow")
        sc.sphere(sap[-1] - up0 * 0.15, 0.2, AMBER, k=0.05, mat="glow")  # the drip
        Q = beam_pts(c, fw, up0, -1, g)
        brk = Q[1] + (Q[2] - Q[1]) * 0.45
        sc.chain([Q[0], Q[1], brk], [0.22, 0.18, 0.16], ANTLER, k=0.1)
        sc.torus(Q[0] - side0 * 0.06, side0, 0.25, 0.1, colour=shade(ANTLER, 0.85), k=0.05)
        bd = unit(brk - Q[1])
        for j in range(4):  # splinters at the break
            o = unit(bd + rng.normal(0, 0.45, 3))
            sc.capsule(brk, brk + o * rng.uniform(0.35, 0.6), 0.12, 0.05, shade(ANTLER, 1.05), k=0.03)
        sc.chain([brk, brk + bd * 0.4 - up0 * 0.25, brk - up0 * 0.8 + side0 * 0.1], [0.12, 0.12, 0.17], AMBER, k=0.05,
                 mat="glow")
        # the psychic burst: myriad-coloured wisps curling up out of the split crown (as rd_psycho's), branching,
        # with a few glowing spore motes riding the ends
        o0 = hp(0.35, 0.1, 1.9)
        for i in range(10):
            a = -0.9 + i * 0.21
            dd = unit(up0 * 1.0 + side0 * (0.25 + 0.7 * np.sin(a)) + fw * (0.6 * np.cos(a) - 0.35)
                      + rng.normal(0, 0.15, 3))
            e = o0 + dd * rng.uniform(3.6, 6.2)
            col = WISPS[i % len(WISPS)]
            wisp(sc, o0, e, col, seed=60 + i, curl=0.6, r0=0.22, r1=0.14)
            for j in range(2):  # branching tendrils curling on from each end
                e2 = e + unit(dd + rng.normal(0, 0.6, 3) + up0 * 0.3) * rng.uniform(1.4, 2.6)
                wisp(sc, e, e2, WISPS[(i + 2 + j) % len(WISPS)], seed=160 + 2 * i + j, curl=0.45, r0=0.15, r1=0.12)
                if (i + j) % 3 == 0:
                    sc.sphere(e2, 0.24, WISPS[(i + j) % len(WISPS)], k=0.05, mat="glow")
            sc.sphere(e, 0.2, col, k=0.06, mat="glow")
    with sc.part("base"):  # the snapped-off antler tip lying on the base
        b0 = np.array([4.6, -5.6, 3.25])
        sc.chain([b0, b0 + (1.4, -0.4, 0.15), b0 + (2.6, -1.4, 0.2)], [0.2, 0.17, 0.12], ANTLER, k=0.08)
        sc.capsule(b0 + (1.4, -0.4, 0.15), b0 + (1.7, 0.6, 0.6), 0.13, 0.07, ANTLER, k=0.05)
    f.J["head"] = RP(hc)
    return f


def fae_radio(sc):
    """Radio operator mid-stride, calling it in: a hollow-gourd set on her back with a bark face, knot dials, a
    pinecone battery and a sapling antenna bowing behind; a seed-pod handset at her ear on a twisted vine cord, the
    other arm flung out pointing the target."""
    f = fern_soldier(sc, 7, STRIDE, drop=0.9, lean=0.16, twist=-0.4, head_turn=-0.35, head_tilt=-0.05)
    sc.material("satin", GOURD)
    hc = f.J["head"]
    hv = lambda x, y, z: f.hp(x, y, z) - hc  # noqa: E731
    # pointing hand, flat, out over her right side
    pd = unit(rot(f, (-0.85, -0.55, 0.32)))
    place_hand(f, R, f.J["shoulderR"] + pd * 6.6, pd, (0, 0, -1), "open", pole=(-0.3, 0.6, -1))
    # handset at the left ear: fingers up, palm to the cheek, the pod running ear to mouth
    n = unit(hv(-1, 0, 0))
    a = unit(hv(-0.1, -0.9, -0.5))
    a = unit(a - n * np.dot(a, n))
    place_hand(f, L, f.hp(1.95, -0.5, -0.55), np.cross(n, a), n, "grip", pole=(1, 0.3, -1))
    g = f.J["gripL"]
    finish(sc, f, 7, fronds=False)
    sc.capsule(g - a * 0.9, g + a * 1.0, 0.36, 0.3, "#7a8a3a", k=0.1)  # seed-pod handset
    for t in (-0.5, 0.0, 0.5):
        sc.torus(g + a * t, a, 0.36, 0.05, colour="#5a6a2a", k=0.02)  # pod ridges
    sc.capsule(g + a * 1.0, g + a * 1.4, 0.18, 0.1, BARK, k=0.05)  # stalk
    # the gourd set on the back
    b = f.t(0, 3.5, 20.4)
    X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    sc.ellipsoid(b, (2.0, 1.45, 2.5), GOURD, axes=(X, Y), k=0.3)
    sc.sphere(b + (0, 0, 2.6), 1.05, GOURD, k=0.5)  # bottle neck
    sc.capsule(b + (0, 0, 3.3), b + (0, 0, 3.9), 0.45, 0.4, CEDAR_DK, k=0.1)  # stopper
    for z, rr in ((-1.2, 1.85), (0.9, 1.9)):
        sc.torus(b + (0, 0, z), (0, 0, 1), rr + 0.1, 0.13, Rv=rr * 0.72 + 0.12, u=X, colour=MOSS, k=0.04)  # vine hoops
    q = sc.surface(b + Y * 5 + (0, 0, 0.2), -Y)
    face = (q if q is not None else b + Y * 1.4) - Y * 0.15
    sc.box(face, (1.25, 0.95, 0.16), 0.12, BARK_LT, axes=(X, (0, 0, 1)), k=0.1, noise=(0.03, 6, 1))  # bark face
    for i, (x, z) in enumerate(((-0.6, 0.35), (0.2, 0.4), (0.75, -0.3))):
        sc.cylinder(face + X * x + (0, 0, z) + Y * 0.2, Y, 0.24 if i < 2 else 0.32, 0.12, 0.05, CEDAR_DK, k=0.03)
        sc.capsule(face + X * x + (0, 0, z) + Y * 0.3, face + X * (x + 0.12) + (0, 0, z + 0.15) + Y * 0.3, 0.06, None,
                   ANTLER, k=0.01)  # dial pointer
    for x in (-0.7, -0.4, -0.1):
        sc.sphere(face + X * x + (0, 0, -0.45) + Y * 0.18, 0.12, AMBER, k=0.02, mat="glow")  # firefly lamps
    pinecone(sc, b + Y * 0.4 + (0, 0, -2.6), X, 0.7)  # pinecone battery slung underneath
    for sd in (R, L):
        sh = f.J["shoulder" + sd]
        sc.chain([sh + (0, -0.2, 0.7), sh + rot(f, (0, 1.4, 0.5)), b + rot(f, (sgn(sd) * 1.0, -1.1, 1.4))],
                 [0.16, 0.16, 0.16], MOSS, k=0.05)
        sc.chain([f.t(sgn(sd) * 1.9, 1.2, 18.0), b + rot(f, (sgn(sd) * 1.1, -1.0, -1.6))], [0.15, 0.15], MOSS,
                 k=0.05)
    # sapling antenna from the gourd's shoulder, bowing back, a few leaves and a tuft
    a0 = b + rot(f, (-1.1, 0.2, 1.4))
    pts = [a0 + rot(f, (-0.3 * t, 0.9 * t * t, 7.6 * t)) for t in np.linspace(0, 1, 7)]
    sc.chain(pts, [0.26, 0.22, 0.19, 0.16, 0.14, 0.12, 0.1], BARK_LT, k=0.05)
    for j, p in enumerate(pts[2:], 2):
        s_ = 1 if j % 2 else -1
        o = unit(rot(f, (s_, 0.3, 0.5)))
        sc.capsule(p, p + o * 0.5, 0.1, 0.08, BARK_LT, k=0.03)
        sc.ellipsoid(p + o * 0.85, (0.42, 0.13, 0.22), FERN_LT if j % 2 else FERN, axes=(o, rot(f, (0, 1, 0))), k=0.04)
    for j in range(3):
        o = unit(rot(f, ((j - 1) * 0.6, 0.4, 1.0)))
        sc.ellipsoid(pts[-1] + o * 0.45, (0.16, 0.14, 0.55), FERN_LT, axes=(rot(f, (1, 0, 0)), rot(f, (0, 1, 0))),
                     k=0.06)
    # twisted vine cord, handset to gourd, hanging in a loop
    e = g + a * 1.3
    p1 = f.t(3.6, -0.6, 19.2)
    p2 = b + rot(f, (2.0, -0.2, -0.6))
    sc.chain([e, e + (0.2, -0.1, -1.6), p1, (p1 + p2) / 2 + (0.3, 0, -0.6), p2], [0.13] * 5, MOSS, k=0.05,
             noise=(0.03, 10, 2))
    return f


def fae_axe(sc):
    """An axe-mad charge, mid-leap, back foot kicked up: a flint axe whirled up over her right side, an antler-
    headed hatchet trailing low behind, braid flying, berry-juice war paint smeared across her helm."""
    # thigh and shin of the kicked-up back leg match the planted leg's lengths (about 5.8 and 6.1)
    RUN = (((-2.1, 2.3, 9.5), (-2.1, 8.0, 7.9), (-0.2, -0.4, -1)), ((2.0, -3.6, 10.2), (2.3, -4.4, 4.1), (0.25, -1, 0)))
    f = fern_soldier(sc, 8, RUN, drop=1.3, lean=0.34, twist=-0.5, head_turn=0.15, head_tilt=-0.12, lifted=R, build="avg")
    # right: flint axe raised high and out to her right, blade forward
    d1 = unit(rot(f, (-0.35, 0.45, 0.82)))
    g1 = f.J["shoulderR"] + rot(f, (-3.2, -0.6, 4.0))
    hold_shaft(f, R, g1, d1, rot(f, (1, 0.2, 0)), pole=(-1, 0.1, -0.4))
    g1 = f.J["gripR"]
    with sc.scaled(HEROIC, pivot=g1):
        sc.capsule(g1 - d1 * 1.3, g1 + d1 * 5.2, 0.24, 0.21, CEDAR, k=0.05, noise=(0.02, 7, 1))
        sc.sphere(g1 - d1 * 1.4, 0.3, BARK, k=0.05)  # knob
        top = g1 + d1 * 4.4
        bl = rot(f, (0, -1, 0.3))
        bl = unit(bl - d1 * np.dot(bl, d1))
        w = np.cross(d1, bl)
        sc.ellipsoid(top + bl * 1.35, (0.24, 1.25, 1.15), FLINT, axes=(w, bl), k=0.06, sharp=0.97,
                     noise=(0.06, 6, 0))  # knapped flint blade
        sc.capsule(top + bl * 2.3 - d1 * 0.9, top + bl * 2.3 + d1 * 0.9, 0.12, None, "#8a8a92", k=0.03)  # edge bevel
        for t in np.linspace(-0.45, 0.45, 4):
            sc.torus(top + d1 * t, d1, 0.3, 0.08, colour=MOSS, k=0.03)  # vine lashing
        sc.chain([top - bl * 0.2, top - bl * 1.1 + d1 * 0.2, top - bl * 1.8 + d1 * 0.7], [0.22, 0.16, 0.1], ANTLER,
                 k=0.06)  # antler-tine back spike
    # left: antler hatchet trailing low behind
    d2 = unit(rot(f, (0.4, 0.75, -0.55)))
    g2 = f.J["shoulderL"] + rot(f, (1.9, 2.6, -5.2))
    hold_shaft(f, L, g2, d2, rot(f, (-1, 0, 0.2)), pole=(1, 0.4, -0.3))
    g2 = f.J["gripL"]
    with sc.scaled(HEROIC, pivot=g2):
        sc.capsule(g2 - d2 * 1.0, g2 + d2 * 3.8, 0.22, 0.2, CEDAR_DK, k=0.05, noise=(0.02, 7, 1))
        top2 = g2 + d2 * 3.3
        bl2 = np.array([0, 0, -1.0])
        bl2 = unit(bl2 - d2 * np.dot(bl2, d2))
        w2 = np.cross(d2, bl2)
        sc.chain([top2 - d2 * 0.6 + bl2 * 0.2, top2 + bl2 * 1.2 - d2 * 0.4, top2 + bl2 * 1.8 + d2 * 0.3,
                  top2 + bl2 * 1.3 + d2 * 1.1], [0.34, 0.42, 0.36, 0.18], ANTLER, k=0.2)  # palmate antler crescent
        sc.ellipsoid(top2 + bl2 * 1.2 + d2 * 0.2, (0.18, 0.9, 0.85), ANTLER, axes=(w2, bl2), k=0.15)
        for t in (-0.3, 0.4):
            sc.capsule(top2 + d2 * t - bl2 * 0.1, top2 + d2 * t - bl2 * 0.9 + d2 * 0.3, 0.15, 0.07, ANTLER, k=0.05)
        for t in np.linspace(-0.4, 0.4, 3):
            sc.torus(top2 + d2 * t, d2, 0.28, 0.08, colour=MOSS, k=0.03)
    finish(sc, f, 8, hair=False)
    hp = f.hp
    sc.chain([hp(0, 1.0, -0.3), hp(-0.3, 2.2, -0.9), hp(-0.2, 3.6, -1.1), hp(0.3, 4.8, -0.7)], [0.5, 0.42, 0.34, 0.2],
             MOSS, k=0.2, noise=(0.05, 7, 0))  # braid flying out behind
    fwd = f.hp(0, -1, 0) - f.J["head"]
    for x in np.linspace(-1.6, 1.6, 15):  # berry-juice war paint smeared across the helm face below the slit
        for z in (-0.45, -0.25):
            q = sc.surface(hp(x, -4.5, z + 0.15 * np.sin(x * 3)), -fwd)
            if q is not None:
                sc.point(q, BERRY)
    return f


def fae_sniper(sc):
    """Sitting low behind a split stump, knees up, the long carved rifle laid in the stump's fork and her cheek on
    the stock; a fern frond hangs over her eye from the helmet band."""
    SIT = (((-2.4, -4.4, 8.6), (-2.6, -6.8, 4.0), (-0.2, -1, 0)), ((3.8, -4.0, 7.4), (2.4, -7.4, 4.0), (0.3, -1, 0)))
    f = fern_soldier(sc, 9, SIT, drop=12.3, lean=0.3, twist=-0.7, head_turn=-0.15, head_tilt=0.3)
    sc.ellipsoid(f.J["pelvis"] - (0, 0, 0.8), (2.0, 1.7, 1.0), PINE, k=0.5)  # seat on the ground
    P0, d, u = shouldered(f, pitch=0.03)
    P0, H = big_hold(f, P0, d, u, fore=1.9, poleR=(-1, 0.3, -0.7), poleL=(0.4, -0.2, -1))
    with sc.scaled(HEROIC, pivot=H):
        long_rifle(sc, P0, d, u)
    # the stump: a split trunk, its fork cradling the barrel
    fork = H + (P0 + d * 3.0 - H) * HEROIC
    s = unit(np.cross(d, (0, 0, 1)))
    xy = fork[:2] * min(1.0, 7.0 / max(np.linalg.norm(fork[:2]), 1e-6))  # the stump stands well inside the base
    st = np.array([xy[0], xy[1], 3.0])
    top = fork - (0, 0, 1.2)
    sc.capsule(st + (0, 0, 0.2), top, 1.55, 1.1, BARK, k=0.3, noise=(0.06, 5, 1))
    for i in range(5):  # roots, spreading over the base
        a = i * 2 * np.pi / 5 + 0.4
        rr = 1.8 if np.dot((np.cos(a), np.sin(a)), xy) > 0 else 2.3
        sc.capsule(st + (0, 0, 1.0), st + (rr * np.cos(a), rr * np.sin(a), 0.25), 0.6, 0.25, BARK, k=0.25)
    for sg in (-1, 1):
        sc.capsule(top, fork + s * sg * 0.72 + (0, 0, 0.6), 0.6, 0.3, BARK_LT, k=0.15, noise=(0.03, 6, 1))
    sc.ellipsoid(top + (0.3, 0.2, -0.6), (1.0, 0.8, 0.6), MOSS, k=0.3, noise=(0.05, 6, 0))  # moss
    frond(sc, top - s * 0.9 + (0, 0, -0.4), -s + np.array([0, 0, 0.5]), (0, 0, 1), 2.4, FERN, n=6)
    finish(sc, f, 9)
    frond(sc, f.hp(-1.6, -0.6, 0.9), f.hp(-0.3, -1, -0.4) - f.J["head"], (0, 0, 1), 2.6, FERN_LT, n=7)
    return f


def fae_ghillie(sc):
    """Prone, almost invisible: lying flat under a ghillie of hanging moss, lichen strips and fern fronds, one leg
    drawn up, the long rifle wrapped in moss and laid out ahead; only the antlers and the dewdrop lens give her away.
    Built standing, then laid down with sc.rotated; on a larger base."""
    materials(sc)
    fae_base(sc, 10, radius=13.0)
    A, YAW = 1.44, -0.95
    f = Figure(sc, no_skin(sc, 10), build="slim", female=True, drop=0.0, eye=AMBER, nose=0.85, lips="#7a4a3a",
               lean=-0.06, head_tilt=-1.3, head_turn=-0.2)
    gloved(sc, f)
    f._seed = 10
    # rotation about X that lays the standing figure face down with the hips at H
    c, s_ = np.cos(A), np.sin(A)
    h0 = np.array([0, 0.1, 16.3])
    H = np.array([0, 3.2, 4.3])
    R2 = np.array([[c, -s_], [s_, c]])
    pvyz = np.linalg.solve(np.eye(2) - R2, H[1:] - R2 @ h0[1:])
    pv = np.array([0.0, pvyz[0], pvyz[1]])
    Pf = lambda p: rot_point(p, (1, 0, 0), A, pv)  # noqa: E731
    Pi = lambda p: rot_point(p, (1, 0, 0), -A, pv)  # noqa: E731
    Vi = lambda v: rot_point(v, (1, 0, 0), -A, (0, 0, 0))  # noqa: E731
    # prone-frame targets (head toward -Y, before the yaw)
    shR = Pf(f.J["shoulderR"])
    d = unit((0.06, -1, 0.04))
    u = np.array([0, 0, 1.0])
    butt = shR + np.array([0.45, -0.7, -0.15])
    P0 = butt + d * 3.2 + u * 0.25 + d * (HEROIC - 1) * 3.4  # pushed forward: the rifle grows about the hand
    H = P0 - unit(u - d * 0.25) * 0.85
    legsP = {R: ((-4.8, 7.6, 4.0), (-3.8, 12.0, 4.3)), L: ((2.6, 8.8, 4.0), (2.4, 13.6, 4.0))}
    with sc.rotated((0, 0, 1), YAW, pivot=(0, 0, 3.0)):
        with sc.rotated((1, 0, 0), A, pivot=pv):
            for sd in (R, L):
                kn, an = legsP[sd]
                f.leg(sd, Pi(kn), Pi(an), foot=Vi((0, 0.35, -1)), grounded=False)
            f.trousers(LEAF, thick=0.24)
            for sd in (R, L):  # boots, toes dug into the ground
                kn, an = f.J["knee" + sd], f.J["ankle" + sd]
                top = an + (kn - an) * 0.55
                sc.capsule(an, top, 0.62, 0.72, BARK, sharp=0.9, k=0.3)
                fd = Vi((0.15 * sgn(sd), 0.3, -1))
                sc.ellipsoid(an + fd * 0.9, (0.7, 0.6, 1.5), BARK, axes=((1, 0, 0), np.cross(fd, (1, 0, 0))), k=0.3,
                             sharp=0.9)
            f.torso(colour=PINE)
            f.shirt(PINE, thick=0.22)
            f.shirt(CEDAR_DK, thick=0.42, noise=(0.07, 5, 1))
            hold(f, Pi(P0), Vi(d), Vi(u), fore=2.6, left=False, poleR=Vi((-1, 0.2, -1)))
            place_hand(f, L, Pi(H + (P0 + d * 2.6 - H) * HEROIC), Vi(np.cross(d, u)), Vi(u), pole=Vi((0.6, 0.2, -1)))
            finish(sc, f, 10, fronds=False, down=Vi((0, 1.0, -0.3)), wind=False)
        # ------- prone frame: the rifle, wrapped, and the ghillie draped over everything
        rng = np.random.default_rng(10)
        with sc.scaled(HEROIC, pivot=H):
            wood_rifle(sc, P0, d, u, scope_right=True)  # heroic girth; scope on the right side, utterly useless
            sv = unit(np.cross(d, u))
            for t in np.linspace(2.0, 5.6, 5):  # moss wraps and strips on the barrel
                p = P0 + d * t
                sc.torus(p, d, 0.25, 0.12, colour=MOSS, k=0.05, noise=(0.03, 9, 0))
                sc.capsule(p - u * 0.15, p - u * 0.9 + sv * rng.uniform(-0.4, 0.4) + d * 0.2, 0.14, 0.1,
                           LICHEN if t > 3.5 else MOSS, k=0.05)
        cols = (MOSS, MOSS, LICHEN, FERN, "#4a5a2a", BARK_LT)
        for i in range(320):
            x, y = rng.uniform(-5.6, 5.0), rng.uniform(-6.5, 14.0)
            q = sc.surface((x, y, 12.0), (0, 0, -1))
            if q is None or q[2] < 3.9:
                continue
            col = cols[i % len(cols)]
            out = unit(np.array([np.sign(x) * 0.8 if abs(x) > 0.6 else rng.uniform(-0.5, 0.5),
                                 rng.uniform(-0.2, 0.3), -1.0]))
            Ls = rng.uniform(0.8, 2.0) * (1.4 if abs(x) > 1.5 else 0.8)
            side = unit(np.cross(out, (0, 0, 1)) + np.array([0, 1e-3, 0]))
            gauze(sc, q + (0, 0, 0.05), out, side, Ls, rng.uniform(0.3, 0.45), col, rng, floor=3.3, n=2)
            if i % 4 == 0:
                sc.ellipsoid(q + (0, 0, 0.1), (0.8, 0.7, 0.22), MOSS if i % 2 else "#4a6a2a", k=0.2,
                             noise=(0.05, 8, 0))
        for i, (x, y) in enumerate(((-1.6, -1.0), (1.4, 1.8), (-0.6, 5.5), (1.2, 9.0), (-2.6, 12.0), (0.3, -3.6))):
            q = sc.surface((x, y, 12.0), (0, 0, -1))
            if q is not None:  # fern fronds stuck up through the netting
                frond(sc, q - (0, 0, 0.2), (x * 0.3, 0.6, 1.0), (0, 1, 0.2), 3.0 + 0.4 * (i % 2),
                      FERN if i % 2 else FERN_LT)
    f.J["head"] = rot_point(Pf(f.J["head"]), (0, 0, 1), YAW, (0, 0, 3.0))
    return f


def fae_cursed_blade(sc):
    """Dragged forward by her own sword: leaning back on her heels, the right arm hauled out and down after a
    serrated, toothed, blood-dark blade with a lidless amber eye at the guard; swollen black veins run up out of the
    hilt and wind round her forearm into the vambrace; the free arm flung back for balance, fingers clawed."""
    BLOOD, VEIN, TOOTH = "#5a0e18", "#2e0a1c", "#e8dcc0"
    DRAG = (((-3.4, -3.8, 9.0), (-4.0, -5.8, 4.1), (-0.5, -1, 0)), ((2.6, 2.4, 9.9), (3.4, 5.0, 4.2), (0.3, -1, 0.2)))
    f = fern_soldier(sc, 11, DRAG, drop=1.5, lean=-0.14, twist=-0.65, head_turn=-0.25, head_tilt=0.22)
    sc.material("gloss", BLOOD)
    sc.material("matte", VEIN)
    sc.material("satin", TOOTH)
    d = unit(rot(f, (-0.25, -1, -0.42)))
    g = f.J["shoulderR"] + rot(f, (-1.3, -5.6, -2.4))
    hold_shaft(f, R, g, d, rot(f, (1, 0, 0.3)), pole=(-1, 0.3, -0.5))
    g = f.J["gripR"]
    place_hand(f, L, f.J["shoulderL"] + rot(f, (3.0, 3.6, 1.4)), rot(f, (0.5, 0.8, 0.35)), (0, 0, -1), "open",
               pole=(1, 0.2, -1))
    finish(sc, f, 11)
    rng = np.random.default_rng(111)
    face = np.array([0, -1.0, 0.25])
    face = unit(face - d * np.dot(face, d))
    w = np.cross(d, face)
    with sc.scaled(HEROIC, pivot=g):  # heroic scale, grown about the fist
        # hilt: a root-wrapped grip, a knot pommel, a guard of twisted roots with thorns
        sc.capsule(g - d * 1.0, g + d * 0.8, 0.24, None, BARK, k=0.05, noise=(0.03, 8, 0))
        sc.sphere(g - d * 1.15, 0.36, BLOOD, k=0.08, noise=(0.03, 8, 0))
        gd = g + d * 0.95
        sc.chain([gd - w * 1.3 + d * 0.5, gd - w * 0.5, gd + w * 0.5, gd + w * 1.3 + d * 0.5], [0.14, 0.24, 0.24, 0.14],
                 BARK, k=0.1)
        for sg in (-1, 1):
            sc.capsule(gd + w * sg * 0.9, gd + w * sg * 1.2 - d * 0.5 + face * 0.2, 0.12, 0.04, THORN, k=0.03)
        # the blade: a wavy, tapering slab of blood-dark wood, flat to the viewer, toothed along both edges
        b0, Lb = gd + d * 0.2, 7.6
        n = 9
        spine = [b0 + d * Lb * t + w * 0.22 * np.sin(3 * np.pi * t) for t in np.linspace(0, 1, n)]
        for i in range(n - 1):
            t = i / (n - 1)
            a, b = spine[i], spine[i + 1]
            sc.ellipsoid((a + b) / 2, (0.9 * (1 - 0.7 * t) + 0.14, np.linalg.norm(b - a) * 0.7, 0.19), BLOOD,
                         axes=(w, unit(b - a)), k=0.12, sharp=0.97, noise=(0.03, 7, 0))
            for sg in (-1, 1):  # teeth
                e = (a + b) / 2 + w * sg * (0.86 * (1 - 0.7 * t) + 0.08)
                sc.capsule(e - w * sg * 0.12, e + w * sg * 0.38 + d * 0.22, 0.13, 0.04, TOOTH, k=0.03)
        sc.capsule(spine[-1], spine[-1] + d * 0.9, 0.16, 0.05, BLOOD, k=0.05)  # point
        for t in (0.35, 0.6):  # thorns on the flat
            p = b0 + d * Lb * t + w * 0.22 * np.sin(3 * np.pi * t)
            sc.capsule(p + face * 0.1, p + face * 0.45 - d * 0.15, 0.12, 0.04, THORN, k=0.03)
        for t, sg in ((0.25, 1), (0.5, -1), (0.75, 1)):  # blood dripping off the edges
            p = b0 + d * Lb * t + w * sg * 0.45 * (1 - 0.7 * t)
            sc.chain([p, p + (0, 0, -0.5), p + (0, 0, -0.9)], [0.13, 0.12, 0.16], BLOOD, k=0.05)
        # the eye at the guard
        e = b0 + d * 0.95
        sc.ellipsoid(e + face * 0.14, (0.66, 0.55, 0.24), BLOOD, axes=(w, d), k=0.1)  # lids
        sc.sphere(e + face * 0.2, 0.42, "#f0e8c0", k=0.03, sharp=1.0)
        sc.sphere(e + face * 0.46, 0.24, AMBER, k=0.02, sharp=1.0, mat="glow")
        sc.capsule(e + face * 0.66 - d * 0.16, e + face * 0.66 + d * 0.16, 0.08, None, "#0c0a08", k=0.01, sharp=1.0)
    # swollen veins: out of the pommel and guard, wound round the forearm, into the vambrace
    el, wr = f.J["elbowR"], f.J["wristR"]
    ax = unit(wr - el)
    u, v = perp_frame(ax)
    fr = 0.62 * f.m ** 0.8 + 0.2 + 0.42
    for k_ in range(4):
        ph = k_ * np.pi / 2 + 0.3
        pts = [g + d * 0.4 + (w * np.cos(ph) + face * np.sin(ph)) * 0.25]
        for t in np.linspace(1.0, 0.15, 5):
            th = ph + (1 - t) * 1.6
            pts.append(el + (wr - el) * t + (u * np.cos(th) + v * np.sin(th)) * (fr + 0.05 * (1 - t)))
        sc.chain(pts, [0.17, 0.2, 0.18, 0.17, 0.16, 0.15], VEIN, k=0.06, noise=(0.03, 9, 0))
        for p in pts[2:5]:
            if rng.random() < 0.6:
                sc.sphere(p + rng.normal(0, 0.05, 3), 0.24, BLOOD, k=0.06)  # pulsing knots
    return f


def fae_owl_wizard_b(sc):
    """The first owl-wizard design, kept as its own model. Owl-faced and elk-antlered, in a robe of layered feathers, arms flung up over a whirl of leaves and light
    rising from a ring of mushrooms; inside the whirl something is half-made: three pale eyes at odd heights, a
    hint of a jaw, a branch that might be a limb."""
    materials(sc)
    fae_base(sc, 9)
    FEATHER, FEATHER_LT, DISC, GLOWG = "#7a6248", "#b89a72", "#e8dcc4", "#c8ffb0"
    sc.material("satin", FEATHER, FEATHER_LT, DISC)
    sc.material("glow", GLOWG)
    f = Figure(sc, "#8a7a5a", build="slim", drop=-0.4, lean=-0.06, twist=0.0, head_tilt=-0.15, head_turn=0.1,
               eye="#f0a020")
    legs(f, (((-1.8, 1.0, 10.6), (-2.0, 1.6, 4.1), (-0.3, -1, 0)), ((1.8, 0.6, 10.6), (2.0, 0.8, 4.1), (0.3, -1, 0))))
    f.boots(BARK, height=0.4)
    f.torso(colour=FEATHER)
    f.shirt(FEATHER, thick=0.25)
    sc.cone(0, 0.9, 3.3, 18.0, 4.0, 2.5, FEATHER, folds=8, famp=0.4, expo=1.7, k=0.35)  # robe
    rng = np.random.default_rng(4)
    with sc.dense(1.3):
        for row in range(7):  # layered feathers down the robe, overlapping like a wing
            z = 17.5 - row * 2.0
            rr = 2.7 + (17.5 - z) * 0.14
            for i in range(9):
                a = np.radians(120 + i * 37 + row * 13)
                p = np.array([rr * np.cos(a), 0.9 + rr * np.sin(a), z])
                out = unit(p - np.array([0, 0.9, z]))
                q = sc.surface(p + out * 3, -out)
                if q is None:
                    continue
                sc.ellipsoid(q + out * 0.05 - (0, 0, 0.6), (0.7, 0.14, 1.2), FEATHER_LT if (i + row) % 3 == 0 else FEATHER,
                             axes=(np.cross((0, 0, 1), out), out), k=0.12)
    for sd in (R, L):  # feather mantle over the shoulders
        sh = f.J["shoulder" + sd]
        for j in range(4):
            sc.ellipsoid(sh + (sgn(sd) * (0.3 + 0.35 * j), 0.3, 0.4 - 0.45 * j), (1.2, 1.1, 0.5), FEATHER_LT if j % 2 else FEATHER,
                         k=0.2)
    # arms flung up and out, fingers spread, wide feathered sleeves hanging
    for sd, off in ((R, (-2.6, -2.8, 5.0)), (L, (2.9, -2.2, 4.4))):
        place_hand(f, sd, f.J["shoulder" + sd] + np.array(off), unit((sgn(sd) * 0.4, -0.5, 1.0)), (0, -1, -0.3), "open",
                   pole=(sgn(sd), 0.5, -0.6))
        f.sleeve(sd, FEATHER, thick=0.25, flare=0.25, to=0.8)
        el, wr = f.J["elbow" + sd], f.J["wrist" + sd]
        for j in range(4):  # flight feathers hanging from the forearm
            p = el + (wr - el) * (0.2 + 0.2 * j)
            sc.ellipsoid(p - (0, 0, 1.3), (0.2, 0.55, 1.5), FEATHER_LT if j % 2 else FEATHER, k=0.15)
    # head: an owl's facial disc, huge eyes, hooked beak, feathered all round, elk antlers
    hc = f.J["head"]
    fw = unit(f.hp(0, -1, 0) - hc)
    up = unit(f.hp(0, 0, 1) - hc)
    side = np.cross(fw, up)
    F = Frame(hc, fw, up, 1.0)
    sc.ellipsoid(hc, (2.1, 1.9, 2.0), FEATHER, k=0.4)
    sc.ellipsoid(F(0, 1.0, -0.2), (1.9, 0.7, 1.7), DISC, axes=(side, fw), k=0.4)  # facial disc
    sc.torus(F(0, 1.25, -0.2), fw, 1.75, 0.2, Rv=1.6, u=side, colour=FEATHER, k=0.15)  # disc ruff
    for x in (-1, 1):
        e = F(x * 0.72, 1.45, 0.05)
        sc.sphere(e, 0.62, "#f0a020", k=0.04, sharp=1.0, mat="glow")
        sc.sphere(e + fw * 0.3, 0.38, "#0c0a08", k=0.02, sharp=1.0, mat="gloss")
        sc.sphere(e + fw * 0.52 + up * 0.18 + side * 0.12 * x, 0.09, "#ffffff", k=0.01, sharp=1.0)
        sc.capsule(F(x * 1.25, 1.35, 0.75), F(x * 0.2, 1.65, 0.45), 0.16, 0.08, FEATHER, k=0.1)  # stern brows
    sc.capsule(F(0, 1.6, -0.35), F(0, 2.1, -1.0), 0.28, 0.06, "#3a3430", k=0.06)  # hooked beak
    antlers(sc, F(0, -0.1, 1.6), fw, up, size=1.0, tines=4, asym=0.2)
    # the summoning: a ring of mushrooms, a whirl of leaves and light, something half-made inside
    C = np.array([0.4, -8.4, 3.0])
    with sc.part("base"):
        for i in range(9):
            a = i * 2 * np.pi / 9 + 0.2
            p = C + (2.6 * np.cos(a), 1.8 * np.sin(a), -0.6)
            sc.capsule(p, p + (0, 0, 0.5 + 0.2 * (i % 3)), 0.18, None, "#e8dcc4", k=0.05)
            sc.ellipsoid(p + (0, 0, 0.75 + 0.2 * (i % 3)), (0.45, 0.45, 0.25), "#c84a30", k=0.08)
    sc.cone(C[0], C[1], 3.2, 6.0, 2.6, 1.2, GLOWG, folds=5, famp=0.6, expo=1.0, k=0.4, mat="glow", noise=(0.15, 1.5, 0))
    core = C + (0, 0, 9.0)
    sc.ellipsoid(core, (2.0, 1.6, 3.6), GLOWG, k=0.8, mat="glow", noise=(0.35, 0.8, 0))  # the forming thing
    sc.capsule(C + (0, 0, 1.0), core, 1.4, 1.6, GLOWG, k=0.6, mat="glow", noise=(0.2, 1.0, 0))
    for (x, z, r) in ((-0.6, 11.0, 0.32), (0.7, 10.4, 0.24), (-0.1, 8.8, 0.18)):  # eyes at odd heights
        q = sc.surface(C + (x, -4, z), (0, 1, 0))
        if q is not None:
            sc.sphere(q, r, "#f8fff0", k=0.05, sharp=1.0)
            sc.sphere(q + (0, -r * 0.6, 0), r * 0.45, "#0c0a08", k=0.02, sharp=1.0)
    q = sc.surface(C + (0.2, -4, 7.6), (0, 1, 0))
    if q is not None:
        sc.ellipsoid(q + (0, 0.2, 0), (0.9, 0.4, 0.25), None, op="s", k=0.1)  # a hint of a jaw
    sc.chain([core + (1.2, 0, 1.0), core + (2.8, -0.6, 2.4), core + (3.4, -1.2, 4.2), core + (3.0, -1.6, 5.0)],
             [0.4, 0.28, 0.18, 0.1], BARK_LT, k=0.2)  # a branch that might be a limb
    for t in np.linspace(0, 1, 34):  # the whirl of leaves climbing round it
        a = t * 5 * 2 * np.pi
        rr = 2.6 + 0.6 * np.sin(t * 7)
        p = C + (rr * np.cos(a), rr * 0.8 * np.sin(a), 3.6 + 10.0 * t)
        tg = unit((-np.sin(a), np.cos(a) * 0.8, 0.25))
        sc.ellipsoid(p, (0.5, 0.25, 0.07), (FERN_LT, "#c8862a", "#a84a22", FERN)[int(t * 34) % 4],
                     axes=(tg, np.cross(tg, (0, 0, 1)) * -1), k=0.04)
        if int(t * 34) % 2 == 0:  # each leaf joined to the whirl by a thread of light
            sc.capsule(p, C + (0, 0, 3.6 + 10.0 * t) + (p - C - (0, 0, 3.6 + 10.0 * t)) * 0.55, 0.1, 0.1, GLOWG, k=0.1,
                       mat="glow")
        else:
            prev = C + ((rr) * np.cos(a - 0.6), rr * 0.8 * np.sin(a - 0.6), 3.6 + 10.0 * (t - 1 / 33))
            sc.capsule(p, prev, 0.1, 0.1, GLOWG, k=0.1, mat="glow")
    return f


# ---------------------------------------------------------------- cavalry: the wood's memory of a warhorse
def root_leg(sc, Q, radii, rng, grounded=True):
    """A horse leg grown from roots: a knotted core with a strand twisting round it, splayed root toes."""
    Q = [np.asarray(q, float) for q in Q]
    sc.chain(Q, radii, BARK, k=0.25, noise=(0.07, 5, 1))
    for q, r_ in zip(Q[1:3], radii[1:3]):
        sc.sphere(q, r_ * 1.15, BARK, k=0.2, noise=(0.06, 6, 1))  # knotted joints
    pts = []
    for i in range(12):
        t = i / 11
        seg = min(int(t * (len(Q) - 1)), len(Q) - 2)
        tt = t * (len(Q) - 1) - seg
        c = Q[seg] + (Q[seg + 1] - Q[seg]) * tt
        r_ = radii[seg] + (radii[seg + 1] - radii[seg]) * tt
        u, v = perp_frame(unit(Q[seg + 1] - Q[seg]))
        th = t * 2 * np.pi * 1.6
        pts.append(c + (u * np.cos(th) + v * np.sin(th)) * r_ * 0.95)
    sc.chain(pts, [0.26] * len(pts), BARK_LT, k=0.08)
    e = Q[-1]
    for j in range(5 if grounded else 3):
        a = j * 2 * np.pi / (5 if grounded else 3) + rng.uniform(-0.3, 0.3)
        tip = e + np.array([np.cos(a) * 1.25, np.sin(a) * 1.25, -0.4 if grounded else -0.9])
        if grounded:
            tip[2] = max(tip[2], 3.05)
        sc.capsule(e, tip, 0.36, 0.12, BARK, k=0.12)


def fae_cavalry(sc):
    """Misremembered cavalry: a fern soldier riding the wood's idea of a warhorse, a horse-shape woven from
    branches and roots with five legs, one of them a lashed log, a skull-like seed-pod head with amber eyes, a moss
    mane, a mossy caparison hung with grey nightgown tatters, and a tail of trailing leaves. The rider, in full kit
    and cedar helm, couches a long fern-pennoned lance, the wood rifle slung across her back."""
    from mounts import mount_base, SEAT_LEGS, SEAT, OY, saddle, reins, rein_hand
    seed = 28
    materials(sc)
    POD, POD_DK = "#c8b894", "#8e7e5c"
    sc.material("satin", POD, POD_DK)
    mount_base(sc, "#4a5634", "#6a6a58", grass="#4a7a2a")
    rng = np.random.default_rng(seed)
    P = lambda x, y, z: np.array([x, y + OY, z], float)  # noqa: E731
    # ---- the body: bark masses wrapped in woven branch strands
    for c, r_ in (((0, 0, 15.8), (3.2, 8.9, 3.6)), ((0, -7.0, 16.6), (3.0, 3.3, 3.8)), ((0, 7.4, 17.0), (3.4, 3.8, 3.7)),
                  ((0, -5.2, 19.2), (1.5, 2.5, 1.3))):
        sc.ellipsoid(P(*c), r_, BARK, k=0.8, noise=(0.07, 4, 1))
    for i in range(14):  # branches woven round the barrel, over and under
        a0 = i * 2 * np.pi / 14
        pts = []
        for y in np.linspace(-9.6, 10.2, 11):
            a = a0 + 0.45 * np.sin(y * 0.45 + i * 1.3)
            zc = 16.3 + 0.08 * y
            o = P(np.cos(a) * 9, y, zc + np.sin(a) * 9)
            q = sc.surface(o, unit(P(0, y, zc) - o))
            if q is not None:
                pts.append(q + unit(o - P(0, y, zc)) * 0.05)
        if len(pts) > 3:
            sc.chain(pts, [0.3] * len(pts), BARK_LT if i % 3 else CEDAR_DK, k=0.1, noise=(0.03, 7, 1))
    # ---- neck: a twisted bundle of roots
    neck = [P(0, -7.6, 18.0), P(0, -10.2, 21.8), P(0, -12.2, 25.0)]
    sc.chain(neck, [2.5, 1.9, 1.4], BARK, k=0.6, noise=(0.07, 5, 1))
    for j in range(3):
        pts = []
        for i in range(10):
            t = i / 9
            seg = min(int(t * 2), 1)
            c = neck[seg] + (neck[seg + 1] - neck[seg]) * (t * 2 - seg)
            u, v = perp_frame(unit(neck[seg + 1] - neck[seg]))
            th = j * 2.1 + t * 5.0
            pts.append(c + (u * np.cos(th) + v * np.sin(th)) * (2.3 - 1.0 * t))
        sc.chain(pts, [0.42] * len(pts), BARK_LT, k=0.12)
    # ---- head: a long dry seed pod like a horse's skull, a seam down the brow, hollow sockets lit amber
    poll, muzzle = P(0, -13.0, 26.0), P(0, -16.8, 21.8)
    hf = unit(muzzle - poll)
    hu = unit(np.cross(np.cross(hf, (0, 0, 1)), hf) * -1)
    hs = np.cross(hf, hu)
    F = Frame(poll, hf, hu, 1.0)
    mid = (poll + muzzle) / 2
    sc.ellipsoid(mid, (1.4, 3.3, 1.55), POD, axes=(hs, hf), k=0.3, noise=(0.03, 5, 1))
    sc.sphere(poll + hf * 0.4, 1.65, POD, k=0.5)  # cranium
    sc.capsule(neck[2], poll + hf * 0.3, 1.3, 1.2, BARK, k=0.5)
    sc.chain([F(0, -0.6, 1.5), F(0, 1.5, 1.45), mid + hu * 1.5, muzzle + hu * 0.95 - hf * 0.3], [0.16] * 4, POD_DK,
             k=0.08)  # the pod's seam
    for x in (-1, 1):
        sc.sphere(F(x * 1.15, 1.5, 0.35), 0.62, None, op="s", k=0.08)  # sockets
        sc.sphere(F(x * 1.0, 1.55, 0.3), 0.36, AMBER, k=0.03, mat="glow")
        sc.capsule(muzzle + hs * x * 0.45 + hu * 0.35, muzzle + hs * x * 0.55 + hu * 0.1 - hf * 0.6, 0.15, None,
                   None, op="s", k=0.03)  # nostril slits
        for t in (0.25, 0.5, 0.75):  # dry ribs down the cheeks
            sc.capsule(poll + (muzzle - poll) * t + hs * x * 1.25 + hu * 0.4,
                       poll + (muzzle - poll) * t + hs * x * 1.2 - hu * 0.7, 0.09, None, POD_DK, k=0.04)
    sc.capsule(muzzle - hu * 0.55 + hf * 0.9, muzzle - hu * 0.75 - hf * 2.0, 0.13, None, None, op="s", k=0.03)  # jaw
    for x in (-1, 1):  # short ear-twigs
        sc.capsule(F(x * 0.6, 0.2, 1.1), F(x * 0.9, -0.6, 2.8), 0.32, 0.08, BARK_LT, k=0.12)
    # ---- moss mane down the crest, a forelock, strands lifting in the wind
    crest = [P(0, -12.6, 26.6), P(0, -11.0, 24.6), P(0, -9.2, 22.4), P(0, -7.2, 20.8), P(0, -5.2, 20.4)]
    for i, p in enumerate(crest):
        sc.ellipsoid(p + np.array([0, 0.3, 0.5]), (0.9, 1.3, 1.6), MOSS, k=0.4, noise=(0.07, 6, 0))
        sc.chain([p + (0, 0.3, 0.8), p + np.array([0.6 * (-1) ** i, 1.6, 1.0]), p + np.array([0.9 * (-1) ** i, 2.6, 0.3])],
                 [0.4, 0.3, 0.15], MOSS, k=0.15, noise=(0.05, 7, 0))
    sc.capsule(F(0, 0.4, 1.2), F(0, 1.8, 0.9), 0.5, 0.2, MOSS, k=0.2, noise=(0.05, 8, 1))
    # ---- legs: front right lifted, front left a lashed log, two root hind legs, and one leg too many
    walk = {"fR": [(-1.9, -7.4, 14.2), (-1.9, -8.4, 11.2), (-1.9, -11.0, 9.0), (-1.9, -9.6, 6.6), (-1.9, -9.6, 5.6)],
            "rR": [(-2.3, 7.4, 15.0), (-2.4, 5.6, 11.4), (-2.1, 9.0, 8.0), (-1.9, 8.4, 4.4), (-1.9, 8.0, 3.5)],
            "rL": [(2.3, 7.4, 15.0), (2.4, 4.8, 11.6), (2.1, 8.0, 8.4), (1.9, 6.6, 4.4), (1.9, 6.2, 3.5)]}
    for key, pts in walk.items():
        root_leg(sc, [P(*p) for p in pts], [1.5, 1.05, 0.8, 0.62, 0.55] if key[0] == "f" else [1.8, 1.2, 0.8, 0.62, 0.55],
                 rng, grounded=(key != "fR"))
    lg0, lg1 = P(1.9, -7.4, 14.6), P(1.9, -8.0, 3.2)  # the log leg, sawn off square at the ground
    sc.capsule(lg0, lg1 + (0, 0, 0.6), 1.15, 1.25, BARK_LT, k=0.3, noise=(0.06, 4, 1))
    sc.cylinder(lg1 + (0, 0, 0.3), (0, 0, 1), 1.3, 0.35, 0.1, CEDAR_LT, k=0.1)
    sc.torus(lg1 + (0, 0, 0.65), (0, 0, 1), 1.3, 0.12, colour=BARK, k=0.05)
    for z in (12.6, 9.0):  # vine lashings, and a twig stub still in leaf
        sc.torus(P(1.9, -7.6, z), (0, 0, 1), 1.22, 0.2, colour=MOSS, k=0.05, noise=(0.03, 8, 0))
    sc.capsule(P(2.9, -7.8, 7.0), P(4.1, -8.6, 8.0), 0.22, 0.1, BARK_LT, k=0.08)
    sc.ellipsoid(P(4.4, -8.8, 8.4), (0.45, 0.14, 0.3), FERN_LT, axes=((1, -0.5, 0.4), (0, 0, 1)), k=0.05)
    root_leg(sc, [P(0.6, 0.8, 12.6), P(1.0, 0.2, 9.6), P(0.7, 1.1, 6.6), P(0.9, 0.6, 3.6)], [0.9, 0.62, 0.5, 0.45],
             rng)  # the extra leg, thin and crooked, from under the belly
    # ---- tail of trailing leaves on a vine
    tail = [P(0, 10.6, 18.4), P(0, 12.4, 16.2), P(0.5, 13.0, 13.0), P(0.9, 12.4, 9.6), P(1.1, 11.8, 7.4)]
    sc.chain(tail, [0.55, 0.45, 0.35, 0.25, 0.18], MOSS, k=0.2)
    for i in range(16):
        t = 0.05 + i / 17
        seg = min(int(t * 4), 3)
        p = tail[seg] + (tail[seg + 1] - tail[seg]) * (t * 4 - seg)
        o = unit(np.array([(-1) ** i * 1.0, 0.8, -0.6 - 0.4 * t]))
        sc.capsule(p, p + o * 0.5, 0.08, 0.06, BARK_LT, k=0.03)
        sc.ellipsoid(p + o * 1.05, (0.42, 0.14, 0.7 - 0.2 * t), (FERN, LEAF_LT, FERN_LT, CEDAR_LT)[i % 4],
                     axes=(np.cross(o, (0, 0, 1)) + 1e-4, o), k=0.05)
    # ---- caparison: a mossy blanket, tatters of grey gauze and leaves along its hem
    J = {"saddle": P(0, -1.5, 19.9)}
    saddle(sc, J, BARK, cloth=MOSS)
    G = (GAUZE, GAUZE_MD, GAUZE_DK)
    for x in (-1, 1):
        for j, y in enumerate(np.linspace(-4.0, 3.6, 6)):
            o = J["saddle"] + np.array([x * 9.0, y, -5.8])
            q = sc.surface(o, (-x, 0, 0))
            if q is None:
                continue
            if j % 2:
                gauze(sc, q + np.array([0, 0, 0.2]), (0, 0, -1), (0, 1, 0), rng.uniform(1.8, 3.0), 0.5, G[j % 3], rng,
                      wind=(0, 0.6, 0), floor=6.0, n=3)
            else:
                sc.capsule(q, q + np.array([x * 0.3, 0.2, -0.7]), 0.1, 0.07, BARK_LT, k=0.04)
                sc.ellipsoid(q + np.array([x * 0.4, 0.3, -1.3]), (0.14, 0.42, 0.75), LEAF_LT if j % 4 else FERN,
                             axes=((1, 0, 0), (0, 1, 0)), k=0.05)
    # ---- the rider
    f = Figure(sc, no_skin(sc, seed), build="slim", female=True, drop=SEAT, eye=AMBER, nose=0.85, lips="#7a4a3a",
               lean=0.12, twist=-0.15, head_turn=0.1, head_tilt=0.05)
    gloved(sc, f)
    f._seed = seed
    for sd in (R, L):
        kn, an = SEAT_LEGS[sd]
        f.leg(sd, kn, an, foot=(sgn(sd) * 0.1, -1, 0), grounded=False)
    f.trousers(LEAF, thick=0.24)
    for sd in (R, L):
        kn, an = f.J["knee" + sd], f.J["ankle" + sd]
        top = an + (kn - an) * 0.55
        sc.capsule(an - unit(kn - an) * 0.2, top, 0.62, 0.72, BARK, sharp=0.9, k=0.3)
        sc.torus(top, kn - an, 0.74, 0.2, colour=BARK_LT, sharp=1.0, k=0.1)
        sc.ellipsoid(an + np.array([0, -0.9, -0.5]), (0.7, 1.5, 0.6), BARK, k=0.3, sharp=0.9)
        st = an + np.array([0, -1.0, -1.1])  # a vine stirrup
        sc.torus(st + (0, 0, 0.6), (0, 1, 0), 0.8, 0.14, colour=MOSS, k=0.05)
        sc.chain([st + (0, 0, 1.3), J["saddle"] + np.array([sgn(sd) * 2.4, -0.8, -1.0])], [0.13, 0.13], MOSS, k=0.04)
    f.torso(colour=PINE)
    f.shirt(PINE, thick=0.22)
    f.shirt(CEDAR_DK, thick=0.42, noise=(0.07, 5, 1))
    # the lance couched under the right arm, angled up and forward
    d = unit((0.12, -1.0, 0.42))
    g = f.J["shoulderR"] + np.array([-0.6, -3.0, -3.4])
    hold_shaft(f, R, g, d, (1, 0, 0), pole=(-1, 0.5, -0.6))
    hand = rein_hand(f)
    finish(sc, f, seed)
    g = f.J["gripR"]
    with sc.scaled(HEROIC, pivot=g):
        tip = g + d * 14.0
        sc.capsule(g - d * 4.0, tip, 0.24, 0.17, BARK_LT, k=0.04, noise=(0.02, 7, 1))  # ash shaft
        sc.cylinder(g + d * 1.1, d, 0.95, 0.12, 0.08, CEDAR, k=0.05)  # a cedar disc for a vamplate
        sc.torus(g + d * 1.1, d, 0.95, 0.12, colour=CEDAR_DK, k=0.03)
        for t in np.linspace(-0.3, 0.3, 3):
            sc.torus(tip + d * t, d, 0.24, 0.07, colour=MOSS, k=0.02)
        u_, v_ = perp_frame(d)
        sc.ellipsoid(tip + d * 1.9, (0.6, 0.15, 2.1), FLINT, axes=(u_, v_), k=0.05, sharp=0.97, noise=(0.05, 6, 0))
        for j, t in enumerate((10.6, 12.0)):  # fern fronds bound on as pennons, streaming back
            frond(sc, g + d * t, unit(-d + np.array([0.1, 0.3, -0.25]) * (1 + j)), np.array([0, 0, 1.0]), 3.0 - 0.4 * j,
                  FERN_LT if j else FERN, n=7)
    reins(sc, [muzzle + hs * x * 1.1 + hu * 0.1 - hf * 0.6 for x in (-1, 1)], hand, MOSS)
    sc.torus(muzzle - hf * 0.6 + hu * 0.1, hf, 1.05, 0.18, colour=MOSS, k=0.06)  # vine noseband
    # the wood rifle slung across her back, barrel up over the left shoulder
    P0 = f.t(0.2, 2.35, 20.6)
    with sc.scaled(1.25, pivot=P0):
        wood_rifle(sc, P0, unit(rot(f, (0.6, 0.05, 0.8))), rot(f, (0, 1, 0)))
    sc.chain([f.J["shoulderR"] + rot(f, (0.3, -0.6, 0.6)), f.t(0.6, -2.1, 20.0), f.t(1.9, -1.4, 17.8)], [0.15] * 3,
             MOSS, k=0.04)  # the sling across her chest
    # grey gauze streaming back off her shoulders
    for x, L_ in ((-1.4, 6.5), (0.2, 7.5), (1.5, 5.5)):
        gauze(sc, f.t(x, 1.4, 23.0), (0, 0, -1), (1, 0, 0), L_, 0.6, G[int(x + 2) % 3], rng, wind=(0.15, 1.1, 0.45),
              floor=8.0, n=5)
    return f


# ---------------------------------------------------------------- the grenade fairy
FAIRY_S = 0.5  # the fairy is built on the human rig at half size, about a raised pivot on her flight stand
NUT, NUT_DK, WING = "#a06a2e", "#6e4620", "#dff4ff"
SWEAT, TEETH = "#cfeaff", "#efe8d4"


def fairy_leaf(sc, c, out, down, L=1.6, W=0.9, colour=LEAF):
    """One fat leaf of fairy armour at c: blade lying along `down`, face toward `out`, a midrib down it."""
    out, down = unit(out), unit(np.asarray(down, float) - unit(out) * np.dot(down, unit(out)))
    side = np.cross(out, down)
    with sc.tag("leaf_scales"):
        sc.ellipsoid(c + down * L * 0.5, (W, L, 0.24), colour, axes=(side, down), k=0.08, sharp=0.95)
        sc.capsule(c + out * 0.18, c + down * L * 0.95 + out * 0.16, 0.12, 0.08, shade(colour, 0.8), k=0.04)


def acorn_bomb(sc, A, dn, fwd, stem=0.0):
    """A fae acorn bomb hanging from its stalk: the stalk's top at A, hanging along dn, fwd roughly toward the
    viewer. A fat glossy nut lashed with vine, a scaly cup, a twig stalk, a thorn pin through the stalk, a twisted
    wick fuse curling up out of the cup with a spark at its end. Returns the stalk point and the pin's end."""
    dn = unit(dn)
    u = unit(np.asarray(fwd, float) - dn * np.dot(fwd, dn))
    v = np.cross(dn, u)
    NR, NH, ND = 8.0, 10.5, 17.0  # nut radius, half-height, centre distance down the stalk
    CR, CH, CD = 8.0, 6.2, 12.5  # cup
    ND, CD = ND + stem, CD + stem  # a longer stem drops the whole bomb
    Nc, Cc = A + dn * ND, A + dn * CD
    sc.material("satin", NUT, NUT_DK)
    sc.ellipsoid(Nc, (NR, NR, NH), NUT, axes=(u, v), k=0.1, noise=(0.03, 6, 1))  # the nut
    sc.ellipsoid(Nc + dn * (NH - 0.2), (1.1, 1.1, 0.9), NUT_DK, axes=(u, v), k=0.5)  # its point
    sc.capsule(Nc + dn * (NH + 0.4), Nc + dn * (NH + 1.3), 0.45, 0.2, NUT_DK, k=0.2)
    for j, t in enumerate(np.linspace(0.2, 0.85, 3)):  # faint lengthwise streaks in the shell
        for i in range(8):
            a = 2 * np.pi * (i + 0.5 * j) / 8
            o = u * np.cos(a) + v * np.sin(a)
            e = 0.25 + t * 1.1
            q = sc.surface(Nc + o * NR * 2 + dn * np.sin(e) * NH, -o)
            if q is not None:
                sc.capsule(q - dn * 0.6, q + dn * 0.6, 0.14, None, shade(NUT, 0.86), k=0.05)
    sc.ellipsoid(Cc, (CR, CR, CH), CONE, axes=(u, v), k=0.15)  # the cup
    sc.torus(Cc + dn * 0.35, dn, CR - 0.1, 0.42, colour=shade(CONE, 0.85), k=0.1)  # its rim
    for row, e in enumerate(np.linspace(0.12, 1.3, 6)):  # overlapping cup scales, pointing down to the rim
        n_ = int(18 * np.cos(e)) + 5
        for i in range(n_):
            a = 2 * np.pi * (i + 0.5 * (row % 2)) / n_
            o = u * np.cos(a) + v * np.sin(a)
            p = Cc + o * CR * np.cos(e) - dn * CH * np.sin(e)
            nrm = unit(o * np.cos(e) / CR - dn * np.sin(e) / CH)
            tdn = unit(dn - nrm * np.dot(dn, nrm))
            sc.ellipsoid(p + tdn * 0.3, (0.75, 0.6, 0.26), shade(CONE, 1.12 if (i + row) % 3 else 0.95),
                         axes=(np.cross(nrm, tdn), tdn), k=0.06)
    top = Cc - dn * CH
    sc.capsule(A - dn * 0.6, top + dn * 0.4, 0.62, 1.05, BARK, k=0.25, noise=(0.03, 6, 1))  # the stalk
    sc.sphere(A - dn * 0.6, 0.66, BARK_LT, k=0.2)  # its snapped end
    # vine lashings: a girdle round the nut and two bands under it, knotted at the point
    with sc.tag("lashing"):
        sc.torus(Nc - dn * 0.8, dn, NR * np.sqrt(1 - (0.8 / NH) ** 2) + 0.12, 0.36, colour=BARK_LT, k=0.08)
        for w in (u, v):
            pts = [Nc + w * np.cos(th) * (NR + 0.15) + dn * np.sin(th) * (NH + 0.15)
                   for th in np.radians(np.linspace(-38, 218, 17))]
            sc.chain(pts, [0.34] * len(pts), BARK_LT, k=0.08)
        sc.sphere(Nc + dn * (NH + 0.3), 0.75, BARK_LT, k=0.2)
    # the fuse: a bronze-bound plug in the cup, a twisted wick curling up and out, a spark on its end
    fd = unit(-u * 0.25 + v)
    e = 1.0
    plug = Cc + fd * CR * np.cos(e) * 1.02 - dn * CH * np.sin(e) * 1.02
    sc.cylinder(plug, unit(fd * 0.5 - dn), 0.85, 0.5, 0.15, BRONZE, k=0.1)
    w0 = plug + unit(fd * 0.5 - dn) * 0.5
    wick = [w0, w0 + fd * 0.8 - dn * 1.1, w0 + fd * 2.0 - dn * 1.7 + v * 0.4, w0 + fd * 3.0 - dn * 1.6 + v * 0.9,
            w0 + fd * 3.6 - dn * 2.4 + v * 0.5]
    sc.chain(wick, [0.34, 0.32, 0.3, 0.28, 0.26], THORN, k=0.1)
    for i in range(len(wick) - 1):  # the twist
        a, b = wick[i], wick[i + 1]
        sc.capsule(a + v * 0.2, b - v * 0.2, 0.15, None, shade(THORN, 0.8), k=0.05)
    sp = wick[-1] + unit(wick[-1] - wick[-2]) * 0.3
    sc.material("glow", AMBER)
    sc.sphere(sp, 0.6, AMBER, k=0.1, mat="glow")
    for i in range(7):  # sparks spitting off it
        a = i * 2 * np.pi / 7
        d_ = unit(np.cos(a) * u + np.sin(a) * v - dn * 0.6)
        sc.capsule(sp, sp + d_ * (1.1 + 0.4 * (i % 2)), 0.26, 0.2, AMBER, k=0.05, mat="glow")
    stalk_pin = A + dn * (4.3 + stem)
    return stalk_pin, v


def fae_grenade_fairy(sc):
    """A fairy of the fern army hauling an acorn bomb bigger than she is: both fists locked round its stalk, arms
    dead straight, back arched, head thrown back with eyes squeezed shut and teeth gritted, legs kicking, wings a
    splayed blur, sweat on her brow; the bomb drags her down almost to the grass and the fuse is already lit. Its
    thorn pin is tied by a twine cord to a ring hooked on her belt, so if she lets go it arms itself."""
    materials(sc)
    fae_base(sc, 21)
    S = FAIRY_S
    SKIN = FAE_SKIN[0]
    sc.material("clear", WING)
    sc.material("gloss", SWEAT)
    sc.material("satin", TEETH)
    with sc.part("base"):  # grass flattened outward by the downdraft from her wings
        rng = np.random.default_rng(21)
        for i in range(16):
            a = i * 2 * np.pi / 16 + rng.uniform(-0.15, 0.15)
            r0 = rng.uniform(2.5, 4.5)
            p = np.array([-1.5 + r0 * np.cos(a), -2.2 + r0 * np.sin(a), 3.0])
            dd = np.array([np.cos(a), np.sin(a), 0.12])
            sc.capsule(p, p + dd * rng.uniform(1.6, 2.6), 0.2, 0.08, "#4a7a2a", k=0.1)
    YAW = -0.6  # the whole fairy and her bomb turned a little, so the front view catches her straining profile
    with sc.rotated((0, 0, 1), YAW, pivot=(0, 0, 0)):
        pivot = np.array([0.0, 0.0, 24.0])
        with sc.scaled(S, pivot=pivot):
            PV, X, PITCH = np.array([0.0, 0.1, 16.9]), (1.0, 0.0, 0.0), 0.7  # pitched forward about the hips
            back = lambda q: rot_point(q, X, -PITCH, PV)  # noqa: E731  (world-local point -> her pitched body frame)
            backv = lambda v: rot_point(v, X, -PITCH, (0, 0, 0))  # noqa: E731
            # the bomb hangs straight under her chest, swinging a touch forward; its stalk is the handle
            A = np.array([0.1, -5.2, 17.0])
            dn = unit((0.02, -0.08, -1.0))
            g_hi, g_lo = A + dn * 0.6, A + dn * 1.75
            with sc.rotated(X, PITCH, pivot=PV):
                f = Figure(sc, SKIN, build="slim", female=True, elf=True, lean=-0.18, twist=0.12, head_turn=-0.25,
                           head_tilt=-1.0, nose=0.9, eye="#3a5a2a", lips="#8a5a4a")
                # legs kicking behind her: the right knee bent and heel flung up, the left thrashing out straight
                f.leg(R, (-1.9, -1.4, 11.6), (-2.6, 3.4, 9.4), foot=(-0.1, 0.7, 0.7), grounded=False)
                f.leg(L, (1.8, 1.6, 11.3), (2.8, 3.6, 6.6), foot=(0.15, 0.6, -0.8), grounded=False)
                f.trousers(LEAF, thick=0.24)
                for sd in (R, L):  # bark boots with pointed toes, cuffed at the shin
                    kn, an, ft = f.J["knee" + sd], f.J["ankle" + sd], f.J["foot" + sd]
                    top = an + (kn - an) * 0.5
                    sc.capsule(an - unit(kn - an) * 0.2, top, 0.62, 0.72, BARK, sharp=0.9, k=0.3)
                    sc.torus(top, kn - an, 0.74, 0.22, colour=BARK_LT, sharp=1.0, k=0.1)
                    sc.capsule(an, an + ft * 2.0, 0.6, 0.18, BARK, sharp=0.9, k=0.25)
                f.torso(colour=PINE, chest=False)
                f.shirt(LEAF, thick=0.2)
                f.shirt(CEDAR_DK, thick=0.4, noise=(0.07, 5, 1))  # bark vest
                f.belt(17.4, BARK_LT, CEDAR_LT, thick=0.32)
                for i in range(11):  # a skirt of fat leaves under the belt, flipped up by the downdraft at the back
                    a = np.radians(-90 + i * 360 / 11)
                    o = np.array([np.cos(a), np.sin(a), 0])
                    c = f.t(1.95 * o[0] * f.w + 0.15 * o[0], 0.1 + 1.55 * o[1], 17.0)
                    fairy_leaf(sc, c, o, unit(o * (0.45 + 0.25 * max(o[1], 0)) + (0, 0, -1)), 2.2, 1.0,
                               LEAF_LT if i % 3 == 0 else LEAF)
                # an acorn-cap pouch on the right hip
                q = sc.surface(f.t(-2.6, -1.0, 16.6), (1, 0.3, 0))
                p = (q if q is not None else f.t(-2.0, -0.6, 16.6)) + np.array([-0.3, 0, 0])
                sc.ellipsoid(p, (0.5, 0.6, 0.62), BARK_LT, k=0.15)
                sc.ellipsoid(p + (0, 0, 0.35), (0.58, 0.68, 0.35), CONE, k=0.08, noise=(0.05, 9, 0))
                # fists locked round the stalk, right above left, arms dead straight under the weight
                for sd, g in ((R, g_hi), (L, g_lo)):
                    fw_ = unit(np.array([-sgn(sd) * 1.0, -0.15, 0.0]))
                    place_hand(f, sd, back(g), backv(fw_), backv((0, -1.0, 0)), "grip",
                               pole=backv((sgn(sd) * 1.0, 0.4, 0.2)))
                    f.sleeve(sd, LEAF, thick=0.2, to=0.82, cuff=BARK_LT)
                    sh, el = f.J["shoulder" + sd], f.J["elbow" + sd]
                    for j, (dx, dz) in enumerate(((0.0, 0.9), (-0.6, 0.3), (0.6, 0.3))):  # leaf pauldron
                        o = unit(np.array([sgn(sd) * 1.0, dx * 0.5, 0.6]))
                        fairy_leaf(sc, sh + np.array([sgn(sd) * 0.3, dx, dz]), o, unit(el - sh) + (0, 0, -0.2), 2.0, 1.05,
                                   LEAF_LT if j == 0 else LEAF)
                wrist_wraps(sc, f)
                # the pin's twine cord, taut, up to the pin ring hooked on her belt at the left hip
                hook = f.t(2.15, -0.75, 17.3)
                q = sc.surface(f.t(5.0, -2.5, 17.3), unit((-1, 0.6, 0)))
                if q is not None:
                    hook = q + np.array([0.15, -0.1, 0])
                sc.capsule(hook - (0.2, -0.1, 0), hook + (0.25, -0.15, -0.25), 0.22, 0.18, BRONZE, k=0.06)  # belt hook
                ring_c = hook + np.array([0.35, -0.25, -0.8])
                sc.torus(ring_c, unit((0.3, 1, 0.1)), 0.7, 0.22, colour=BRONZE, k=0.05, sharp=1.0)  # the pin ring
                ring_lo = rot_point(ring_c - (0, 0, 0.7), X, PITCH, PV)  # where the cord ties on, out in the world
                # fronds tucked into the back of the belt, streaming back and down
                for j, x in enumerate((-0.9, 0.9)):
                    q = sc.surface(f.t(x, 6, 17.6), (0, -1, 0))
                    r0 = (q if q is not None else f.t(x, 1.6, 17.6)) + np.array([0, -0.1, 0])
                    frond(sc, r0, (x * 0.4, 1.0, -0.35), (0, 0.2, 1), 4.0, FERN if j else FERN_LT)
                # four dragonfly wings beating: each drawn as a fan of splayed panes, a blur through its stroke
                for s in (-1, 1):
                    root = f.t(s * 0.5, 1.6, 22.4)
                    for dirn, ln, wd in (((s, 0.6, 0.85), 10.5, 2.0), ((s, 0.75, -0.2), 8.0, 1.5)):
                        tips = []
                        for g_, lift in enumerate((-0.75, -0.3, 0.15, 0.6)):
                            dd = unit(np.array(dirn) + (0, 0, lift))
                            n = unit(np.array([0, 1.0, -0.15]) - dd * dd[1])
                            wv = unit(np.cross(n, dd))
                            main = g_ == 2
                            sc.ellipsoid(root + dd * ln * 0.52, (ln * 0.52, wd * (1.0 if main else 0.85), 0.34 if main else 0.24),
                                         WING, axes=(dd, wv), k=0.15, sharp=1.0)
                            if main:
                                sc.capsule(root, root + dd * ln * 0.95, 0.26, 0.2, shade(WING, 0.8), k=0.1, mat="clear")
                            tips.append(root + dd * ln * 0.98)
                        sc.chain(tips, [0.24] * len(tips), WING, k=0.2, mat="clear")  # the arc swept by the tip
                with sc.scaled(1.25, pivot=f.J["neck"]):  # a big head, so the face reads at the table
                    f.head()
                    hp = f.hp
                    fwh = unit(hp(0, -1, 0) - f.J["head"])
                    hn = unit(hp(0, 0, 1) - f.J["head"])
                    with sc.detail(0.1):
                        for x in (-1, 1):  # eyes squeezed shut: lids over the sockets, a hard crease, crow's feet
                            sc.sphere(hp(x * 0.52, -1.5, 0.0), 0.3, SKIN, k=0.12)
                            sc.chain([hp(x * 0.22, -1.83, 0.06), hp(x * 0.52, -1.86, -0.04), hp(x * 0.82, -1.72, 0.06)],
                                     [0.1, 0.11, 0.09], "#3a2418", k=0.04)
                            sc.capsule(hp(x * 0.9, -1.62, 0.0), hp(x * 1.15, -1.4, 0.12), 0.07, None, "#3a2418", k=0.03)
                            sc.capsule(hp(x * 0.9, -1.62, -0.08), hp(x * 1.15, -1.42, -0.25), 0.07, None, "#3a2418", k=0.03)
                            # brows knotted down hard at the middle
                            sc.capsule(hp(x * 0.15, -1.68, 0.3), hp(x * 0.95, -1.45, 0.62), 0.14, 0.1, MOSS, sharp=0.97,
                                       k=0.08)
                            sc.sphere(hp(x * 0.85, -1.15, -0.78), 0.36, SKIN, k=0.3)  # cheeks bunched up by the grimace
                        # the grimace: lips peeled back into a square, corners dragged down, gritted teeth bared
                        mc = hp(0, -1.62, -1.08)
                        sc.box(mc - fwh * 0.15, (0.6, 0.3, 0.26), 0.08, None, axes=(np.cross(fwh, hn), fwh), op="s", k=0.04)
                        sc.box(mc - fwh * 0.08 + hn * 0.11, (0.52, 0.12, 0.11), 0.05, TEETH, axes=(np.cross(fwh, hn), fwh),
                               k=0.02, sharp=0.97)  # top teeth
                        sc.box(mc - fwh * 0.08 - hn * 0.12, (0.48, 0.12, 0.11), 0.05, TEETH, axes=(np.cross(fwh, hn), fwh),
                               k=0.02, sharp=0.97)  # bottom teeth
                        sc.capsule(hp(-0.5, -1.67, -1.085), hp(0.5, -1.67, -1.085), 0.035, None, "#3a2420", k=0.01)
                        for x in (-0.36, -0.12, 0.12, 0.36):
                            sc.capsule(hp(x, -1.67, -0.9), hp(x, -1.67, -1.28), 0.025, None, "#a89a84", k=0.01)
                        sc.chain([hp(-0.72, -1.5, -1.3), hp(-0.55, -1.66, -0.84), hp(0, -1.72, -0.8), hp(0.55, -1.66, -0.84),
                                  hp(0.72, -1.5, -1.3)], [0.1] * 5, f.lips, k=0.05)  # top lip, peeled up
                        sc.chain([hp(-0.72, -1.5, -1.3), hp(-0.5, -1.62, -1.38), hp(0, -1.66, -1.42), hp(0.5, -1.62, -1.38),
                                  hp(0.72, -1.5, -1.3)], [0.1] * 5, f.lips, k=0.05)
                        for x in (-1, 1):  # strain lines from the nose down past the mouth corners
                            sc.capsule(hp(x * 0.45, -1.62, -0.55), hp(x * 0.82, -1.45, -1.35), 0.05, None, shade(SKIN, 0.72),
                                       k=0.03)
                        # sweat: beads on the brow and one running down the temple
                        for x in (-1, 1):
                            sc.capsule(hp(x * 1.25, -0.95, 0.25), hp(x * 1.3, -1.0, -0.15), 0.07, 0.12, SWEAT, k=0.04,
                                       mat="gloss")
                        sc.ellipsoid(hp(-0.95, -1.38, -0.55), (0.13, 0.1, 0.17), SWEAT, k=0.04, mat="gloss")
                    f.hair("ponytail", MOSS)
                    # an acorn-cup helm with little antlers growing through it
                    hn = unit(hp(0, 0, 1) - f.J["head"])
                    sdh = np.cross(fwh, hn)
                    sc.ellipsoid(hp(0, 0.15, 1.0), (1.78, 1.98, 1.45), CONE, axes=(sdh, fwh), k=0.15)
                    for row, e in enumerate((0.15, 0.55, 0.95)):
                        n_ = (16, 13, 8)[row]
                        for i in range(n_):
                            a = 2 * np.pi * (i + 0.5 * (row % 2)) / n_
                            o = sdh * np.cos(a) * 1.78 + fwh * np.sin(a) * 1.98
                            p = hp(0, 0.15, 1.0) + o * np.cos(e) + hn * 1.45 * np.sin(e)
                            nrm = unit(unit(o) * np.cos(e) + hn * np.sin(e))
                            tdn = unit(-hn - nrm * np.dot(-hn, nrm))
                            sc.ellipsoid(p + tdn * 0.2, (0.42, 0.34, 0.15), shade(CONE, 1.12 if (i + row) % 3 else 0.95),
                                         axes=(np.cross(nrm, tdn), tdn), k=0.04)
                    sc.capsule(hp(0, 0.15, 2.3), hp(0.15, 0.45, 2.95), 0.24, 0.16, BARK, k=0.1)  # the cup's stalk
                    antlers(sc, hp(0.0, 0.3, 1.9), fwh, hn, size=0.45, tines=2, asym=0.2)
            BS = 0.95  # still bigger than she is
            with sc.scaled(BS, pivot=A):
                pin_at, side = acorn_bomb(sc, A, dn, (-0.35, -1, 0), stem=4.5)
                p0, p1 = pin_at - side * 1.0, pin_at + side * 1.9  # the thorn pin through the stalk
                sc.capsule(p0, p1, 0.34, 0.14, THORN, k=0.05)
                sc.sphere(p1, 0.3, THORN, k=0.08)  # the cord's knot on the pin's end
            p1 = A + BS * (p1 - A)
            sc.capsule(ring_lo, p1, 0.22, 0.22, THORN, k=0.05)  # the cord, taut, up to the ring on her belt
        scale_joints(f, S, pivot=pivot)
        for k_ in list(f.J):  # her joints went round with her; flight_stand aims at the hips, the pitch pivot
            if "axis" not in k_ and not k_.startswith("foot"):
                f.J[k_] = rot_point(f.J[k_], X, PITCH, pivot + S * (PV - pivot))
        flight_stand(sc, f.J["pelvis"] + np.array([0, 0.5, 0.2]), foot=(0.0, 8.6))
    for k_ in list(f.J):
        if "axis" not in k_ and not k_.startswith("foot"):
            f.J[k_] = rot_point(f.J[k_], (0, 0, 1), YAW, (0, 0, 0))
    return f


FAE = {"fae_grenade_fairy": fae_grenade_fairy, "fae_cavalry": fae_cavalry, "fae_owl_wizard_b": fae_owl_wizard_b,
       "fae_bean_sidhe": fae_bean_sidhe, "fae_elk_knight": fae_elk_knight, "fae_knight": fae_knight,
       "fae_owl_wizard": fae_owl_wizard, "fae_fern_sword": fae_fern_sword, "fae_fern_bow": fae_fern_bow,
       "fae_fern_rifle": fae_fern_rifle, "fae_fern_rocket": fae_fern_rocket, "fae_fern_bramble": fae_fern_bramble,
       "fae_psycho": fae_psycho, "fae_radio": fae_radio, "fae_axe": fae_axe, "fae_sniper": fae_sniper,
       "fae_ghillie": fae_ghillie, "fae_cursed_blade": fae_cursed_blade, "fae_psycho_headache": fae_psycho_headache}
