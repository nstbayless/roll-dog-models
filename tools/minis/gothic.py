"""Parasols and umbrellas: the kasa-obake (a one-eyed, one-legged old paper umbrella come to life) and a vampire
lady keeping the sun off under black lace. See GUIDE.md."""
import numpy as np

from body import Figure, base, R, L
from scene import unit, perp_frame, shade
from squad import place_hand
from characters2 import std_material, legs, IVORY, _beast_fig, mantle, skirt

PAPER, PAPER_DK, PATCH, BAMBOO, TONGUE = "#b8322a", "#8a2018", "#e6d6ac", "#5a4426", "#e0506a"


def kasa_obake(sc):
    """A worn oiled-paper umbrella, half folded, hopping on one hairy human leg in a wooden geta. One huge eye
    in the canopy, a long tongue lolling out sideways, skinny rib-arms waving; patched tears in the paper."""
    std_material(sc)
    sc.material("gloss", TONGUE, "#f4f0e6", "#141010")
    sc.texture((0.04, 5, 0), PAPER, PAPER_DK)
    base(sc, ground="#6e6a5c", rock="#8a8676", grass="#5a6a3a", rocks=[(-7, -4, 1.4, 1.1, 0.5)],
         tufts=[(6, 5, 5, 1.4), (-5, 6, 4, 1.2)])
    # the one leg: thigh out of the shaft, knee bent for the hop, foot flat on the geta
    SKIN = "#d8b090"
    hip, knee, ank = np.array([0.0, 0.2, 9.6]), np.array([0.5, -1.1, 6.8]), np.array([0.1, -0.1, 4.6])
    sc.chain([hip, knee, ank], [0.85, 0.6, 0.42], SKIN, k=0.3)
    sc.sphere(knee + (0, -0.25, 0), 0.6, SKIN, k=0.2)  # knobbly knee
    sc.ellipsoid((0.1, -0.85, 3.95), (0.6, 1.3, 0.45), SKIN, k=0.3)  # foot
    for i, x in enumerate((-0.35, -0.12, 0.1, 0.3, 0.48)):  # toes gripping the sandal
        sc.sphere((x, -2.05 + abs(x) * 0.4, 3.85), 0.2 - 0.02 * i, SKIN, k=0.08)
    for i in range(9):  # wiry hairs on the shin
        t = 0.15 + i * 0.08
        p = knee + (ank - knee) * t
        a = i * 2.1
        sc.capsule(p + (0.5 * np.cos(a), 0.5 * np.sin(a), 0), p + (0.85 * np.cos(a), 0.85 * np.sin(a), -0.3), 0.06, 0.03,
                   "#3a2a1e", k=0.04)
    sc.box((0.1, -0.7, 3.55), (0.85, 1.75, 0.16), 0.08, "#a07a4a", k=0.05)  # geta
    for y in (-1.8, 0.4):
        sc.box((0.1, y, 3.2), (0.8, 0.16, 0.3), 0.05, "#7a5a32", k=0.03)
    sc.chain([(-0.55, -1.0, 3.7), (0.1, -1.95, 4.15), (0.75, -1.0, 3.7)], [0.1, 0.12, 0.1], "#2a2030", k=0.06)  # thong
    # handle: the shaft out of the thigh, bound with cord
    sc.capsule(hip - (0, 0, 0.4), (0, 0.2, 11.6), 0.32, None, BAMBOO, k=0.15)
    for z in (9.9, 10.3, 10.7):
        sc.torus((0, 0.2, z), (0, 0, 1), 0.36, 0.08, colour="#d8c8a0", k=0.03)
    # canopy: half closed, leaning a little, ribs ridging the panels
    with sc.rotated((1, 0, 0), -0.12, pivot=(0, 0, 11)):
        sc.cone(0, 0.2, 10.6, 22.8, 4.8, 0.35, PAPER, folds=12, famp=0.35, expo=0.9, k=0.3, noise=(0.04, 5, 0))
        sc.capsule((0, 0.2, 22.4), (0, 0.2, 24.4), 0.3, 0.12, BAMBOO, k=0.1)  # tip
        sc.torus((0, 0.2, 21.6), (0, 0, 1), 0.85, 0.16, colour=PATCH, k=0.08)  # the paper cap band
        for i in range(12):  # ribs ending in little knobs past the rim
            a = i * np.pi / 6 + 0.13
            d = np.array([np.cos(a), np.sin(a), 0])
            sc.capsule((0, 0.2, 13.2) + d * 0.3, (0, 0.2, 10.7) + d * 4.9, 0.1, None, BAMBOO, k=0.05)
            sc.sphere((0, 0.2, 10.6) + d * 5.05, 0.2, BAMBOO, k=0.04)
        for s in (-1, 1):  # skinny arms of bent rib, waving
            sh = np.array([s * 3.2, 0.2, 13.6])
            el = sh + (s * 2.4, -0.8, 0.9 + (1.2 if s > 0 else -0.8))
            wr = el + (s * 1.2, -0.6, 2.2 if s > 0 else -1.6)
            sc.chain([sh, el, wr], [0.18, 0.15, 0.12], BAMBOO, k=0.1)
            sc.sphere(el, 0.22, BAMBOO, k=0.05)
            sp = unit(wr - el)
            for j, off in enumerate((-0.5, 0.0, 0.5)):  # three twiggy fingers
                side = unit(np.cross(sp, (0, 1, 0)))
                sc.capsule(wr, wr + sp * 0.9 + side * off * 0.9 + (0, -0.2 * j, 0), 0.09, 0.05, BAMBOO, k=0.04)
    for a, z, s in ((2.4, 14.5, 0.8), (0.4, 17.8, 0.6), (5.4, 18.6, 0.5)):  # patched tears
        d = np.array([np.cos(a), np.sin(a), 0])
        q = sc.surface(np.array([0, 0.2, z]) + d * 6, -d)
        if q is not None:
            sc.box(q + d * 0.02, (0.06, 0.55 * s, 0.7 * s), 0.05, PATCH, axes=(d, np.cross((0, 0, 1), d)), k=0.1,
                   noise=(0.05, 5, 0))
    # the eye, big and bloodshot, high on the front
    fw = np.array([0.0, -1.0, 0.0])
    q = sc.surface((0, -6, 16.6), (0, 1, 0))
    c = q + np.array([0, 0.2, 0])
    sc.ellipsoid(c + (0, -0.2, 0), (2.1, 1.1, 1.8), PAPER_DK, k=0.3)  # swollen lids
    sc.ellipsoid(c + (0, -0.9, 0), (1.6, 1.0, 1.3), None, op="s", k=0.1)
    sc.sphere(c - (0, 0.1, 0), 1.45, "#f4f0e6", k=0.03, sharp=1.0, mat="gloss")
    sc.sphere(c + (0.3, -1.1, -0.15), 0.72, "#d8a020", k=0.02, sharp=1.0)
    sc.sphere(c + (0.36, -1.5, -0.18), 0.42, "#141010", k=0.01, sharp=1.0, mat="gloss")
    sc.sphere(c + (0.05, -1.75, 0.25), 0.13, "#ffffff", k=0.01, sharp=1.0)
    for a in (0.3, 2.0, 3.6, 5.0):  # red veins
        sc.capsule(c + (1.3 * np.cos(a), -0.6, 1.1 * np.sin(a)), c + (0.95 * np.cos(a + 0.3), -1.05, 0.8 * np.sin(a + 0.3)),
                   0.04, None, "#c83030", k=0.02)
    sc.capsule(c + (-1.9, -0.9, 1.4), c + (1.6, -1.0, 1.8), 0.25, 0.12, PAPER_DK, k=0.15)  # heavy brow fold
    # mouth: a wide slit low down with the tongue lolling out to the side and down
    q = sc.surface((0, -6, 12.6), (0, 1, 0))
    sc.ellipsoid(q + (0, 0.2, 0), (2.0, 0.6, 0.5), None, op="s", k=0.2)
    m0 = q + (0.2, 0.0, -0.05)
    tg = [m0 + (0.0, 0.0, 0.0), m0 + (0.6, -1.0, -0.4), m0 + (1.6, -1.6, -1.4), m0 + (2.4, -1.5, -2.6),
          m0 + (2.6, -0.9, -3.4), m0 + (2.2, -0.5, -3.7)]
    sc.chain(tg, [0.42, 0.5, 0.5, 0.45, 0.38, 0.3], TONGUE, k=0.25, mat="gloss")
    sc.capsule(tg[1], tg[3], 0.08, None, None, op="s", k=0.05)  # the groove down its middle
    return _beast_fig({"head": np.array([0, 0.2, 16.6])})


def vampire_lady(sc):
    """A tall pale vampire in a bustled burgundy gown, black lace parasol tipped over her shoulder against the sun,
    a glass of something red raised in her gloved hand; jet choker, upswept hair, the barest smile showing fang."""
    SKIN, HAIR, GOWN, GOWN_DK, LACE, GLOVE, JET = "#ece2e6", "#120c10", "#5a0f22", "#3a0814", "#16121a", "#141016", "#0a080c"
    std_material(sc)
    sc.material("satin", GOWN, GOWN_DK, LACE, GLOVE)
    sc.material("gloss", JET, "#9a0a18")
    sc.material("clear", "#e8eef0")
    base(sc, ground="#4a4448", rock="#646066", grass="#3a4a34", rocks=[(7, 4, 1.3, 1.0, 0.5)], tufts=[(-6, -6, 4, 1.2)])
    sc.box((0, 0.5, 3.05), (7.0, 3.6, 0.1), 0.05, "#5a5458", k=0.05)  # flagstones
    f = Figure(sc, SKIN, build="slim", female=True, head_turn=0.22, head_tilt=-0.06, twist=-0.15, eye="#d01828",
               nose=1.05, lips="#6a0a18")
    legs(f, (((-1.3, -0.1, 10.4), (-1.4, 0.2, 4.1), (-0.2, -1, 0)), ((1.4, -0.6, 10.4), (1.5, -0.9, 4.1), (0.25, -1, 0))))
    f.trousers(GOWN, thick=0.1, folds=False)  # petticoats: legs never show through the skirt
    f.boots(JET, height=0.3)
    f.torso(colour=GOWN)
    f.shirt(GOWN, thick=0.14)
    # gown: full skirt with a bustle and a short train, lace at the hem, overskirt panels drawn back
    # the skirt rises from inside the waist (narrower than the bodice there) and blends into it
    sc.cone(0, 0.45, 3.25, 18.9, 5.4, 1.35, GOWN, folds=9, famp=0.4, expo=1.35, k=0.7, noise=(0.03, 4, 0))
    sc.ellipsoid(f.J["pelvis"] + (0, 0.15, -0.6), (2.2, 1.9, 2.1), GOWN, k=0.8, noise=(0.03, 4, 0))  # hips
    for i, (z, w) in enumerate(((16.0, 2.2), (14.0, 2.7), (12.0, 3.0))):  # bustle: cascading ruffles
        sc.ellipsoid((0, 1.6 + 0.3 * i, z), (w, 1.4, 1.3), GOWN_DK if i % 2 else GOWN, k=0.9,
                     noise=(0.05, 5, 0))
    sc.ellipsoid((0, 4.2, 3.6), (3.6, 4.0, 0.65), GOWN, k=1.2)  # train pooling behind
    for z, r in ((3.45, 5.5), (4.3, 5.2)):  # tiers of black lace at the hem
        sc.torus((0, 0.5, z), (0, 0, 1), r, 0.28, colour=LACE, k=0.1, noise=(0.08, 8, 0))
    rng = np.random.default_rng(94)

    def ring_pt(z, a, cy=0.5):  # a point on the gown's surface at height z, bearing a (0 = front)
        d = np.array([np.sin(a), -np.cos(a), 0.0])
        q = sc.surface(np.array([0, cy, z]) + d * 9.0, -d, reach=9.0)
        return None if q is None else q + d * 0.04

    # black ropy lace vines climbing the whole gown, like the hem's: a twisted cord round the waist, tendrils
    # spiralling down the skirt and over the bustle, curling off into little hooks and thorny buds
    waist = [ring_pt(18.4, a, 0.3) for a in np.linspace(0, 2 * np.pi, 25)]
    waist = [q for q in waist if q is not None]
    sc.chain(waist, [0.22] * len(waist), LACE, k=0.08, noise=(0.07, 9, 0))
    for v in range(7):
        a0 = v * 2 * np.pi / 7 + 0.3
        pts = []
        for i, z in enumerate(np.linspace(18.0, 5.0, 16)):
            q = ring_pt(z, a0 + 0.075 * i + 0.12 * np.sin(i * 1.3 + v))
            if q is not None:
                pts.append(q)
        if len(pts) < 3:
            continue
        sc.chain(pts, list(np.linspace(0.2, 0.15, len(pts))), LACE, k=0.08, noise=(0.07, 9, 0))
        for j in range(2, len(pts) - 1, 3):  # curling tendrils off the main vine
            p = pts[j]
            out = unit(np.array([p[0], p[1] - 0.5, 0]))
            side = np.cross((0, 0, 1), out) * rng.choice([-1, 1])
            c1 = p + side * 0.7 + (0, 0, 0.25)
            c2 = p + side * 0.95 + (0, 0, -0.35) + out * 0.08
            c3 = p + side * 0.55 + (0, 0, -0.45) + out * 0.08
            curl = [p]
            for q in (c1, c2, c3):  # hug the cloth
                h = sc.surface(q + out * 2.0, -out, reach=3.0)
                curl.append(q if h is None else h + out * 0.03)
            sc.chain(curl, [0.13, 0.11, 0.09, 0.07], LACE, k=0.05, noise=(0.05, 10, 0))
            sc.sphere(pts[j + 1] + out * 0.12, 0.2, LACE, k=0.06, noise=(0.06, 10, 0))  # a bud on the vine
    # bodice: pointed corset front, buttons down the back, high lace collar and jet choker
    for z in np.arange(17.6, 22.0, 0.55):
        q = sc.surface(f.t(0, 6, z), (0, -1, 0))
        if q is not None:
            sc.sphere(q, 0.11, JET, k=0.02, mat="gloss")
    nk = f.J["neck"]
    sc.torus(nk + (0, 0, -0.05), (0, 0.15, 1), 0.78, 0.12, colour=JET, k=0.05)  # choker
    sc.ellipsoid(nk + (0, -0.85, -0.25), (0.2, 0.12, 0.28), "#9a0a18", k=0.04, mat="gloss")  # garnet drop
    sc.ellipsoid(nk + (0, 0.5, 0.2), (1.5, 1.0, 1.4), LACE, shell=0.08, k=0.15, noise=(0.06, 7, 0),
                 clip=((0, -1, 0), nk + (0, -0.1, 0)), clip2=((0, 0, -1), nk + (0, 0, -0.6)))  # standing collar
    for s in (R, L):  # puffed shoulders
        sc.ellipsoid(f.J["shoulder" + s] + (0, 0.1, 0.3), (1.25, 1.1, 1.0), GOWN, k=0.4)
    # right hand: the parasol, shaft resting back over the shoulder
    d = unit((-0.35, 0.55, 1.0))
    g = f.t(-3.35, -2.9, 17.9)
    fw = unit(np.cross(d, (0, 0, 1)))
    if fw[1] > 0:
        fw = -fw
    place_hand(f, R, g, fw, np.cross(d, fw), "grip", pole=(-1, 0.6, -0.5))
    sc.capsule(g - d * 1.6, g + d * 12.0, 0.13, None, JET, k=0.04, mat="gloss")
    sc.sphere(g - d * 1.75, 0.26, "#c8b8c8", k=0.05)  # carved bone knob
    C = g + d * 10.2
    a, b = perp_frame(d)
    sc.ellipsoid(C, (5.0, 5.0, 2.6), LACE, axes=(a, b), shell=0.1, k=0.2, noise=(0.03, 5, 0),
                 clip=(-d, C - d * 0.1))
    with sc.dense(1.5):
        for i in range(16):  # scalloped lace edge
            th = i * np.pi / 8
            e = a * np.cos(th) + b * np.sin(th)
            sc.ellipsoid(C + e * 5.0 - d * 0.35, (0.75, 0.12, 0.5), LACE, axes=(np.cross(d, e), e), k=0.1)
        for i in range(8):  # ribs underneath
            th = i * np.pi / 4 + 0.2
            e = a * np.cos(th) + b * np.sin(th)
            sc.capsule(C - d * 2.4, C + e * 4.8 - d * 0.1, 0.06, None, JET, k=0.03)
    sc.capsule(C + d * 2.3, C + d * 3.4, 0.16, 0.06, JET, k=0.04)  # ferrule
    for s in (-1, 1):  # a bow of ribbon at the crown
        sc.ellipsoid(C + d * 2.75 + a * s * 0.55, (0.6, 0.25, 0.3), GOWN, axes=(a, b), k=0.1)
    # left hand: a glass of something red, raised
    gl = f.t(2.6, -3.4, 21.2)
    up = np.array([0, 0, 1.0])
    fl = unit((-0.7, -0.6, 0))
    place_hand(f, L, gl, fl, np.cross(up, fl), "grip", pole=(1, 0.4, -1))
    for s in (R, L):
        f.sleeve(s, GLOVE, thick=0.1, to=1.0, folds=False)  # long opera gloves
        f.sleeve(s, GOWN, thick=0.18, to=0.35, cuff=LACE)
    sc.capsule(gl - up * 0.5, gl + up * 1.1, 0.07, None, "#e8eef0", k=0.03, mat="clear")
    sc.cylinder(gl - up * 0.55, up, 0.5, 0.05, 0.03, "#e8eef0", k=0.03, mat="clear")
    bw = gl + up * 1.9
    sc.ellipsoid(bw, (0.75, 0.75, 0.9), "#e8eef0", shell=0.05, k=0.05, mat="clear", clip=(up, bw + up * 0.55))
    sc.ellipsoid(bw - up * 0.05, (0.68, 0.68, 0.8), "#9a0a18", k=0.05, mat="gloss", clip=(up, bw + up * 0.2))
    # more of the black vines: up the bodice front from the waist to the collar, and wound round both sleeves
    for sx in (-1, 1):
        pts = []
        for i, z in enumerate(np.linspace(18.6, 23.4, 8)):
            q = sc.surface(f.t(sx * (0.25 + 0.5 * np.sin(i * 0.9)), -6.0, z), unit(f.t(0, 1, 0) - f.t(0, 0, 0)))
            if q is not None:
                pts.append(q)
        if len(pts) > 2:
            sc.chain(pts, list(np.linspace(0.16, 0.11, len(pts))), LACE, k=0.06, noise=(0.06, 10, 0))
    for s in (R, L):
        sh, el, wr = f.J["shoulder" + s], f.J["elbow" + s], f.J["wrist" + s]
        pts = []
        for i, t in enumerate(np.linspace(0.05, 1.85, 13)):
            a_, b_ = (sh, el) if t < 1 else (el, wr)
            c = a_ + (b_ - a_) * (t if t < 1 else t - 1)
            uu, vv = perp_frame(unit(b_ - a_))
            d = uu * np.cos(i * 1.25) + vv * np.sin(i * 1.25)
            q = sc.surface(c + d * 2.5, -d, reach=2.5)
            if q is not None:
                pts.append(q + d * 0.03)
        if len(pts) > 2:
            sc.chain(pts, [0.13] * len(pts), LACE, k=0.05, noise=(0.05, 10, 0))
    f.head()
    f.brows(HAIR, 0.85)
    f.hair("bun", HAIR)
    sc.ellipsoid(f.hp(0, 0.6, 0.9), (1.55, 1.7, 1.0), HAIR, k=0.2, sharp=0.97, mat="gloss")  # swept up
    lock = [f.hp(1.2, -0.6, 0.4), f.hp(1.45, -0.5, -0.6), f.hp(1.3, -0.7, -1.4), f.hp(1.5, -0.6, -2.2)]
    sc.chain(lock, [0.22, 0.18, 0.15, 0.08], HAIR, k=0.15, mat="gloss")  # one curl loose by her cheek
    sc.sphere(f.hp(-0.6, 1.2, 1.9), 0.3, "#9a0a18", k=0.05, mat="gloss")  # garnet hairpin
    for s in (-1, 1):
        sc.capsule(f.hp(s * 0.17, -1.6, -1.0), f.hp(s * 0.17, -1.6, -1.18), 0.045, 0.01, IVORY, k=0.02)  # fangs
    return f


def scarecrow(sc):
    """A haunted scarecrow that has pulled itself down off its post: lurching forward on crooked stuffed legs,
    one long straw-fingered arm reaching out, a rusty sickle raised in the other. Burlap-sack head lolled on one
    shoulder, a stitched grin and two eye holes glowing like embers; straw bursting from every cuff and a tear in
    the chest. Behind it the empty cross-post, cut ropes dangling, a crow still perched on the bar."""
    BURLAP, BURLAP_DK, STRAW, STRAW_DK = "#b89a64", "#7a6340", "#dcbc52", "#a8862e"
    FLANNEL, FLANNEL_DK, COAT, HAT, ROPE = "#7a2e24", "#4a1a16", "#3a362c", "#2e2a24", "#9a8458"
    EMBER, POST, CROW = "#ff8a1a", "#5a4630", "#121014"
    std_material(sc)
    sc.material("glow", EMBER)
    sc.material("gloss", CROW)
    sc.texture((0.05, 7, 0), BURLAP, BURLAP_DK)
    base(sc, ground="#5a4a32", rock="#6a6258", grass="#7a7034", rocks=[(-7, 5, 1.2, 1.0, 0.5)],
         tufts=[(6.5, -5, 6, 1.6), (-7, -3, 5, 1.4), (1, 7.5, 5, 1.3)])
    rng = np.random.default_rng(7)
    for i in range(14):  # stubble of a harvested field
        x, y = rng.uniform(-8.5, 8.5, 2)
        if np.hypot(x, y) < 8.8 and np.hypot(x - 2.6, y - 4.2) > 1.6:
            sc.capsule((x, y, 2.9), (x + rng.uniform(-0.3, 0.3), y + rng.uniform(-0.3, 0.3), 3.9 + rng.uniform(0, 0.8)),
                       0.12, 0.06, STRAW_DK, k=0.05)
    # the empty post behind, ropes cut, a crow on the bar
    px, py = 3.2, 7.4
    sc.capsule((px, py, 2.8), (px + 0.2, py, 27.5), 0.55, 0.45, POST, k=0.1, noise=(0.05, 4, 1))
    bar0, bar1 = np.array([px - 6.8, py, 22.0]), np.array([px + 4.0, py, 22.6])
    sc.capsule(bar0, bar1, 0.42, 0.38, POST, k=0.15, noise=(0.05, 4, 1))
    sc.torus((px + 0.1, py, 22.3), (0, 0, 1), 0.75, 0.16, colour=ROPE, k=0.05)  # lashing
    for t, ln in ((0.12, 2.6), (0.82, 1.8)):  # cut rope ends hanging from the bar
        q = bar0 + (bar1 - bar0) * t
        sc.torus(q, (1, 0, 0), 0.55, 0.13, colour=ROPE, k=0.04)
        sc.chain([q - (0, 0, 0.5), q + (0.15, -0.2, -0.5 - ln * 0.5), q + (-0.1, -0.1, -0.5 - ln)],
                 [0.12, 0.11, 0.08], ROPE, k=0.05)
        for a in (0.0, 2.1, 4.2):  # frayed end
            sc.capsule(q + (-0.1, -0.1, -0.5 - ln), q + (-0.1 + 0.25 * np.cos(a), -0.1 + 0.25 * np.sin(a), -0.9 - ln),
                       0.05, 0.02, ROPE, k=0.02)
    cb = bar1 + np.array([-0.9, 0, 0.45])  # crow, hunched, looking down at the scarecrow
    sc.ellipsoid(cb + (0, 0, 0.6), (0.55, 1.05, 0.7), CROW, axes=((1, 0, 0), unit((0, -0.6, 0.8))), k=0.2,
                 mat="gloss")
    sc.sphere(cb + (0, -0.65, 1.45), 0.45, CROW, k=0.15, mat="gloss")
    sc.capsule(cb + (0, -1.0, 1.4), cb + (0, -1.55, 1.15), 0.15, 0.03, "#2a2622", k=0.04)  # beak
    sc.ellipsoid(cb + (0, 0.95, 0.35), (0.35, 0.85, 0.12), CROW, axes=((1, 0, 0), unit((0, 1, -0.5))), k=0.1)
    for x in (-0.18, 0.18):
        sc.capsule(cb + (x, -0.1, 0.1), cb + (x, -0.2, -0.4), 0.07, 0.05, "#3a3430", k=0.03)
        sc.sphere(cb + (x * 2.0, -0.95, 1.6), 0.07, EMBER, k=0.02, mat="glow")
    # the scarecrow: lanky, lurching forward and twisted, knees buckled the wrong way
    f = Figure(sc, BURLAP, build="slim", lean=0.38, twist=0.35, drop=1.2)
    f.leg(R, (-0.6, -4.2, 9.4), (-2.4, -4.6, 4.5), foot=(-0.4, -1, 0))  # lurching step, knee knocked in
    f.leg(L, (2.6, 1.6, 8.2), (2.2, 4.4, 4.3), foot=(0.3, -0.7, 0))  # trailing, dragged on its side
    f.foot(R, "#3a2a1c", scale=1.1)  # one old split boot ...
    f.trousers("#4a4a3a", thick=0.3, to=0.85)
    for s in (R, L):  # straw spilling from the trouser cuffs
        an = f.J["ankle" + s]
        for i in range(9):
            a = i * 0.7 + (0.4 if s == L else 0)
            d = unit((np.cos(a), np.sin(a), -0.6 - 0.2 * (i % 3)))
            sc.capsule(an + (0, 0, 0.9) + d * 0.5, an + (0, 0, 0.9) + d * (1.4 + 0.3 * (i % 4)), 0.09, 0.04,
                       STRAW if i % 3 else STRAW_DK, k=0.03)
    f.torso(colour=FLANNEL)
    f.shirt(FLANNEL, thick=0.22, noise=(0.04, 6, 0))
    for z in (18.6, 20.4):  # faded plaid bands, laid on the shirt
        for x in np.linspace(-2.0, 2.0, 5):
            q = sc.surface(f.t(x, -6, z), (0, 1, 0))
            if q is not None:
                sc.sphere(q, 0.32, FLANNEL_DK, k=0.2)
    # long ragged duster skirts, hem torn into tatters
    # an old duster coat: its body fitted over the shoulders, back and sides (open at the front on the flannel
    # shirt), and the long skirts hanging on from it along the body's lean, so coat and skirts are one garment
    mantle(sc, f, COAT, thick=0.3)
    for z, rx, ry in ((19.6, 1.75, 1.3), (17.6, 1.95, 1.4)):
        sc.ellipsoid(f.t(0, 0.1, z), (rx * f.w + 0.3, ry + 0.3, 1.9), COAT, sharp=0.9, k=0.6,
                     clip=((0, -1, 0), f.t(0, -0.45, z)), clipk=0.3, noise=(0.05, 5, 0))
    skirt(sc, f, 18.6, 8.6, 1.7, 4.3, COAT, folds=8, famp=0.5, shell=0.2, expo=1.3, k=0.45,
          clip=((0, -1, 0), f.t(0, -1.2, 14)), clipk=0.25, noise=(0.06, 5, 0))
    hem = f.t(0, 0.1, 8.6)
    cx, cy = hem[0], hem[1]
    for i, a in enumerate(np.linspace(0.15, np.pi - 0.15, 8)):  # tatters hanging from the hem at the back
        dd = np.array([np.cos(a), np.sin(a), 0.0])
        sc.ellipsoid((cx + dd[0] * 4.05, cy + dd[1] * 3.55, hem[2] + 0.5 - 0.4 * (i % 3)), (0.6, 0.3, 1.5), COAT,
                     axes=(np.cross((0, 0, 1), dd), dd), k=0.3, noise=(0.08, 6, 0))
    sc.ellipsoid(f.t(-1.2, -1.75, 20.0), (0.9, 0.2, 1.1), BURLAP_DK, k=0.1)  # a burlap patch ...
    tear = sc.surface(f.t(1.0, -6, 19.0), (0, 1, 0))  # ... and a tear the straw is bursting from
    if tear is not None:
        sc.ellipsoid(tear, (0.8, 0.4, 1.0), "#1e1a12", k=0.1, op="s")
        for i in range(10):
            a = i * 0.63
            d = unit((np.cos(a) * 0.9, -1.0, np.sin(a) * 0.9))
            sc.capsule(tear + d * 0.2, tear + d * (1.2 + 0.35 * (i % 3)), 0.08, 0.04, STRAW, k=0.03)
    # right arm: long and reaching, straw fingers splayed
    wr = f.t(-3.4, -7.4, 14.0)
    f.arm(R, f.t(-4.2, -3.4, 19.0), wr, "open", palm=(0, 0, -1), fwd=unit((-0.2, -1, -0.3)))
    for i in range(7):
        a = -0.9 + i * 0.3
        d = unit((np.sin(a) * 0.9 - 0.2, -1.0, -0.4 + 0.15 * (i % 2)))
        sc.capsule(wr + d * 0.6, wr + d * (2.6 + 0.4 * (i % 3)), 0.1, 0.03, STRAW, k=0.03)
    # left arm: a rusty sickle hoisted high
    g = f.t(4.4, -0.6, 27.6)
    hd = unit((0.1, -0.25, 1.0))
    place_hand(f, L, g, hd, (1, 0, 0), "grip", pole=(1, 0.4, -0.5))
    sc.capsule(g - hd * 1.2, g + hd * 1.3, 0.26, 0.22, "#6a4a2a", k=0.05)  # short handle
    sc.torus(g + hd * 1.35, hd, 0.28, 0.08, colour="#5a3a24", k=0.03)  # ferrule
    fw = unit(np.array((0, -1, -0.2)) - hd * np.dot((0, -1, -0.2), hd))  # the hook curls forward
    nrm = np.cross(hd, fw)
    prev = None
    for t in np.linspace(0, 1, 12):  # a flat crescent blade, tapering to a point
        th = t * np.pi * 1.15
        q = g + hd * (1.4 + np.sin(th) * 1.6) + fw * ((1 - np.cos(th)) * 1.4)
        if prev is not None:
            tg = unit(q - prev)
            sc.ellipsoid((q + prev) / 2, (np.linalg.norm(q - prev) * 0.75, 0.75 * (1 - 0.75 * t), 0.1),
                         "#7a4a2e", axes=(tg, np.cross(nrm, tg)), k=0.12, mat="metal", noise=(0.03, 8, 1))
        prev = q
    for s in (R, L):
        f.sleeve(s, FLANNEL, thick=0.25, to=0.9, cuff=FLANNEL_DK)
        f.sleeve(s, COAT, thick=0.35, to=0.55)
    sh = f.J["wristL"]
    for i in range(6):  # straw out of the left cuff too
        a = i * 1.05
        d = unit((np.cos(a), np.sin(a) - 0.3, -0.8))
        sc.capsule(sh + d * 0.4, sh + d * 1.4, 0.08, 0.03, STRAW, k=0.03)
    # head: a stuffed burlap sack lolled onto the right shoulder, cinched at the neck with rope
    nk = f.J["neck"]
    tilt = unit((-0.85, -0.3, 1.0))
    H = nk + tilt * 2.6
    fx = unit(np.cross(tilt, (0, -1, 0)))
    fwd = unit(np.cross(fx, tilt))
    if fwd[1] > 0:
        fwd = -fwd
    sc.ellipsoid(H, (2.1, 2.0, 2.35), BURLAP, axes=(fx, -fwd), k=0.4, noise=(0.08, 4, 0))
    sc.ellipsoid(H + tilt * 1.9 + fx * 0.4, (1.1, 1.0, 0.9), BURLAP, axes=(fx, -fwd), k=0.6, noise=(0.1, 5, 0))  # gathered top
    sc.torus(nk + tilt * 0.6, tilt, 1.05, 0.17, colour=ROPE, k=0.05)
    for s in (-1, 1):  # rope ends
        sc.chain([nk + tilt * 0.6 + fwd * 1.0, nk + fwd * 1.6 + fx * 0.3 * s, nk + fwd * 1.5 + fx * 0.5 * s - tilt * 1.4],
                 [0.14, 0.12, 0.09], ROPE, k=0.05)
    for s in (-1, 1):  # ember eye holes, ragged-edged
        e = sc.surface(H + fx * 0.8 * s + tilt * 0.35 + fwd * 4.0, -fwd)
        if e is not None:
            sc.sphere(e, 0.5 if s > 0 else 0.42, "#100c08", k=0.05, op="s")
            sc.sphere(e - fwd * 0.3, 0.38 if s > 0 else 0.32, EMBER, k=0.05, mat="glow")
    # stitched grin, too wide, sagging off to one side
    m0 = H - tilt * 0.75
    pts = [m0 + fx * x + tilt * (0.25 * x * x - 0.15 * x) for x in np.linspace(-1.3, 1.4, 7)]
    pts = [q for q in (sc.surface(q + fwd * 4.0, -fwd) for q in pts) if q is not None]
    if len(pts) > 2:
        sc.chain(pts, [0.09] * len(pts), "#1a120c", k=0.03)
        for q in pts[::1]:
            sc.capsule(q + tilt * 0.3, q - tilt * 0.3, 0.06, None, "#1a120c", k=0.02)
    # floppy hat knocked askew
    hc = H + tilt * 1.8 - fx * 0.3
    sc.cylinder(hc, unit(tilt + fx * 0.3), 3.3, 0.12, 0.1, HAT, k=0.1, noise=(0.08, 4, 0))
    sc.ellipsoid(hc + unit(tilt + fx * 0.3) * 1.0, (1.6, 1.6, 1.3), HAT, axes=(fx, -fwd), k=0.3, noise=(0.06, 4, 0))
    sc.capsule(hc - fwd * 3.0 + fx * 0.5, hc - fwd * 3.6 + fx * 0.6 - tilt * 0.6, 0.12, 0.08, HAT, k=0.05)  # torn brim flap
    for i in range(6):  # straw poking out from under the hat
        a = 1.2 + i * 0.5
        d = unit(fx * np.cos(a) + fwd * np.sin(a) * 0.5 - tilt * 0.3)
        sc.capsule(hc + d * 1.8, hc + d * 3.2, 0.08, 0.03, STRAW, k=0.03)
    return f


def jack_lantern(sc):
    """A gangly thing of sticks in an old tailcoat with a carved pumpkin for a head, candlelight blazing out of its
    jagged grin and triangle eyes; head cocked, striding, one twig hand holding a lantern up to see by, the other
    reaching. Vines wind out of its collar into the pumpkin; autumn leaves and two small pumpkins on the base."""
    PUMP, PUMP_DK, STEM, GLOW, GLOW_HOT = "#d8701c", "#a8500e", "#4a5a24", "#ffb02a", "#fff0a0"
    TWIG, COAT, COAT_DK, SHIRT, VINE, IRON = "#5a4430", "#2a2630", "#1a1820", "#8a8270", "#3e5a24", "#3a3634"
    std_material(sc)
    sc.material("glow", GLOW, GLOW_HOT)
    sc.material("satin", PUMP, PUMP_DK)
    sc.material("clear", "#f0e0b0")
    sc.texture((0.05, 6, 0), TWIG, shade(TWIG, 0.8))
    base(sc, ground="#4a3a26", rock="#6a6258", grass="#6a6a30", rocks=[(6.5, 5.5, 1.2, 1.0, 0.5)],
         tufts=[(-7, 5, 5, 1.3)])
    rng = np.random.default_rng(11)
    for i in range(16):  # fallen leaves
        x, y = rng.uniform(-8.5, 8.5, 2)
        if np.hypot(x, y) < 8.8:
            a = rng.uniform(0, np.pi)
            sc.ellipsoid((x, y, 3.05), (0.6, 0.35, 0.08), ("#a8401a", "#c8801a", "#7a3a1a", "#b8a02a")[i % 4],
                         axes=((np.cos(a), np.sin(a), 0), (-np.sin(a), np.cos(a), 0)), k=0.05)
    for (x, y, r) in ((6.0, -4.5, 1.25), (-6.2, -3.6, 0.95)):  # small pumpkins
        for j in range(6):
            a = j * np.pi / 3
            sc.ellipsoid((x + 0.35 * r * np.cos(a), y + 0.35 * r * np.sin(a), 3.0 + 0.75 * r), (0.7 * r, 0.7 * r, 0.75 * r),
                         PUMP if j % 2 else PUMP_DK, k=0.3 * r, mat="satin")
        sc.capsule((x, y, 3.0 + 1.4 * r), (x + 0.2, y, 3.0 + 1.9 * r), 0.15 * r, 0.1 * r, STEM, k=0.05)
    # body: a tall thin stick figure in clothes, striding
    f = Figure(sc, TWIG, build="slim", lean=0.12, twist=-0.3, drop=0.3)
    f.leg(R, (-1.3, -2.8, 10.2), (-1.6, -3.6, 4.4), foot=(-0.2, -1, 0))
    f.leg(L, (1.6, 1.4, 9.6), (1.4, 3.6, 4.6), foot=(0.1, -0.7, 0))
    f.boots("#2a2018", height=0.35)
    f.trousers("#3a3428", thick=0.22, to=0.8)
    f.torso(colour=SHIRT)
    f.shirt(SHIRT, thick=0.15)
    f.shirt(COAT, thick=0.35, to_hips=True, noise=(0.04, 6, 0))
    cx, cy = f.J["pelvis"][0], f.J["pelvis"][1] + 0.9
    for i, (dx, ln) in enumerate(((-1.0, 7.0), (1.0, 6.4))):  # tailcoat tails, swinging back
        top = np.array([cx + dx * 1.2, cy + 0.6, 16.6])
        ax_t = unit((0, -0.35, 1))  # sloping back as they hang
        ctr = top + np.array([dx * 0.25, 1.0, -ln * 0.45])
        sc.ellipsoid(ctr, (1.05, 0.22, ln * 0.5), COAT, axes=((1, 0, 0), np.cross(ax_t, (1, 0, 0))), k=0.4,
                     noise=(0.06, 6, 0))
        low = ctr - ax_t * ln * 0.5
        for t in range(3):  # ragged ends, overlapping the hem
            sc.ellipsoid(low + np.array([(t - 1) * 0.6, 0.0, 0.2 - 0.3 * (t % 2)]), (0.3, 0.15, 0.7), COAT, k=0.2)
    for q in (f.t(0, -1.55, 21.0), f.t(0, -1.6, 19.6)):  # buttons
        q2 = sc.surface(q + (0, -4, 0), (0, 1, 0))
        if q2 is not None:
            sc.sphere(q2, 0.2, "#8a7a4a", k=0.03, mat="metal")
    # right arm: the lantern held up and out
    g = f.t(-4.2, -5.0, 22.8)
    place_hand(f, R, g, (0, 0, -1), (0, -1, 0), "grip", pole=(-1, 0.4, -0.6))
    ring = g - np.array([0, 0, 0.9])
    sc.torus(g + (0, 0, 0.1), (1, 0, 0), 0.55, 0.08, colour=IRON, k=0.03, mat="metal")  # bail through the fist
    sc.capsule(g, ring, 0.07, None, IRON, k=0.03, mat="metal")
    lt = ring - np.array([0, 0, 1.6])
    sc.cylinder(ring - (0, 0, 0.15), (0, 0, 1), 0.85, 0.12, 0.05, IRON, k=0.03, mat="metal")  # cap
    sc.cylinder(lt - (0, 0, 1.25), (0, 0, 1), 0.9, 0.15, 0.05, IRON, k=0.03, mat="metal")  # foot
    for a in np.arange(4) * np.pi / 2 + np.pi / 4:  # corner posts
        d = np.array([np.cos(a), np.sin(a), 0]) * 0.75
        sc.capsule(ring - (0, 0, 0.2) + d, lt - (0, 0, 1.2) + d, 0.08, None, IRON, k=0.03, mat="metal")
    sc.cylinder(lt - (0, 0, 0.1), (0, 0, 1), 0.68, 1.05, 0.05, "#f0e0b0", k=0.03, mat="clear")  # glass
    sc.capsule(lt - (0, 0, 1.0), lt - (0, 0, 0.1), 0.25, None, "#e8dcc0", k=0.03)  # candle
    sc.sphere(lt + (0, 0, 0.25), 0.3, GLOW_HOT, k=0.05, mat="glow")
    # left arm: reaching, twig fingers splayed
    wr = f.t(3.6, -6.0, 17.6)
    f.arm(L, f.t(4.4, -2.2, 20.2), wr, "open", palm=(0, -0.3, -1), fwd=unit((0.3, -1, -0.15)))
    for s_ in (R, L):
        f.sleeve(s_, COAT, thick=0.32, to=0.9, cuff=COAT_DK)
    for i in range(5):  # twig fingers
        a = -0.6 + i * 0.3
        d = unit((np.sin(a) + 0.3, -1.0, -0.25 + 0.1 * (i % 2)))
        tip = wr + d * (2.4 + 0.3 * (i % 3))
        sc.chain([wr + d * 0.5, wr + d * 1.5 + (0, 0, 0.15), tip], [0.14, 0.1, 0.04], TWIG, k=0.05)
    # neck: vines out of the collar into the pumpkin
    nk = f.J["neck"]
    tilt = unit((0.35, -0.1, 1.0))
    H = nk + tilt * 3.0
    fx = unit(np.cross(tilt, (0, -1, 0)))
    fwd = unit(np.cross(fx, tilt))
    if fwd[1] > 0:
        fwd = -fwd
    for j in range(4):
        a = j * np.pi / 2
        o = (fx * np.cos(a) + fwd * np.sin(a)) * 0.45
        sc.chain([nk - tilt * 0.4 + o, nk + tilt * 0.6 + o * 1.4 + fx * 0.2, H - tilt * 1.6 + o * 0.8],
                 [0.2, 0.17, 0.15], VINE, k=0.08)
    sc.torus(nk - tilt * 0.2, tilt, 0.9, 0.22, colour=COAT_DK, k=0.1)  # collar
    # the pumpkin: ribbed
    ax = (fx, -fwd)
    for j in range(10):  # ribs
        a = j * np.pi / 5
        o = fx * np.cos(a) + fwd * np.sin(a)
        sc.ellipsoid(H + o * 0.95, (1.45, 1.45, 1.75), PUMP if j % 2 else PUMP_DK, axes=(o, np.cross(tilt, o)),
                     k=0.5, mat="satin")
    # carved face: each cut taken from the real surface, with candlelight glowing a little way inside it
    cuts = []
    def cut(c, half, ang):
        q = sc.surface(c + fwd * 3.0, -fwd)
        if q is None:
            return
        u = fx * np.cos(ang) + tilt * np.sin(ang)
        v_ = unit(np.cross(fwd, u))
        sc.box(q - fwd * 0.05, (half[0], half[1], 0.5), 0.05, None, axes=(u, v_), op="s", k=0.05)
        cuts.append((q, half, u, v_))
    F = H + fwd * 2.0
    for sx in (-1, 1):  # triangle-ish eyes: a slab and a crossing slab make a pointed notch
        e = F + fx * 0.9 * sx + tilt * 0.6
        cut(e, (0.62, 0.27), 0.55 * sx)
        cut(e + tilt * -0.15, (0.52, 0.27), -0.55 * sx)
    cut(F - tilt * 0.05, (0.24, 0.24), np.pi / 4)  # nose
    for i, x in enumerate(np.linspace(-1.35, 1.35, 7)):  # jagged grin, teeth left between the cuts
        if i == 3:
            continue
        cut(F + fx * x + tilt * (-0.85 + 0.25 * x * x), (0.22, 0.38 if i % 2 else 0.26), 0.35 * np.sign(x))
    with sc.dense(3.0):
        for q, half, u, v_ in cuts:
            sc.box(q - fwd * 0.3, (half[0] * 0.95, half[1] * 0.95, 0.15), 0.04, GLOW_HOT, axes=(u, v_), k=0.04,
                   mat="glow")
    top = H + tilt * 1.75
    sc.chain([top - tilt * 0.2, top + tilt * 0.6 + fx * 0.2, top + tilt * 1.0 + fx * 0.7], [0.3, 0.24, 0.18], STEM,
             k=0.1)  # stem
    sc.chain([top + tilt * 0.4 + fx * 0.2, top + tilt * 0.3 - fx * 0.9 + fwd * 0.4, top - tilt * 0.2 - fx * 1.6 + fwd * 0.6],
             [0.08, 0.07, 0.05], VINE, k=0.04)  # tendril curl
    sc.ellipsoid(top + tilt * 0.3 - fx * 1.2 + fwd * 0.3, (0.6, 0.4, 0.06), VINE,
                 axes=(unit(-fx + fwd * 0.3), np.cross(tilt, unit(-fx + fwd * 0.3))), k=0.05)  # leaf
    return f


def eldritch_cat(sc):
    """A cursed little cat of purple eldritch energy: chibi-round, sitting in its own summoning circle, three big
    glossy eyes (the third one sideways on its forehead), two tails curling up into violet flames, glowing sigil
    markings on its cheeks and back, a soft muzzle under a little pink nose, one tiny fang. Somehow still cute."""
    from monsters import Frame
    from oddities import catmull
    FUR, FUR_DK, GLOW, GLOW2, EYE, EYE3, PINK = "#6c3aa8", "#3a1c62", "#c890ff", "#ff7ae8", "#7affc8", "#ff5ad0", "#f0a0e0"
    std_material(sc)
    sc.material("satin", FUR, FUR_DK)
    sc.material("glow", GLOW, GLOW2, EYE, EYE3)
    sc.material("gloss", "#0c0614", "#ffffff")
    base(sc, ground="#2a2236", rock="#3e3450", grass="#4a3a6a", rocks=[(6.8, 5.0, 1.2, 0.9, 0.4)])
    from body import base_part  # noqa: F401  (circle on the base)
    with sc.part("base"):
        sc.torus((0, 0, 3.08), (0, 0, 1), 7.4, 0.13, colour=GLOW, k=0.05, mat="glow")  # summoning circle
        sc.torus((0, 0, 3.08), (0, 0, 1), 6.6, 0.08, colour=GLOW, k=0.05, mat="glow")
        for i in range(6):  # sigils between the rings, and a star across
            a = i * np.pi / 3 + 0.25
            p = np.array([7.0 * np.cos(a), 7.0 * np.sin(a), 3.08])
            sc.box(p, (0.12, 0.3, 0.05), 0.03, GLOW, axes=((np.cos(a + 0.6), np.sin(a + 0.6), 0), (0, 0, 1)), k=0.02)
            b = a + 2 * np.pi / 3
            sc.capsule(p * (0.95, 0.95, 1), np.array([6.6 * np.cos(b), 6.6 * np.sin(b), 3.08]), 0.06, None, GLOW, k=0.02)
    # body: a round sitting loaf
    sc.ellipsoid((0, 0.9, 6.2), (3.0, 3.2, 3.1), FUR, k=0.9)  # haunches
    sc.ellipsoid((0, -0.5, 8.4), (2.3, 2.0, 2.6), FUR, k=0.9)  # chest
    sc.ellipsoid((0, -1.9, 8.2), (1.3, 0.6, 1.7), FUR_DK, k=0.7)  # darker bib
    for x in (-1, 1):
        sc.ellipsoid((x * 2.2, -0.6, 3.75), (0.85, 1.6, 0.65), FUR, k=0.4)  # tucked hind feet
        sc.capsule((x * 0.95, -1.2, 8.2), (x * 1.05, -2.0, 4.1), 0.72, 0.62, FUR, k=0.5)  # forelegs
        sc.ellipsoid((x * 1.05, -2.45, 3.75), (0.75, 0.95, 0.6), FUR, k=0.3)  # little paws
        for t in (-0.35, 0.0, 0.35):  # toe beans, glowing
            sc.sphere((x * 1.05 + t, -3.25, 3.75), 0.17, GLOW2, k=0.04, mat="glow")
    # head: big and round, tipped a little to one side
    hc = np.array([0.0, -1.0, 13.0])
    F = Frame(hc, (0.12, -1, 0.1), (0.18, 0, 1), 2.9)
    sc.ellipsoid(hc, (3.3, 2.45, 2.75), FUR, k=0.5)
    for x in (-1, 1):
        sc.ellipsoid(F(x * 0.55, 0.45, -0.45), (1.0, 0.8, 0.75), FUR, axes=(F.r, F.f), k=0.5)  # chubby cheeks
        e0, e1 = F(x * 0.68, 0.05, 0.65), F(x * 1.0, -0.15, 1.55)
        sc.capsule(e0, e1, 0.85, 0.1, FUR, k=0.25)  # ears, slightly mismatched by the head tip
        sc.capsule(e0 + F.f * 0.35 * F.s * 0.25, e1 + F.f * 0.2, 0.45, 0.06, GLOW2, k=0.1, mat="glow")
    # a cat's muzzle, not lips: one soft rounded muzzle of fur, a clear pink triangle of a nose on top of it, and
    # just a fine painted line under the nose parting into a tiny "w"; no raised lips
    sc.ellipsoid(F(0, 0.8, -0.44), (0.78, 0.36, 0.42), FUR, axes=(F.r, F.f), k=0.35)
    with sc.dense(2.0):
        nz = F(0, 0.93, -0.3)
        sc.ellipsoid(nz, (0.32, 0.17, 0.2), PINK, axes=(F.r, F.f), k=0.06, sharp=1.0, mat="gloss")
        sc.ellipsoid(nz - F.u * 0.12 * F.s + F.f * 0.01, (0.12, 0.13, 0.15), PINK, axes=(F.r, F.f), k=0.08, sharp=1.0,
                     mat="gloss")  # the nose's point
        with sc.detail(0.04):
            line = [(0, -0.42), (0, -0.46), (0, -0.5)]
            for x in (-1, 1):
                line += [(x * 0.05, -0.53), (x * 0.1, -0.545), (x * 0.15, -0.535), (x * 0.19, -0.51)]
            for (x, z) in line:
                q = sc.surface(F(x, 2.0, z), -F.f)
                if q is not None:
                    sc.point(q, "#2a1440", mat="gloss")
        q = sc.surface(F(0.12, 2.0, -0.56), -F.f)
        if q is not None:  # one tiny fang peeping out under the muzzle
            sc.capsule(q - F.f * 0.05, q - F.u * 0.22 - F.f * 0.02, 0.06, 0.015, "#ffffff", k=0.01)
        for x in (-1, 1):  # two big eyes: glowing irises, huge pupils, double highlights
            e = F(x * 0.48, 0.78, 0.1)
            sc.ellipsoid(e, (0.62, 0.3, 0.7), EYE, axes=(F.r, F.f), k=0.05, sharp=1.0, mat="glow")
            sc.ellipsoid(e + F.f * 0.2, (0.44, 0.14, 0.56), "#0c0614", axes=(F.r, F.f), k=0.03, sharp=1.0, mat="gloss")
            sc.sphere(e + F.f * 0.33 + F.u * 0.22 * F.s * 0.4 + F.r * x * 0.12, 0.13, "#ffffff", k=0.01, sharp=1.0)
            sc.sphere(e + F.f * 0.33 - F.u * 0.18 - F.r * x * 0.1, 0.06, "#ffffff", k=0.01, sharp=1.0)
            for dz in (0.0, -0.22):  # glowing whiskers, out of the muzzle
                a = F(x * 0.5, 0.8, -0.42 + dz)
                sc.capsule(a, a + F.d(x * 1, 0.15, dz * 0.6 + 0.05) * 1.9, 0.05, None, GLOW, k=0.02, mat="glow")
        e3 = sc.surface(F(0, 1.5, 0.62), -F.f) - F.f * 0.12  # the third eye, sideways (vertical slit), on the forehead
        sc.ellipsoid(e3, (0.3, 0.26, 0.56), FUR_DK, axes=(F.r, F.f), k=0.08)
        sc.ellipsoid(e3 + F.f * 0.12, (0.24, 0.18, 0.46), EYE3, axes=(F.r, F.f), k=0.03, sharp=1.0, mat="glow")
        sc.ellipsoid(e3 + F.f * 0.26, (0.07, 0.06, 0.34), "#0c0614", axes=(F.r, F.f), k=0.02, sharp=1.0)
        sc.sphere(e3 + F.f * 0.3 + F.u * 0.12 + F.r * 0.05, 0.05, "#ffffff", k=0.01, sharp=1.0)
        for x in (-1, 1):  # sigil lines fanning from the third eye, and cheek stripes
            for j, ang in enumerate((0.5, 0.95)):
                a0 = F(x * 0.32 * np.cos(ang), 0.68, 0.72 + 0.4 * np.sin(ang))
                a1 = F(x * 0.75 * np.cos(ang), 0.5, 0.75 + 0.8 * np.sin(ang))
                sc.capsule(a0, a1, 0.06, 0.03, GLOW, k=0.02, mat="glow")
            for j in range(3):
                q = sc.surface(F(x * 1.05, 1.5, -0.15 - 0.2 * j), -F.f)
                if q is not None:
                    sc.capsule(q, q + F.r * x * 0.45 + F.u * 0.05 * (1 - j), 0.06, 0.03, GLOW, k=0.02, mat="glow")
        for j in range(4):  # chevrons down the back
            for x in (-1, 1):
                q = sc.surface((x * 0.9, 6, 10.4 - j * 1.4), (0, -1, 0))
                if q is not None:
                    sc.capsule(q, q + (x * 0.9, 0.15, -0.5), 0.08, 0.04, GLOW, k=0.02, mat="glow")
    # two tails curling up, each ending in a little violet flame with sparks drifting off
    for P in ([(0.8, 3.4, 4.6), (1.9, 5.0, 6.0), (2.7, 5.4, 9.0), (2.3, 4.7, 11.8), (1.3, 4.4, 12.8), (0.9, 4.8, 11.9)],
              [(-0.8, 3.4, 4.6), (-2.3, 5.2, 5.4), (-3.7, 4.9, 7.6), (-4.3, 3.8, 9.8), (-3.7, 2.9, 10.8),
               (-3.0, 3.2, 10.1)]):
        pts = catmull(P, 16)
        rr = np.linspace(0.75, 0.45, 16)
        sc.chain(list(pts[:11]), list(rr[:11]), FUR, k=0.3)
        sc.chain(list(pts[10:]), list(rr[10:]), GLOW, k=0.3, mat="glow")  # the tail turning to energy
        for t in (4, 7):  # glowing bands
            d = pts[t + 1] - pts[t - 1]
            sc.torus(pts[t], d, 0.6 - 0.02 * t, 0.07, colour=GLOW, k=0.03, mat="glow")
        tip = pts[-1]
        sc.sphere(tip, 0.8, GLOW, k=0.3, mat="glow")
        sc.capsule(tip, tip + (0.2, 0.1, 2.5), 0.72, 0.08, GLOW2, k=0.35, mat="glow")  # flame licking upward
        for i, (o, r) in enumerate((((0.45, 0.2, 2.75), 0.3), ((0.85, 0.35, 3.3), 0.2), ((1.1, 0.4, 3.75), 0.13))):
            sc.sphere(tip + o, r, GLOW, k=0.15, mat="glow")  # sparks, each just touching the one below
    return _beast_fig({"head": hc})


GOTHIC = {"kasa_obake": kasa_obake, "scarecrow": scarecrow, "jack_lantern": jack_lantern, "vampire_lady": vampire_lady, "eldritch_cat": eldritch_cat}
