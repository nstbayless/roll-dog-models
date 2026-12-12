"""Weapon variants for the fantasy folk: a rifle, a crossbow and a bazooka each for kobolds, orcs, goblins and
elves, built from the horde/troupe bodies with a weapon family styled per race (scrap for kobolds and goblins,
heavy iron for orcs, pale wood and silver for elves). Helpers: fl_rifle, fl_crossbow, fl_launcher; race_body /
race_head; POSES.
"""
import numpy as np

from body import Figure, base, sgn, scale_joints, R, L
from monsters import tail
from scene import unit, shade, perp_frame
from characters2 import std_material, legs, cape, pointy_ears, hood_up, IRON, STEEL, BRASS, GOLD, SILVER, WOOD, WOOD_DK, LEATHER, LEATHER_DK, IVORY, BONE
from squad import hold, place_hand, low_ready, aimed, anchor, AIM, STAND
from horde import kobold_body, kobold_head, KOBOLD_HEAD, goblin_body, goblin_head, orc_head
from specialists import frame


# ---------------------------------------------------------------- weapons (P0 = bore point above the grip)
def fl_rifle(sc, P0, d, u, wood, metal, trim, s=1.0):
    d, u, v = frame(d, u)
    ax = (v, d)
    sc.capsule(P0 - u * 0.45 + d * 0.1, P0 - d * 1.6 - u * 0.75, 0.28, 0.3, wood, k=0.08)          # wrist
    sc.box(P0 - d * 2.9 - u * 0.85, (0.3, 1.25, 0.55), 0.15, wood, axes=ax, k=0.2)               # butt
    sc.box(P0 - d * 4.1 - u * 0.9, (0.33, 0.1, 0.6), 0.05, trim, axes=ax, k=0.04)                # butt plate
    sc.capsule(P0 + d * 0.2 - u * 0.25, P0 + d * 5.4 * s - u * 0.2, 0.3, 0.25, wood, k=0.08)       # fore-stock
    sc.capsule(P0, P0 + d * 7.4 * s, 0.16, None, metal, k=0.03, sharp=1.0)                       # barrel
    sc.box(P0 + d * 0.5 + v * 0.27, (0.06, 0.55, 0.28), 0.04, metal, axes=ax, k=0.02)            # lock plate
    sc.capsule(P0 + d * 0.3 + v * 0.3 + u * 0.15, P0 + d * 0.05 + v * 0.3 + u * 0.6, 0.08, None, metal, k=0.02)
    sc.torus(P0 + d * 0.3 - u * 0.62, v, 0.26, 0.07, colour=trim, k=0.02, sharp=1.0)             # trigger guard
    for t in (2.4, 4.6):
        sc.torus(P0 + d * t * s - u * 0.12, d, 0.34, 0.07, colour=trim, k=0.02, sharp=1.0)       # barrel bands
    sc.box(P0 + d * 7.1 * s + u * 0.2, (0.05, 0.08, 0.12), 0.02, metal, axes=ax, k=0.02)        # front sight


def fl_crossbow(sc, P0, d, u, wood, metal, string="#d8d0c0", span=2.6):
    d, u, v = frame(d, u)
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.3, P0 - g * 0.85, 0.22, 0.2, wood, k=0.05)
    sc.box(P0 + d * 0.6, (0.22, 2.4, 0.28), 0.1, wood, axes=(v, d), k=0.08)
    sc.box(P0 - d * 2.2 - u * 0.3, (0.25, 0.9, 0.45), 0.12, wood, axes=(v, unit(d + u * 0.2)), k=0.1)
    tip = P0 + d * 2.9
    for s_ in (-1, 1):
        sc.chain([tip, tip + v * s_ * span * 0.6 - d * 0.2, tip + v * s_ * span - d * 0.9], [0.17, 0.13, 0.09], metal,
                 k=0.05)
        sc.capsule(tip + v * s_ * span - d * 0.9, P0 + d * 0.1 + u * 0.15, 0.04, None, string, k=0.01)
    sc.capsule(P0 + u * 0.32, P0 + d * 3.4 + u * 0.32, 0.07, None, WOOD_DK, k=0.02)  # bolt
    sc.octa(P0 + d * 3.6 + u * 0.32, 0.13, 2.2, metal, k=0.02)
    sc.torus(tip - d * 0.2, d, 0.3, 0.08, colour=metal, k=0.02)  # stirrup ring at the nose


def fl_launcher(sc, P0, d, u, tube, band, warhead, grip=WOOD_DK, spikes=None, crystal=None, fuse=None, r=0.55):
    """Shoulder rocket tube with a warhead poking out of the front."""
    d, u, v = frame(d, u)
    T = P0 + u * (0.4 + r)
    g = unit(u - d * 0.25)
    sc.capsule(T - d * 4.4, T + d * 3.8, r, None, tube, k=0.05, sharp=1.0, noise=(0.02, 5, 0))
    sc.cylinder(T - d * 4.6, d, r - 0.14, 0.6, 0.05, None, op="s", k=0.03)
    for t in (-3.6, -0.6, 3.2):
        sc.torus(T + d * t, d, r + 0.04, 0.1, colour=band, k=0.03)
    sc.sphere(T + d * 4.1, r + 0.22, warhead, k=0.1, sharp=0.97)
    sc.capsule(T + d * 4.1, T + d * 5.8, r + 0.2, 0.12, warhead, k=0.1, sharp=0.97)
    sc.capsule(P0 + u * 0.35, P0 - g * 0.85, 0.24, 0.22, grip, k=0.06)
    sc.capsule(P0 + d * 2.2 + u * 0.35, P0 + d * 2.2 - u * 0.45, 0.22, 0.2, grip, k=0.06)
    sc.box(T + d * 1.0 - v * (r + 0.05) + u * 0.25, (0.06, 0.1, 0.4), 0.03, band, axes=(v, d), k=0.02)  # sight
    if spikes:
        for t in (-3.0, -1.6, 0.4, 2.0):
            for a in (0.6, 2.5):
                o = u * np.cos(a) + v * np.sin(a)
                sc.capsule(T + d * t + o * r * 0.9, T + d * t + o * (r + 0.7), 0.14, 0.03, spikes, k=0.03)
    if crystal:  # a glowing crystal warhead tip and a rune band
        sc.octa(T + d * 6.0, 0.4, 2.2, crystal, k=0.04, mat="glow")
        for t in np.linspace(-3.0, 2.8, 7):
            sc.point(T + d * t - v * (r + 0.02), crystal, 1.0, mat="glow")
    if fuse:  # a firework fuse fizzing at the back
        a = T - d * 4.4 + u * r * 0.8
        sc.chain([a, a - d * 0.6 + u * 0.4, a - d * 0.9 + u * 0.2], [0.08, 0.08, 0.08], "#2a2420", k=0.02)
        sc.sphere(a - d * 1.0 + u * 0.2, 0.25, fuse, k=0.05, mat="glow")


# ---------------------------------------------------------------- races
RACE = {
    "kobold": dict(scale=0.55, skins=("#c4622d", "#5a7a9a", "#6a8a3a"), wood=WOOD_DK, metal="#6a6058", trim=LEATHER,
                   rag="#7a6a4a"),
    "goblin": dict(scale=0.62, skins=("#7d8f3a", "#6a7a2e", "#8a9a4a"), wood="#5a3e24", metal="#5c5852", trim="#8a6a3a",
                   rag="#6b5a3e", hair="#2a2418"),
    "orc": dict(scale=1.0, skins=("#5e6e5a", "#4e6a3a", "#6a7a5a"), wood=WOOD_DK, metal="#3e3e42", trim=IRON,
                rag="#5a4a3a", hair="#1a1612"),
    "elf": dict(scale=1.0, skins=("#e8c4a6", "#b88a64", "#f2d4bc"), wood="#c8a878", metal=SILVER, trim=GOLD,
                rag="#3e6a5a", hair=("#d8b25a", "#1e1612", "#e8e0d0")),
}


LAUNCH = dict(kobold=dict(tube="#8a3a24", band=LEATHER, warhead="#d8b030", grip=WOOD_DK, fuse="#ffb040", r=0.8),
              goblin=dict(tube="#5c5852", band="#8a6a3a", warhead="#b0402a", grip="#5a3e24", fuse="#ffb040", r=0.75),
              orc=dict(tube="#3e3e42", band=IRON, warhead="#8a2a1e", grip=WOOD_DK, spikes=IRON, r=0.7),
              elf=dict(tube="#e8e0cc", band=GOLD, warhead=SILVER, grip="#c8a878", crystal="#7af0ff", r=0.5))


WSCALE = dict(kobold=1.7, goblin=2.1, orc=1.0, elf=1.2)  # goblins: comically huge, by request


def _yaw(d, a):
    """Turn a direction about z; positive a swings a -Y aim toward +X (the figure's left)."""
    c, s_ = np.cos(a), np.sin(a)
    return unit(np.array([c * d[0] - s_ * d[1], s_ * d[0] + c * d[1], d[2]]))


def race_body(sc, race, i, pose):
    """Legs, clothes and torso for one of the folk. Returns the Figure (inside any scaling the caller set up)."""
    R_ = RACE[race]
    skin = R_["skins"][i % 3]
    if race == "kobold":
        lg_ = ((((-2.2, 1.6, 10.0), (-2.6, 3.4, 4.2), (-0.4, -1, 0)), ((2.0, -2.2, 10.2), (2.3, -2.0, 4.1), (0.3, -1, 0)))
               if pose != "kneel" else (((-2.0, 0.8, 10.0), (-2.4, 2.4, 4.2), (-0.4, -1, 0)),
                                         ((2.2, -2.0, 10.0), (2.5, -2.0, 4.1), (0.4, -1, 0))))
        f = kobold_body(sc, skin, lg_, turn=-0.1, lean=0.12)
        sc.texture((0.04, 8.0, 0), skin)
        f.belt(17.4, LEATHER_DK, None)
        sc.box(f.t(0, -1.9, 15.6), (1.1, 0.12, 1.6), 0.08, R_["rag"], k=0.2, noise=(0.05, 4, 0))
    elif race == "goblin":
        f = goblin_body(sc, skin, R_["rag"], crouch=1.0, lean=0.12, turn=0.1)
        f.shirt(R_["rag"], thick=0.2, noise=(0.06, 4, 0))
        f.belt(17.2, LEATHER_DK, None)
    elif race == "orc":
        f = Figure(sc, skin, build="muscular", nose=1.4, eye="#d8d030", head_turn=-0.05, head_tilt=0.12)
        legs(f, AIM)
        f.trousers(R_["rag"], thick=0.26)
        f.boots(LEATHER_DK, height=0.5, cuff=IRON)
        f.torso()
        sc.torus(f.t(0, 0.2, 21.0), unit((0.6, 0.02, 0.8)), 3.1, 0.22, Rv=2.05, colour=LEATHER, k=0.08)
        f.belt(17.4, LEATHER_DK, IRON, thick=0.45)
    else:
        f = Figure(sc, skin, build="slim", elf=True, female=(i == 1), nose=0.9, eye="#3d7a5a", head_turn=-0.05,
                   head_tilt=0.12)
        legs(f, AIM)
        f.trousers("#3e3a2c", thick=0.16)
        f.boots(LEATHER_DK, height=0.85, cuff=LEATHER)
        f.torso(colour=R_["rag"])
        f.shirt(R_["rag"], thick=0.16)
        sc.cone(0, 0.1, 13.4, 17.6, 2.8, 2.3, R_["rag"], folds=7, famp=0.2, shell=0.14, expo=1.0, k=0.3)
        f.belt(17.6, LEATHER, GOLD)
        cape(sc, f, shade(R_["rag"], 0.8), z0=7.0, r0=4.8)
    f._race_skin = skin
    return f


def race_dress_arms(sc, f, race):
    R_ = RACE[race]
    for sd in (R, L):
        if race == "orc":
            f.wraps(sd, LEATHER, 0.6)
        elif race == "elf":
            f.sleeve(sd, R_["rag"], thick=0.16, to=0.7)
        else:
            f.sleeve(sd, R_["rag"], thick=0.14, to=0.35)
    if race == "orc":  # one iron pauldron
        sh = f.J["shoulderL"]
        sc.ellipsoid(sh + (0.5, 0, 0.4), (1.7, 1.6, 1.1), IRON, shell=0.18, k=0.1, sharp=0.95,
                     clip=((0, 0, -1), sh + (0, 0, -0.3)), clipk=0.05)
        for a in (0.0, 1.2):
            sc.capsule(sh + (0.6 + 0.5 * np.cos(a), 0.5 * np.sin(a), 1.2), sh + (0.9 + 0.6 * np.cos(a), 0.6 * np.sin(a), 2.4),
                       0.22, 0.04, IRON, k=0.04)


def orc_straggle(sc, f, colour, n=11, seed=7):
    """Thin, lank, unkempt orc hair: a patchy scalp and a handful of uneven greasy strands hanging every which way."""
    rng = np.random.default_rng(seed)
    hp = f.hp
    sc.material("satin", colour)
    c = np.array((0, 0.28, 0.4))
    for _ in range(n):
        a = rng.uniform(-2.3, 2.3)  # around the crown, back and sides; the face is left clear
        el = rng.uniform(0.15, 1.1)
        dv = np.array((np.sin(a) * np.cos(el), np.cos(a) * np.cos(el) * 0.9 + 0.25, np.sin(el)))
        dv = dv / np.linalg.norm(dv)
        root = c + dv * 1.45
        drop = rng.uniform(2.0, 4.6)
        sway = rng.normal(0, 0.45, 3)
        mid = root + dv * 0.5 + np.array((sway[0], 0.35 + abs(sway[1]) * 0.4, -drop * 0.45))
        tip = mid + np.array((sway[2] + dv[0] * 0.6, 0.25, -drop * 0.55))
        sc.chain([hp(*root), hp(*mid), hp(*tip)], [0.2, 0.15, 0.06], colour, k=0.12, noise=(0.05, 9.0, 1), sharp=0.97)
    for _ in range(4):  # a few sparse greasy patches on the crown
        a, el = rng.uniform(-1.6, 1.6), rng.uniform(0.6, 1.3)
        dv = np.array((np.sin(a) * np.cos(el), np.cos(a) * np.cos(el) + 0.2, np.sin(el)))
        dv = dv / np.linalg.norm(dv)
        sc.ellipsoid(hp(*(c + dv * 1.5)), (0.55, 0.5, 0.18), colour, k=0.2, noise=(0.06, 9.0, 1), sharp=0.97)


def race_head(sc, f, race, i):
    R_ = RACE[race]
    skin = f._race_skin
    if race == "kobold":
        with sc.scaled(KOBOLD_HEAD, pivot=f.J["neck"]):
            kobold_head(sc, f, skin, soft=True)  # the crossbow kobold's round face, the standard for round faces
    elif race == "goblin":
        goblin_head(sc, f, skin, R_["hair"], hood=("#4a3a28" if i == 1 else None))
    elif race == "orc":
        orc_head(sc, f, skin, R_["hair"], tusk=1.0 + 0.2 * (i % 2))
        if i == 1:  # the crossbow orc: thin, lank, unkempt strands rather than a full mane
            orc_straggle(sc, f, R_["hair"])
        else:
            f.hair(("topknot", "long", "short")[i % 3], R_["hair"])
    else:
        f.head(ears=True)
        f.brows(R_["hair"][i % 3], 0.7)
        f.hair(("braid", "ponytail", "long")[i % 3], R_["hair"][i % 3], length=1.0)


def variant(sc, race, weapon, i):
    """One figure: race x weapon. i picks the skin tone and small details."""
    R_ = RACE[race]
    std_material(sc)
    sc.material("glow", "#7af0ff", "#ffb040")
    grounds = {"kobold": ("#6a5a44", "#7a6e5e"), "goblin": ("#5f5a46", "#706a56"), "orc": ("#5a5444", "#6e6656"),
               "elf": ("#4f5a3a", "#6a7258")}
    g_, r_ = grounds[race]
    base(sc, ground=g_, rock=r_, rocks=[(6.5, 4.5, 1.6, 1.2, 0.7), (-7, -4, 1.0, 0.8, 0.4)],
         tufts=[(-6, 5, 5, 1.1)] if race == "elf" else [])
    s = R_["scale"]
    with sc.scaled(s):
        f = race_body(sc, race, i, weapon)
        f.turn = -0.3  # look along the aim
        yaw = -0.42  # swing the aim across the body so a front view shows the weapon in profile
        ws = WSCALE[race]  # weapons are oversized on the small folk (and a bit for the humour)
        if race == "elf" and weapon == "crossbow":
            ws *= 1.5  # the elven crossbow was reading too small
        if race == "orc" and weapon == "crossbow":
            ws *= 1.6  # orc crossbow: heroically oversized
        u = np.array([0, 0, 1.0])
        if weapon == "rifle":  # butt seated in the right shoulder pocket, never at the throat
            d = _yaw(unit((0.04, -1, 0.03)), yaw)
            butt = f.J["shoulderR"] + np.array([0.45, -0.75, -0.45])
            P0 = butt + (d * 2.9 + u * 0.85) * ws
            if race == "kobold":  # left palm up under the (scaled) fore-stock, not inside it; elbow tucked down
                hold(f, P0, d, u, fore=2.6 * ws, poleR=(-1, 0.3, -0.6), poleL=(0.3, -0.1, -1), girth=1.15)
            else:
                hold(f, P0, d, u, fore=2.6 * ws, poleR=(-1, 0.3, -0.6), poleL=(0.5, -0.2, -1))
        elif weapon == "crossbow":
            P0, d, u = low_ready(f)
            P0 = P0 + np.array([0.3, -0.4, 0.8])
            d = _yaw(d, yaw)
            if race == "kobold":  # pointed at the ground: wary, not threatening
                d = unit(d + np.array([0, 0, -0.45]))
                u = unit(u - d * np.dot(u, d))
            hold(f, P0, d, u, fore=2.0 * ws)
        else:  # tube on the right shoulder; both grips forward of it so the forearms reach ahead naturally
            d = _yaw(unit((0.0, -1, 0.04)), yaw * 0.7)
            r_ = LAUNCH[race]["r"]
            T = f.J["shoulderR"] + np.array([0.35, 0, 0.45 + r_ * ws]) + d * 1.4 * ws
            P0 = T - u * (0.4 + r_) * ws
            hold(f, P0, d, u, fore=2.2 * ws, poleR=(-1, 0.2, -1), poleL=(0.5, -0.3, -1))
        race_dress_arms(sc, f, race)
        W, M, T = R_["wood"], R_["metal"], R_["trim"]
        with sc.scaled(ws, pivot=P0):
            if weapon == "rifle":
                fl_rifle(sc, P0, d, u, W, M, T, s=1.1 if race == "elf" else 1.0)
                if race == "elf":
                    sc.capsule(P0 + u * 0.55 - d * 0.6, P0 + u * 0.55 + d * 2.2, 0.22, None, SILVER, k=0.04)  # scope
                    sc.sphere(P0 + u * 0.55 + d * 2.3, 0.18, "#7af0ff", k=0.03, mat="glow")
                if race in ("kobold", "goblin"):
                    sc.torus(P0 + d * 3.4, d, 0.36, 0.12, colour=R_["rag"], k=0.03, noise=(0.03, 8, 1))  # rag binding
            elif weapon == "crossbow":
                fl_crossbow(sc, P0, d, u, W, M, span={"orc": 3.0, "goblin": 3.5}.get(race, 2.6))  # goblins: a huge bow
            else:
                fl_launcher(sc, P0, d, u, **LAUNCH[race])
        if weapon == "crossbow":
            qa, qb = f.t(1.6, 2.5, 16.0), f.t(-1.0, 2.6, 23.4)  # bolt case
            sc.capsule(qa, qb, 0.6, 0.6, LEATHER, k=0.2)
            for o in ((0.2, 0, 0), (-0.2, 0.1, 0)):
                p = qb + np.array(o)
                sc.capsule(p, p + unit(qb - qa) * 1.2, 0.09, None, WOOD, k=0.03)
        race_head(sc, f, race, i)
    if s != 1.0:
        scale_joints(f, s)
    return f


def _make(race, weapon, i):
    def build(sc):
        return variant(sc, race, weapon, i)
    build.__doc__ = f"{race} with a {weapon}"
    return build


VARIANTS = {}
for _ri, _race in enumerate(("kobold", "orc", "goblin", "elf")):
    for _wi, _w in enumerate(("rifle", "crossbow", "bazooka")):
        VARIANTS[f"{_race}_{_w}"] = _make(_race, _w, _wi)
