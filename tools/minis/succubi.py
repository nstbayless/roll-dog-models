"""Succubi for the demons: three tasteful seducers, elegantly and alluringly dressed (PG-13: bare shoulders,
arms, a slit, an open collar; chests modest), whose allure is poise, face, horns, wings, tail and skin colour. Subtly unnatural skin (dusky rose, ashen,
lavender-grey), glowing eyes, curling horns, bat wings and spade tails.
- succubus_b: hovering on a flight stand, wings spread; off-shoulder gown with a side slit, elbow gloves.
- succubus_c: standing, one hand held out palm-up, beckoning; silk shirt open to mid-chest, sleeves rolled.
- succubus_a: lounging back against a broken column, ankles crossed; cropped halter top, long open overskirt."""
import numpy as np

from body import Figure, base, flight_stand, R, L
from scene import unit, shade
from monsters import wing, tail
from oddities import catmull
from characters2 import std_material, skirt, GOLD, SILVER


# ---------------------------------------------------------------- shared demon features
def horns(sc, f, colour, size=1.0, curl=1.0):
    """Ridged horns sweeping back from the brow and curling round under themselves."""
    hp = f.hp
    for s in (-1, 1):
        pts = [hp(s * 0.75, -0.6, 1.3), hp(s * 1.15, 0.2, 2.2 * size), hp(s * 1.55, 1.4, 2.5 * size),
               hp(s * 1.85, 2.4, 1.8 * size), hp(s * (1.9 + 0.1 * curl), 2.6, 0.8 * size * curl + 0.4),
               hp(s * 1.8, 1.9, 0.3 * curl + 0.5)]
        sc.chain(pts, [0.36 * size, 0.33 * size, 0.27 * size, 0.2 * size, 0.13, 0.07], colour, k=0.08, sharp=0.95,
                 noise=(0.02, 14, 2))
        for i in range(1, 4):  # growth rings
            a, b = pts[i - 1], pts[i]
            sc.torus((a + b) / 2, unit(b - a), (0.33 - 0.05 * i) * size, 0.05, colour=shade(colour, 1.15), k=0.03)


def glow_eyes(sc, f, colour):
    """Glowing irises sunk in the sockets (on top of the painted eye)."""
    sc.material("glow", colour)
    for s in (-1, 1):
        sc.sphere(f.hp(s * 0.52, -1.5, 0.0), 0.14, colour, k=0.02, mat="glow")


def high_collar(sc, f, colour, lining=None, h=2.6):
    """A stiff standing collar rising behind the head and fanning out, open at the front; lined inside."""
    hc = f.J["head"]
    sc.ellipsoid(hc + (0, 0.9, -1.2), (2.4, 1.7, h), colour, shell=0.14, k=0.2, sharp=0.9,
                 clip=((0, -1, 0.15), hc + (0, 0.35, 0)), clip2=((0, 0, -1), hc + (0, 0, -2.9)), clipk=0.1)
    if lining:
        sc.ellipsoid(hc + (0, 0.9, -1.2), (2.25, 1.55, h - 0.15), lining, shell=0.05, k=0.1, sharp=0.9,
                     clip=((0, -1, 0.15), hc + (0, 0.45, 0)), clip2=((0, 0, -1), hc + (0, 0, -2.8)), clipk=0.1)


class gloved:
    """Context: arms and hands drawn inside it are in the glove colour (opera gloves to above the elbow)."""
    def __init__(self, f, colour):
        self.f, self.c = f, colour

    def __enter__(self):
        self.skin, self.f.skin = self.f.skin, self.c
        self.f.sc.material("matte", self.c)

    def __exit__(self, *a):
        self.f.skin = self.skin


def demon_wings(sc, f, colour, bone, span, folded, z=23.0, lift=0.12, swept=0.4, back=None):
    """swept: how far the wings point back rather than out (0.4 spread wide, ~1.6 folded close behind)."""
    for s in (-1, 1):
        back = back or ((0, 1, -0.25) if swept < 1 else (0, 0.4, -1))
        bat_wing(sc, f.t(s * 1.0, 1.5, z), (s, swept, lift), (0, 0.25, 1), back, span, colour, bone, folded)


def bat_wing(sc, root, out, up, back, span, membrane, bone, folded):
    """monsters.wing for the scalloped membrane, then proud finger-bones fanning from a knuckled wrist (the same
    arm/wrist construction as wing), so it reads as a bat wing rather than a slab on a stick."""
    out, up, back = unit(out), unit(up), unit(back)
    tips = wing(sc, root, out, up, back, span, membrane, bone, folded=folded)
    arm = root + span * (0.35 * out + 0.25 * up - 0.05 * back)
    wrist = arm + span * ((0.3 - 0.15 * folded) * out + (0.18 + 0.2 * folded) * up + 0.05 * back)
    k = span / 6
    sc.sphere(arm, 0.3 * k, bone, k=0.05)  # elbow
    sc.sphere(wrist, 0.26 * k, bone, k=0.05)  # wrist knuckle
    sc.capsule(wrist, wrist + unit(up + out * 0.3) * 0.7 * k, 0.12 * k, 0.03, bone, k=0.03, sharp=1.0)  # thumb claw
    for tip in tips[:-1]:
        mid = wrist + (tip - wrist) * 0.45
        sc.capsule(wrist, mid, 0.16 * k, 0.12 * k, bone, k=0.04, sharp=0.95)
        sc.sphere(mid, 0.14 * k, bone, k=0.03)  # finger joint
        sc.capsule(mid, tip, 0.12 * k, 0.04 * k, bone, k=0.03, sharp=0.95)


def necklace(sc, f, metal, gem, z=-0.35, r=1.15):
    sc.torus(f.J["neck"] + (0, -0.1, z), (0, 0.25, 1), r, 0.09, colour=metal, k=0.03)
    p = f.J["neck"] + (0, -r - 0.15, z - 0.35)
    sc.capsule(p + (0, 0.05, 0.35), p, 0.06, None, metal, k=0.02)
    sc.octa(p + (0, -0.05, -0.15), 0.28, 1.0, gem, k=0.02, mat="glow")


# ---------------------------------------------------------------- clothes and jewellery
def bodice(sc, f, colour, top=None, bottom=None, thick=0.18, hips=True, noise=None):
    """A fitted top built like Figure.shirt but cut straight across: above `top` (bare shoulders and upper back)
    and, for a cropped top, below `bottom` (bare midriff). Heights are body-space z, as for f.t."""
    w, m = f.w, f.m
    kw = {}
    if top is not None:
        kw["clip"] = ((0, 0, 1), f.t(0, 0, top))
    if bottom is not None:
        kw["clip2"] = ((0, 0, -1), f.t(0, 0, bottom))
    if kw:
        kw["clipk"] = 0.08
    sc.ellipsoid(f.J["chest"], (2.4 * w + thick, 1.55 * min(m, 1.12) + thick, 2.1 + thick), colour, sharp=0.75, k=0.7,
                 noise=noise, **kw)
    sc.ellipsoid(f.t(0, 0.05, 19.4), (1.75 * w + thick, 1.3 + thick, 2.0 + thick), colour, sharp=0.75, k=0.7,
                 noise=noise, **kw)
    for s in (-1, 1):  # over the shoulder blades
        sc.ellipsoid(f.t(s * 1.15 * w, 1.35, 22.6), (0.95 * w + thick, 0.45 + thick, 1.25 + thick), colour,
                     sharp=0.75, k=0.5, noise=noise, **kw)
    if hips and bottom is None:
        sc.ellipsoid(f.J["pelvis"] + [0, 0, 0.2], (2.0 * w * (1.08 if f.female else 1) + thick, 1.45 + thick,
                                                  1.5 + thick), colour, sharp=0.75, k=0.6, noise=noise)


def choker(sc, f, metal, gem, r=0.78):
    c = f.J["neck"] + np.array([0, -0.05, 0.55])
    sc.torus(c, (0, 0.2, 1), r, 0.11, colour=metal, k=0.03)
    sc.octa(c + (0, -r - 0.12, -0.2), 0.2, 1.0, gem, k=0.02, mat="glow")


def arm_cuff(sc, f, side, metal, at=0.45, r=None):
    sh, el = f.J["shoulder" + side], f.J["elbow" + side]
    p = sh + (el - sh) * at
    sc.torus(p, el - sh, r or 0.78 * f.m, 0.12, colour=metal, k=0.03)


def bare_upper_arms(f, side_skin):
    """After gloved arms: cover the upper arm and shoulder in skin again, so the gloves stop at the elbow."""
    for sd in (R, L):
        f.sleeve(sd, side_skin, thick=0.04, to=0.03, folds=False)


# ---------------------------------------------------------------- the three
def succubus_b(sc):
    """Hovering, wings spread wide: a fitted plum gown with an off-the-shoulder band (bare shoulders, arms and
    upper back, the neckline straight and modest), a high side slit showing one leg, elbow-length gloves, a
    gold choker, arm cuffs and an anklet; one hand lowered, the other raised in invitation."""
    SKIN, GOWN, LINING, GLOVE, HAIR, HORN, WINGC, EYE = ("#c4929a", "#3a1430", "#8a2a4a", "#1c1218", "#1a1016",
                                                         "#2a1e22", "#2e0f1c", "#e070ff")
    std_material(sc); sc.material("matte", GOWN, LINING, WINGC); sc.material("satin", HAIR); sc.material("gloss", HORN)
    sc.material("glow", EYE)
    base(sc, ground="#3a3236", rock="#524850", rocks=[(-7, 4, 1.3, 1.0, 0.6), (6.5, -5, 1.0, 0.8, 0.4)])
    LIFT = 3.0
    flight_stand(sc, (0, 0.6, 9.5))
    f = Figure(sc, SKIN, build="slim", female=True, drop=-LIFT, lean=-0.06, head_tilt=-0.12, head_turn=0.15,
               nose=0.9, eye=EYE, lips="#7a3a4a")
    # the right leg slips out through the slit, toe pointed; the left stays inside the skirt
    for sd, kn, an in ((R, (-1.25, -1.5, 10.8), (-1.35, -1.0, 5.4)), (L, (0.8, -0.3, 11.0), (0.7, 0.2, 5.6))):
        f.leg(sd, np.array(kn) + (0, 0, LIFT), np.array(an) + (0, 0, LIFT), foot=(0, -0.4, -1), grounded=False)
    an = f.J["ankleR"]
    sc.ellipsoid(an + unit((0, -0.4, -1)) * 0.75, (0.5, 0.45, 1.1), GOWN, axes=((1, 0, 0), unit((0, 1, -0.4))),
                 k=0.25)  # slipper
    sc.torus(an + (0, 0, 0.35), (0, 0, 1), 0.55, 0.07, colour=GOLD, k=0.02)  # anklet
    f.torso(chest=False)
    bodice(sc, f, GOWN, top=23.8, hips=True)  # straight, modest neckline
    top = f.t(0, 0.15, 18.4)
    hem, z1, r0, r1, ex = 6.0, top[2], 4.8, 2.15 * f.w, 1.5
    n_slit = unit((-1.0, -0.55, 0))
    sc.cone(0, 0.4, hem, z1, r0, r1, GOWN, folds=9, famp=0.5, expo=ex, squash=1.15, lean=(top[0], top[1] - 0.4),
            k=0.45, noise=(0.03, 5, 0), clip=(n_slit, (-1.2, -0.4, 0)), clipk=0.2)  # skirt, slit on the right
    zs = 14.6 + LIFT * 0  # close the slit again above the thigh: a short unslit cone from there to the waist
    tz = (zs - hem) / (z1 - hem)
    rz = r1 + (r0 - r1) * (1 - tz) ** ex
    sc.cone(top[0] * tz, 0.4 + (top[1] - 0.4) * tz, zs, z1, rz, r1, GOWN, folds=9, famp=0.5 * (1 - tz), expo=ex,
            squash=1.15, lean=(top[0] * (1 - tz), (top[1] - 0.4) * (1 - tz)), k=0.45, noise=(0.03, 5, 0))
    for x, y, c in ((-2.2, 2.8, 0.9), (0.6, 3.6, -0.6), (2.6, 2.2, 0.5)):  # hem trailing behind in the air
        sc.chain([np.array([x * 0.8, y * 0.8, hem + 1.2]), np.array([x, y + 1.2, hem - 0.6]),
                  np.array([x + c, y + 2.6, hem - 1.2])], [0.9, 0.6, 0.25], GOWN, k=0.5)
    f.belt(18.6, LINING, None, thick=0.22, ry=1.5)  # high sash
    sh = f.J["shoulderR"]
    with gloved(f, GLOVE):
        f.arm(R, sh + (-1.3, -0.4, -2.6), sh + (-2.6, -1.6, -5.0), "open", palm=(0.4, -0.2, -1), fwd=(-0.5, -0.6, -0.5))
        shl = f.J["shoulderL"]
        f.arm(L, shl + (1.6, -1.0, 1.6), shl + (2.2, -3.2, 3.0), "relaxed", palm=(-0.3, -0.8, 0.4),
              fwd=(0.2, -0.5, 0.8))
    bare_upper_arms(f, SKIN)
    sc.torus(f.t(0, 0.25, 23.65), (0, 0, 1), 2.95 * f.w + 0.35, 0.36, Rv=1.75, colour=GOWN, k=0.25)  # off-shoulder band
    for sd in (R, L):
        arm_cuff(sc, f, sd, GOLD, at=0.5)
    demon_wings(sc, f, WINGC, "#3a1a2a", 13.0, 0.0, lift=0.3, swept=0.55, back=(0, 0.5, -1))
    tail(sc, f.t(0, 1.8, 16.0), (0.3, 1, -0.4), 9.0, 0.4, SKIN, droop=0.25, curl=1.5, n=12, tip="spade")
    f.head(ears=False)
    glow_eyes(sc, f, EYE)
    f.brows(HAIR, 0.6)
    f.hair("long", HAIR, 1.1)
    horns(sc, f, HORN, 1.0, 1.0)
    choker(sc, f, GOLD, EYE)
    for s in (-1, 1):
        sc.capsule(f.hp(s * 1.45, -0.05, -0.75), f.hp(s * 1.45, -0.05, -1.45), 0.06, None, GOLD, k=0.02)
        sc.sphere(f.hp(s * 1.45, -0.05, -1.55), 0.13, "#1a1014", k=0.02, mat="gloss")  # jet drops
    return f


def succubus_c(sc):
    """Standing easy, weight on one hip, a hand held out palm-up, fingers curling to beckon: a wine silk shirt
    open to mid-chest with the sleeves rolled, close-cut black trousers and tall boots; a chain with a glowing
    pendant on the bare chest, a silver wrist cuff and arm band, wings folded close."""
    SKIN, SHIRT, TROUSER, HAIR, HORN, WINGC, EYE = ("#a29a9c", "#4a1220", "#16141a", "#141016", "#1e1a1a",
                                                    "#2a1c20", "#ffb84a")
    std_material(sc); sc.material("satin", HAIR); sc.material("matte", SHIRT, TROUSER, WINGC)
    sc.material("gloss", HORN, "#121010"); sc.material("glow", EYE)
    base(sc, ground="#3a3438", rock="#544c50", rocks=[(7, 4, 1.2, 1.0, 0.5)])
    f = Figure(sc, SKIN, build="muscular", lean=0.0, twist=0.12, head_turn=0.2, head_tilt=0.08, nose=1.0, eye=EYE,
               lips="#6a4a52")
    for sd, (kn, an, ft) in zip((R, L), (((-1.5, -0.2, 10.4), (-1.6, 0.4, 4.1), (-0.25, -1, 0)),
                                        ((1.5, -1.2, 10.3), (1.3, -1.0, 4.1), (0.35, -1, 0)))):
        f.leg(sd, kn, an, foot=ft)
    f.trousers(TROUSER, thick=0.12)
    f.boots("#121010", height=0.6)
    f.torso()
    with sc.detail(0.08):  # crisp edges between shirt and skin
        f.shirt(SHIRT, thick=0.16, to_hips=False, noise=(0.03, 6, 0))
    fw = unit(f.t(0, -1, 22) - f.t(0, 0, 22))  # the open front: bare chest in a V down to mid-chest
    for z in np.arange(20.8, 24.21, 0.16):
        hw = 1.25 * (z - 20.6) / 3.4
        a_, b_ = sc.surface(f.t(-hw, -5, z), -fw), sc.surface(f.t(hw, -5, z), -fw)
        m_ = sc.surface(f.t(0, -5, z), -fw)
        if a_ is not None and b_ is not None and m_ is not None:
            sc.chain([a_ + fw * 0.02, m_ + fw * 0.04, b_ + fw * 0.02], [0.1] * 3, SKIN, k=0.08)
    for s in (-1, 1):  # the shirt's open edges, turned back
        a_, b_ = sc.surface(f.t(s * 1.3, -5, 24.0), (0, 1, 0)), sc.surface(f.t(0, -5, 20.6), (0, 1, 0))
        if a_ is not None and b_ is not None:
            sc.capsule(a_ + (0, -0.05, 0), b_ + (s * 0.12, -0.05, 0), 0.12, None, SHIRT, k=0.08)
    f.belt(17.4, "#121010", SILVER, thick=0.26)
    sh = f.J["shoulderR"]  # the beckoning hand, palm up, fingers curled
    f.arm(R, sh + (-0.8, -2.2, -3.2), sh + (-0.6, -5.4, -2.6), "relaxed", palm=(0, 0, 1), fwd=(0.1, -1, 0.15))
    f.arm(L, (4.0, 0.6, 19.8), (3.0, 1.6, 17.2), "relaxed", palm=(-0.6, 0.6, 0), fwd=(-0.4, 0.4, -0.8))  # hand on hip
    with sc.detail(0.08):
        for sd in (R, L):  # sleeves rolled above the elbow
            f.sleeve(sd, SHIRT, thick=0.36, to=0.08, cuff=shade(SHIRT, 0.85))
    sc.torus(f.J["wristR"] + unit(f.J["elbowR"] - f.J["wristR"]) * 0.5, f.J["elbowR"] - f.J["wristR"], 0.62, 0.12,
             colour=SILVER, k=0.03)  # wrist cuff
    arm_cuff(sc, f, L, SILVER, at=0.55, r=0.95)
    for i, t in enumerate(np.linspace(0, 1, 9)):  # chain on the bare chest, a glowing pendant at the V
        x = -1.05 + 2.1 * t
        q = sc.surface(f.t(x, -5, 23.6 - 1.4 * (1 - abs(2 * t - 1) ** 1.5)), (0, 1, 0))
        if q is not None:
            sc.sphere(q, 0.09, SILVER, k=0.02)
    q = sc.surface(f.t(0, -5, 22.0), (0, 1, 0))
    if q is not None:
        sc.octa(q + (0, -0.1, 0), 0.24, 1.0, EYE, k=0.02, mat="glow")
    demon_wings(sc, f, WINGC, "#3a2a2c", 9.5, 0.7, z=23.4, lift=0.15, swept=1.6)
    tail(sc, f.t(0, 1.1, 16.2), (-0.4, 1, -0.5), 9.0, 0.4, SKIN, droop=0.12, curl=-1.3, n=12, tip="spade")
    f.head(ears=True)
    glow_eyes(sc, f, EYE)
    f.brows(HAIR, 0.8)
    f.hair("short", HAIR)
    with sc.detail(0.15):  # swept back, long at the nape
        sc.ellipsoid(f.hp(0, 0.9, -0.4), (1.45, 1.1, 1.5), HAIR, k=0.35, noise=(0.05, 9, 1))
    horns(sc, f, HORN, 1.2, 1.3)
    sc.torus(f.hp(1.42, -0.05, -0.6), (1, 0, 0), 0.18, 0.05, colour=GOLD, k=0.02)  # a single earring
    return f


def broken_column(sc, c, r=1.7, top=21.0):
    """A fluted marble column snapped off at a slant, a fallen chunk beside it. Both shape the silhouette, so they
    belong to the figure part (and its impostor), not the base."""
    MARBLE = "#bdb6ae"
    with sc.part("figure"):
        c = np.array([c[0], c[1], 0.0])
        mid = np.array([c[0], c[1], (3.0 + top + 1.2) / 2])
        sc.cylinder(mid, (0, 0, 1), r, (top + 1.2 - 3.0) / 2, 0.2, MARBLE, k=0.1, noise=(0.03, 4, 0))
        sc.cylinder(np.array([c[0], c[1], 3.5]), (0, 0, 1), r + 0.45, 0.5, 0.15, shade(MARBLE, 0.95), k=0.1)
        for a in np.linspace(0, 2 * np.pi, 14, endpoint=False):
            sc.capsule(c + (r * 1.03 * np.cos(a), r * 1.03 * np.sin(a), 4.4),
                       c + (r * 1.03 * np.cos(a), r * 1.03 * np.sin(a), top + 1.5), 0.18, None, None, op="s", k=0.05)
        n = unit((0.35, 0.4, 1))  # the snapped, slanting top
        sc.box(np.array([c[0], c[1], top]) + n * 2.0, (3, 3, 2.0), 0.0, None, axes=(unit(np.cross(n, (1, 0, 0))),
                                                                                    unit(np.cross(n, (0, 1, 0)))),
               op="s", k=0.1)
        for p, rr in (((c[0] + 0.4, c[1] + 0.2, top - 0.1), 0.5), ((c[0] - 0.6, c[1] - 0.3, top + 0.2), 0.4)):
            sc.sphere(p, rr, None, op="s", k=0.1)  # chips
        sc.cylinder(np.array([c[0] + 3.2, c[1] - 2.4, 4.4]), (0.85, 0.5, 0.15), r * 0.95, 1.3, 0.2, MARBLE, k=0.1,
                    noise=(0.03, 4, 0))  # fallen chunk
    return np.array([c[0], c[1], top])


def succubus_a(sc):
    """Lounging back against a broken column, ankles crossed, one elbow propped on the column top, the other
    hand at the hip: a cropped slate top with halter straps (bare shoulders, arms and a band of midriff), fitted
    trousers and boots under a long open overskirt; a silver choker, arm cuffs and a belly chain; wings half open."""
    SKIN, COAT, LINING, HAIR, HORN, WINGC, EYE = ("#a8a0b8", "#22303a", "#7a8aa0", "#dcd8e2", "#e2d8c8", "#2a2434",
                                                  "#ff6a8a")
    std_material(sc); sc.material("matte", COAT, LINING, WINGC); sc.material("satin", HAIR); sc.material("gloss", HORN)
    sc.material("glow", EYE); sc.material("matte", "#bdb6ae")
    base(sc, ground="#4a4448", rock="#5e5860", rocks=[(-7.5, -3, 1.1, 0.9, 0.5)])
    top = broken_column(sc, (2.6, 3.2), top=20.6)
    f = Figure(sc, SKIN, build="slim", female=False, lean=-0.14, twist=0.2, head_turn=-0.3, head_tilt=0.12,
               nose=0.95, eye=EYE, lips="#7a5a6a", drop=0.4)
    for sd, (kn, an, ft) in zip((R, L), (((-1.3, -0.8, 10.2), (-0.7, -0.9, 4.1), (-0.2, -1, 0)),
                                        ((0.6, -1.6, 10.1), (-1.3, -2.2, 4.3), (-0.3, -1, 0.1)))):
        f.leg(sd, kn, an, foot=ft)
    f.trousers("#1e1e26", thick=0.16)
    f.boots("#141218", height=0.6)
    f.torso(chest=False)
    sc.ellipsoid(f.J["pelvis"] + [0, 0, 0.2], (2.0 * f.w + 0.16, 1.61, 1.66), "#1e1e26", sharp=0.75, k=0.6,
                 clip=((0, 0, 1), f.t(0, 0, 17.9)), clipk=0.08)  # trouser waist, sitting low
    bodice(sc, f, COAT, top=23.0, bottom=20.2, thick=0.16)  # cropped top
    for s in (-1, 1):  # halter straps to the back of the neck
        a_ = sc.surface(f.t(s * 0.9, -5, 22.8), (0, 1, 0))
        if a_ is not None:
            sc.chain([a_ + (0, -0.05, 0), f.J["neck"] + np.array([s * 0.55, -0.55, 0.2]),
                      f.J["neck"] + np.array([s * 0.35, 0.5, 0.45])], [0.18, 0.15, 0.15], COAT, k=0.1)
    skirt(sc, f, 17.8, 3.4, 2.05 * f.w, 4.4, COAT, folds=8, famp=0.4, expo=1.1, k=0.35,
          clip=((0, -1, 0), (0, -1.0, 0)), clipk=0.15)  # long open overskirt, parted over the crossed legs
    for s in (-1, 1):
        sc.capsule(f.t(s * 1.4, -1.2, 17.6), np.array([s * 2.3, -1.1, 3.6]), 0.2, None, LINING, k=0.12)
    f.belt(17.9, LINING, SILVER, thick=0.2)
    for i, t in enumerate(np.linspace(-0.9, 0.9, 11)):  # belly chain draped across the bare midriff
        q = sc.surface(f.t(1.6 * t, -5, 19.2 - 0.5 * (1 - t * t)), (0, 1, 0))
        if q is not None:
            sc.sphere(q, 0.08, SILVER, k=0.02)
    f.arm(L, top + (0.4, -0.6, 0.55), top + (1.4, -2.6, -0.3), "relaxed", palm=(0, 0.2, -1),
          fwd=(0.3, -1, -0.4))  # elbow propped on the column top, the hand hanging over the edge
    f.arm(R, (-4.0, 0.9, 19.8), (-2.6, -0.3, 17.6), "relaxed", palm=(0.6, 0.6, 0), fwd=(0.5, -0.2, -0.8))
    for sd in (R, L):
        arm_cuff(sc, f, sd, SILVER, at=0.4)
        w_, e_ = f.J["wrist" + sd], f.J["elbow" + sd]
        for j in range(3):  # stacked bangles
            sc.torus(w_ + unit(e_ - w_) * (0.45 + 0.22 * j), e_ - w_, 0.5 * f.m, 0.07, colour=SILVER, k=0.02)
    demon_wings(sc, f, WINGC, "#3e3448", 10.5, 0.4, z=23.4, lift=0.3, swept=1.0)
    # the tail leaves the bare small of the back above the belt (clear of trousers and overskirt), runs back to the
    # column and coils lazily round its far side, the spade tip peeling off into the air
    root = f.t(0, 1.2, 18.75)
    cc = np.array([top[0], top[1], 0.0])
    cr = 1.7 + 0.32
    a0 = np.pi / 2 + 0.35
    wrap = [cc + np.array([np.cos(a) * cr, np.sin(a) * cr, z]) for a, z in
            zip(np.linspace(a0, -0.6, 7), np.linspace(16.6, 12.8, 7))]
    tdir = unit(np.array([np.sin(-0.6), -np.cos(-0.6), 0.0]) * 0.4 + np.array([np.cos(-0.6), np.sin(-0.6), 0.0]))
    E = wrap[-1]
    pts = [root, root + np.array([0.05, 1.3, -0.35]), np.array([cc[0] - 1.9, cc[1] + 1.9, 17.6])] + wrap + \
          [E + tdir * 1.2 + np.array([0, 0, -0.9]), E + tdir * 2.0 + np.array([0, 0, -1.4])]
    Q = catmull(np.array(pts), 60)
    sc.chain(Q, list(np.linspace(0.4, 0.17, len(Q))), SKIN, k=0.15)
    dd = unit(Q[-1] - Q[-3])
    sc.octa(Q[-1] + dd * 0.34, 0.6, 1.0, SKIN, k=0.05)  # the spade
    gap = min(np.linalg.norm(Q[:, :2] - cc[:2], axis=1) - 1.7)
    print(f"  succubus tail: root {np.round(root, 1)} closest to column axis-1.7 {gap:.2f} tip {np.round(Q[-1], 1)}")
    f.head(ears=True)
    glow_eyes(sc, f, EYE)
    f.brows(HAIR, 0.6)
    f.hair("long", HAIR, 0.8)
    horns(sc, f, HORN, 1.05, 0.8)
    choker(sc, f, SILVER, EYE, r=0.8)
    for s in (-1, 1):  # long silver ear cuffs
        sc.capsule(f.hp(s * 1.45, 0.0, -0.1), f.hp(s * 1.45, 0.05, -1.6), 0.07, None, SILVER, k=0.02)
    return f


SUCCUBI = {"succubus_b": succubus_b, "succubus_c": succubus_c, "succubus_a": succubus_a}
