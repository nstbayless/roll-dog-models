"""Elves, a power-armoured knight, a businessman and an empty suit of armour on display. See GUIDE.md."""
import numpy as np

from body import Figure, base, sgn, scale_joints, R, L
from scene import unit, shade, perp_frame
from characters2 import (std_material, sword, shaft, legs, arm_staff, arm_down, robe, cape, plate, cplate,
                         plate_armour, skirt, IDLE, WIDE, STRIDE, IRON, STEEL, BRASS, GOLD, SILVER, WOOD, WOOD_DK,
                         LEATHER, LEATHER_DK)
from squad import place_hand, gun
from horde import hold_shaft
from saints import fitted_robe


def _anchor(f, draw, ends):
    """Slide the draw point (a real archer's anchor under the jaw) forward and out until the fist sits clear of
    the face and the string and arrow, run from it to the bow's `ends`, pass in front of the face (brushing the
    chin or nose at most) instead of through the head. The head is taken as an ellipsoid in its own frame."""
    hc = f.J["head"]
    ax = [unit(f.hp(*e) - hc) for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
    c0, rad = np.array([0.0, -0.1, -0.05]), np.array([1.45, 1.8, 2.0])

    def inside(p, grow=1.0):
        q = np.array([np.dot(p - hc, a) for a in ax]) - c0
        return float(np.sum((q / (rad * grow)) ** 2)) < 1.0

    fwd, out = -ax[1], -ax[0]
    for _ in range(40):
        hit = inside(draw, 1.3) or any(inside(draw + (e - draw) * t) for e in ends for t in np.linspace(0.02, 0.6, 16))
        if not hit:
            break
        draw = draw + fwd * 0.12 + out * 0.03
    return draw


def bow_draw(sc, f, aim, colour, string="#d8d0bc", length=5.0, arrow=WOOD, head=IRON):
    """Bow held in the left hand at `aim`, drawn to the right cheek. Returns the bow grip."""
    hold_shaft(f, L, aim, (0, 0.05, 1), (-1, 0, 0), pole=(1, 0.2, -1))
    g = f.J["gripL"]
    back = unit((f.J["shoulderL"] - g) * np.array([1, 1, 0]))
    top, bot = g + back * 1.3 + np.array([0, 0, length]), g + back * 1.3 + np.array([0, 0, -length])
    draw = _anchor(f, f.hp(-0.9, -1.45, -1.75), (top, g, bot))
    place_hand(f, R, draw, unit(aim - draw), (0, 0, -1), "fist", pole=(-1, 0.9, 0))
    sc.chain([top, g + back * 0.2 + (0, 0, length * 0.55), g, g + back * 0.2 + (0, 0, -length * 0.55), bot],
             [0.15, 0.24, 0.3, 0.24, 0.15], colour, k=0.15)
    nock = f.J["gripR"]
    for tip in (top, bot):
        sc.capsule(tip, nock, 0.1, None, string, k=0.03)
    ad = unit(g - nock)
    sc.capsule(nock, g + ad * 2.0, 0.11, None, arrow, k=0.03)
    sc.octa(g + ad * 2.35, 0.27, 1.7, head, k=0.04)
    return g


# ---------------------------------------------------------------- elves
def elf_blade(sc):
    """Elf swordswoman in leaf-scale armour, curved blade raised, cloak flaring behind."""
    SKIN, HAIR, ARM, LEAF, CLOAK = "#e8c4a6", "#d8b25a", "#9aa6a0", "#3e6a3a", "#2e4a32"
    std_material(sc); sc.material("metal", ARM)
    base(sc, ground="#4f5a3a", grass="#5a7a33", tufts=[(-6, 4, 6, 1.3), (6, -4, 5, 1.2)], rocks=[(6.5, 4.5, 1.2, 1.0, 0.5)])
    f = Figure(sc, SKIN, build="slim", female=True, elf=True, head_turn=-0.25, head_tilt=0.02, nose=0.9, eye="#3d7a5a")
    legs(f, STRIDE)
    f.trousers(LEAF, thick=0.16)
    f.boots(LEATHER_DK, height=0.8, cuff=ARM)
    f.torso(colour=LEAF)
    f.shirt(LEAF, thick=0.14)
    plate(sc, f.J["chest"] + (0, -0.1, -0.1), (2.55, 1.85, 2.3), (0, -1, 0), 0.3, ARM, th=0.14)
    for i in range(9):  # leaf-scale skirt: short thick plates hanging down over the hips, laid on the body
        a = -1.5 + i * 0.38
        d = np.array([np.sin(a), -np.cos(a), 0])
        q = sc.surface(f.t(0, 0.1, 16.4) + d * 5.0, -d, reach=5.0)
        if q is None:
            continue
        down = unit(d * 0.18 + (0, 0, -1))  # hangs down, flaring only slightly to follow the hips
        sc.ellipsoid(q + d * 0.12 + down * 0.85, (0.6, 1.15, 0.24), ARM if i % 2 else shade(ARM, 0.85),
                     axes=(np.cross(d, (0, 0, 1)), down), k=0.12, sharp=0.97)
    f.belt(17.6, LEATHER, GOLD, thick=0.35)
    # cloak hung from the shoulder blades, behind both arms, streaming back and to her left as she strides in
    bot, top = np.array([1.2, 3.4]), np.array([0.0, 0.75])
    sc.cone(bot[0], bot[1], 5.6, 24.0, 5.0, 2.7, CLOAK, folds=7, famp=0.55, shell=0.24, expo=1.25, squash=1.25,
            lean=tuple(top - bot), clip=(unit((0, -1, 0.15)), (0, 0.85, 20.0)), clipk=0.3, k=0.4, noise=(0.04, 4, 0))
    sc.torus(f.t(0, 0.55, 24.2), (0, 0.3, 1), 1.85, 0.45, Rv=1.55, colour=CLOAK, k=0.3)  # cloak collar
    for x in (-1, 1):  # clasps where the cloak hooks over the collarbones
        q = sc.surface(f.t(x * 1.45, -5, 23.7), (0, 1, 0))
        if q is not None:
            sc.cylinder(q + (0, -0.05, 0), (0, -1, 0.3), 0.36, 0.1, 0.05, GOLD, k=0.04)
    hold_shaft(f, R, f.J["shoulderR"] + (-1.1, -3.2, -0.6), (0.25, -0.4, 1), (1, 0, 0), pole=(-1, 0.3, -1))
    place_hand(f, L, f.J["shoulderL"] + (2.7, -2.2, -3.0), (0.5, -0.6, -0.4), (0, 0.2, -1), "open", pole=(1, 0.3, -0.6))
    for s_ in (R, L):
        f.sleeve(s_, LEAF, thick=0.16, to=0.82)
        el, wr = f.J["elbow" + s_], f.J["wrist" + s_]
        sc.capsule(el + (wr - el) * 0.3, wr - (wr - el) * 0.08, 0.6, 0.52, ARM, k=0.1, sharp=0.95)  # vambraces
    sword(sc, f.J["gripR"], f.J["gripaxisR"], length=7.6, width=0.36, blade=SILVER, hilt=GOLD, guard=0.9, curved=0.05,
          face=(1, 0, 0))
    f.head()
    f.brows(HAIR, 0.7)
    f.hair("braid", HAIR, length=1.2)
    sc.torus(f.hp(0, 0.1, 0.75), unit(f.hp(0, 0.05, 1) - f.J["head"]), 1.58, 0.1, Rv=1.78, colour=GOLD, k=0.04)
    return f


def draped_cloak(sc, f, colour, z0=6.0, n=13):
    """Cloak that hangs from the (possibly twisted) shoulders under gravity: a sheet of overlapping cloth columns,
    each pinned to the upper back and falling in a soft curve to a hem that swings free behind the legs; the
    overlaps read as vertical folds."""
    from characters2 import mantle
    mantle(sc, f, colour)
    rng = np.random.default_rng(7)
    for i, s_ in enumerate(np.linspace(-1, 1, n)):
        out = f.t(s_ * 1.9 * f.w, 6.0, 23.4 + 0.5 * (1 - s_ * s_))
        inn = f.t(s_ * 1.9 * f.w, 0.0, 23.4 + 0.5 * (1 - s_ * s_))
        q = sc.surface(out, inn - out, reach=7.0)
        top = (inn + unit(out - inn) * 1.4) if q is None else q - unit(out - inn) * 0.15
        hem = np.array([s_ * 3.9 + 0.2 * rng.uniform(-1, 1), 3.3 + 0.8 * (1 - s_ * s_) + 0.35 * np.sin(i * 1.9),
                        z0 + 0.5 * abs(s_) + 0.2 * (i % 2)])
        ctl = (top + hem) / 2 + np.array([0, 1.1, 1.5])  # the cloth falls outward off the shoulder blades
        mid = 0.25 * top + 0.5 * ctl + 0.25 * hem  # the curve's midpoint: two long straight runs, no quilting
        sc.capsule(top, mid, 0.42, 0.52, colour, k=0.35)
        sc.capsule(mid, hem, 0.52, 0.6, colour, k=0.35)


def elf_archer(sc):
    """Elf ranger drawing a longbow, aiming out to the front-left."""
    SKIN, HAIR, TUNIC, CLOAK, BOW = "#b88a64", "#1e1612", "#5a6a3a", "#4a5a3a", "#6e4a2a"
    std_material(sc); sc.material("satin", BOW)
    base(sc, ground="#4f5a3a", grass="#5a7a33", tufts=[(-6, 4, 6, 1.3)], rocks=[(6.5, 4.5, 1.6, 1.2, 0.7)])
    # archer's stance: side-on to the target, shoulders turned into line with the arrow, head turned over the bow
    # shoulder to sight along it
    f = Figure(sc, SKIN, build="slim", elf=True, twist=-0.75, head_turn=1.2, head_tilt=-0.04, nose=1.0, eye="#4a3a20")
    legs(f, (((-2.0, 1.4, 10.4), (-2.3, 2.4, 4.1), (-0.8, -0.6, 0)), ((2.0, -1.4, 10.4), (2.5, -1.9, 4.1), (0.7, -0.8, 0))))
    f.trousers("#3e3a2c", thick=0.16)
    f.boots(LEATHER_DK, height=0.85, cuff=LEATHER)
    f.torso(colour=TUNIC)
    f.shirt(TUNIC, thick=0.16)
    sc.cone(0, 0.1, 13.4, 17.6, 2.8, 2.3, TUNIC, folds=7, famp=0.2, shell=0.14, expo=1.0, k=0.3)
    f.belt(17.6, LEATHER, BRASS)
    draped_cloak(sc, f, CLOAK, z0=6.0)
    g = bow_draw(sc, f, f.J["shoulderL"] + np.array([4.0, -4.2, 0.9]), BOW, length=6.2)
    for s_ in (R, L):
        f.sleeve(s_, TUNIC, thick=0.16, to=0.7)
    sc.capsule(f.J["wristL"] - unit(f.J["wristL"] - f.J["elbowL"]) * 1.6, f.J["wristL"], 0.55, 0.5, LEATHER, k=0.1)  # bracer
    qa, qb = f.t(1.6, 2.5, 16.0), f.t(-1.4, 2.9, 24.6)  # quiver
    sc.capsule(qa, qb, 0.8, 0.8, LEATHER, k=0.2)
    for o in ((0.25, 0, 0), (-0.25, 0.1, 0), (0, -0.25, 0)):
        p = qb + np.array(o)
        sc.capsule(p, p + unit(qb - qa) * 1.6, 0.11, None, WOOD, k=0.03)
        sc.box(p + unit(qb - qa) * 1.4, (0.05, 0.3, 0.4), 0.03, "#e8e0cc", axes=(np.cross(unit(qb - qa), (1, 0, 0)), unit(qb - qa)), k=0.03)
    f.head()
    f.brows(HAIR, 0.8)
    f.hair("ponytail", HAIR, length=1.1)
    sc.torus(f.J["neck"] + (0, 0.5, -0.1), (0, 0.3, 1), 1.6, 0.55, Rv=1.4, colour=CLOAK, k=0.3)  # hood down
    return f


def elf_wizard(sc):
    """Elf mage in dusk-coloured robes: crystal-topped staff, a violet light kindling in the open hand."""
    SKIN, HAIR, ROBE, ROBE_DK, TRIM, CRYST, GLOW = ("#e6c8ae", "#6e3a26", "#4a3558", "#27324a", "#a8823e",
                                                    "#b98cff", "#d6c0ff")
    std_material(sc); sc.material("satin", ROBE, ROBE_DK); sc.material("glow", CRYST, GLOW); sc.material("metal", TRIM)
    base(sc, ground="#5a5a4a", rocks=[(-6.5, 4.5, 1.6, 1.3, 0.7), (6, -4, 1.0, 0.8, 0.4)], tufts=[(5.5, 4.5, 5, 1.1)])
    f = Figure(sc, SKIN, build="slim", elf=True, head_turn=0.15, head_tilt=-0.03, nose=0.95, eye="#4a6a3a")
    fitted_robe(sc, f, ROBE, r0=5.2, folds=8, famp=0.45, trim=TRIM)  # one garment from ribs to floor
    f.shirt(ROBE, thick=0.16)
    cape(sc, f, ROBE_DK, z0=3.4, r0=5.8)
    for z in np.arange(23.2, 4.0, -0.5):  # embroidered stole down the front, laid on the robe
        q = sc.surface(f.t(0, -6, z) if z > 17 else np.array([0, -6.0, z]), (0, 1, 0))
        if q is not None:
            sc.box(q + (0, 0.02, 0), (0.42, 0.08, 0.3), 0.05, ROBE_DK, k=0.12)
    f.belt(18.6, ROBE_DK, TRIM, thick=0.3)
    arm_staff(f, R)
    place_hand(f, L, f.J["shoulderL"] + (1.2, -4.6, -0.4), (0, -0.6, 0.8), (0, 0, 1), "open", pole=(1, 0.3, -1))
    for s_ in (R, L):
        f.sleeve(s_, ROBE, thick=0.24, flare=0.7, to=0.82, cuff=TRIM)
    g = f.J["gripR"]
    lo, hi = shaft(sc, g, (0, 0, 1), g[2] - 3.1, 31.0 - g[2], 0.2, WOOD_DK)
    for a in np.linspace(0, 2 * np.pi, 3, endpoint=False):  # silver tines cradling the crystal
        d = np.array([np.cos(a), np.sin(a), 0])
        sc.chain([hi - (0, 0, 0.3), hi + d * 0.7 + (0, 0, 0.8), hi + d * 0.4 + (0, 0, 2.2)], [0.13, 0.12, 0.06], TRIM,
                 k=0.06)
    sc.octa(hi + (0, 0, 1.5), 0.6, 1.8, CRYST, k=0.05)
    w = f.J["wristL"]
    sc.sphere(w + (0, -1.2, 1.3), 0.6, GLOW, k=0.2, mat="glow", sharp=0.3)
    f.head()
    f.brows(HAIR, 0.6)
    f.hair("long", HAIR, length=1.3)
    sc.torus(f.hp(0, 0.1, 0.75), unit(f.hp(0, 0.05, 1) - f.J["head"]), 1.58, 0.1, Rv=1.78, colour=TRIM, k=0.04)
    sc.octa(f.hp(0, -1.62, 0.9), 0.18, 1.4, CRYST, k=0.03)
    return f


# ---------------------------------------------------------------- power armour
def power_knight(sc):  # retired: moved to the power armour army as pa_power_knight (powerarmour.py)
    """Sealed power armour, field-worn: lunging forward with a hard-light blade, carbine locked to the reactor pack.
    Layered, sculpted plates over a dark flex suit; no skin anywhere."""
    UNDER, ARM, ARM_DK, TRIM, ACC, CLOTH = "#141618", "#4c535a", "#2a2f34", "#5d6444", "#c8521e", "#3a3c30"
    VISOR, BLADE, CORE = "#ff4a30", "#7ff4ff", "#e8ffff"
    std_material(sc)
    base(sc, ground="#4a4842", rock="#5e5a52", rocks=[(-7, 4.5, 2.0, 1.6, 0.8), (6.5, -4.5, 1.2, 1.0, 0.5)])
    with sc.part("base"):
        sc.box((5.6, 4.2, 3.3), (1.3, 0.8, 0.35), 0.1, "#6a6658", axes=((0.8, 0.6, 0), (-0.6, 0.8, 0)), k=0.1)
        sc.box((-4.8, -5.5, 3.25), (0.9, 0.5, 0.3), 0.1, "#5a5650", axes=((0.3, 1, 0), (-1, 0.3, 0)), k=0.1)
    LUNGE = (((-2.7, 2.0, 9.4), (-3.1, 4.6, 4.6), (-0.4, -1, -0.3)), ((2.8, -3.6, 9.2), (3.1, -3.9, 4.1), (0.35, -1, 0)))
    with sc.scaled(1.12):
        f = Figure(sc, UNDER, build="heavy", lean=0.2, drop=0.9, head_turn=0.12, head_tilt=0.1)
        sc.material("satin", ARM, ARM_DK, TRIM, ACC); sc.material("matte", UNDER, CLOTH)
        sc.material("gloss", "#0e1216")
        sc.material("glow", VISOR, BLADE, CORE)
        legs(f, LUNGE)
        f.torso(chest=False)
        # arms: blade raised back over the right shoulder, left hand thrust forward to guard
        hold_shaft(f, R, f.J["shoulderR"] + (-2.2, -1.4, -2.6), (-0.78, -0.1, 0.62), (1, 0, 0), pole=(-1, 0.6, -0.6))
        place_hand(f, L, f.J["shoulderL"] + (1.4, -5.2, -1.6), (0.1, -1, 0.1), (-0.3, 0, -1), "fist", pole=(1, 0.4, -1))
        for s_ in (R, L):
            f.sleeve(s_, UNDER, thick=0.14, to=0.85)
        ch = f.J["chest"]
        # ---- torso: sculpted breastplate, segmented abdomen, high collar
        sc.ellipsoid(ch + (0, -0.05, -0.2), (3.1, 2.3, 2.85), ARM, k=0.1, sharp=0.95, shell=0.24,
                     clip=((0, 1, 0), ch + (0, 0.25, 0)), clipk=0.05)  # breastplate: a rounded, muscled shell
        sc.ellipsoid(ch + (0, -0.1, -1.1), (2.4, 1.8, 1.7), ARM, k=0.6, sharp=0.95)  # sloping down to the abdomen
        sc.ellipsoid(ch + (0, 0.15, -0.1), (3.0, 2.15, 2.75), ARM_DK, k=0.1, sharp=0.95, shell=0.22,
                     clip=((0, -1, 0), ch + (0, 0.25, 0)), clipk=0.05)
        for x in (-1, 1):  # angular pectoral plates
            q = sc.surface(f.t(x * 1.25, -6, 22.6), (0, 1, 0))
            if q is not None:
                sc.box(q + (0, 0.12, 0.1), (1.15, 0.16, 0.7), 0.14, TRIM, axes=((1, 0, x * 0.25), (0, 1, 0.3)), k=0.15,
                       sharp=0.95)  # thin, low pectoral plates laid flush on the curve
                sc.box(q + (x * 0.2, -0.22, -0.62), (1.0, 0.1, 0.06), 0.03, ACC, axes=((1, 0, x * 0.25), (0, 1, 0)),
                       k=0.03)
        q = sc.surface(f.t(0, -6, 21.0), (0, 1, 0))
        if q is not None:
            sc.box(q + (0, -0.05, 0.2), (0.22, 0.3, 1.3), 0.1, ARM_DK, k=0.1)  # keel
        for i, z in enumerate((19.3, 18.5, 17.8)):  # flexible stacked plates over the belly; dark suit at the sides
            q = sc.surface(f.t(0, -6, z), (0, 1, 0))
            if q is not None:
                sc.box(q + (0, 0.1, 0), (1.45 - 0.12 * i, 0.24, 0.36), 0.08, ARM if i % 2 == 0 else ARM_DK,
                       axes=((1, 0, 0), (0, 1, 0.35)), k=0.08, sharp=0.95)
        sc.torus(f.J["neck"] + (0, 0.25, -0.45), (0, 0.15, 1), 1.75, 0.55, Rv=1.6, colour=ARM_DK, k=0.2)  # collar
        sc.cylinder(f.J["neck"] + (0, 0.45, 0.35), (0, 0.2, 1), 1.85, 0.85, 0.4, ARM, k=0.2, shell=0.28)  # gorget
        sc.box(f.J["neck"] + (0, 1.6, 0.9), (1.9, 0.5, 1.2), 0.35, ARM_DK, k=0.2)  # high back guard
        for x in (-1, 1):  # raised collar flanges guarding the neck
            sc.box(f.J["neck"] + (x * 1.55, -0.2, 0.15), (0.2, 1.0, 0.75), 0.12, ARM, axes=((1, 0, 0), (0, 1, 0.2)),
                   k=0.1)
        # ---- hips: belt with pouches, groin plate, tassets, tattered cloth behind
        c = f.belt(17.2, ARM_DK, TRIM, thick=0.42)
        for p_ in ((-1.8, -1.0, -0.2), (1.8, -1.0, -0.2), (2.5, 0.6, -0.2), (-2.5, 0.6, -0.2)):
            sc.box(c + p_ * np.array([0.95, 0.95, 1]), (0.42, 0.3, 0.46), 0.05, CLOTH, k=0.06)
        plate(sc, f.t(0, -1.4, 15.6), (1.15, 0.6, 1.4), (0, -1, 0.2), -0.1, ARM, th=0.18)
        for s_ in (R, L):
            x = sgn(s_)
            hip = f.J["hip" + s_]
            sc.box(hip + (x * 1.1, -0.35, 0.5), (0.24, 1.15, 1.25), 0.06, ARM,
                   axes=((np.cos(0.3) * x, 0, np.sin(0.3)), (0, 1, 0)), k=0.1, sharp=0.95)  # tassets
        rng = np.random.default_rng(11)
        for x in np.linspace(-1.7, 1.7, 8):  # ragged cloth hanging behind
            Lc = rng.uniform(2.6, 4.4)
            top = f.t(x, 1.95, 17.0)
            sc.box(top + (0, 0.45, -Lc / 2), (0.26, 0.09, Lc / 2), 0.05, CLOTH, axes=((1, 0, 0), (0, 1, 0.2)), k=0.15,
                   noise=(0.04, 4, 0))
        # ---- shoulders: three stacked, angled plates each
        for s_ in (R, L):
            sh = f.J["shoulder" + s_]
            o = np.array([sgn(s_), 0, 0])
            sc.sphere(sh + o * 0.8 + (0, 0, 0.5), 1.4, ARM_DK, k=0.3)  # shoulder bulk under the plates
            c_ = sh + o * 1.0 + (0, 0, 0.6)
            sc.ellipsoid(c_, (1.95, 1.9, 1.05), ARM, shell=0.24, k=0.15, sharp=0.97,
                         clip=((0, 0, -1), sh + (0, 0, 0.1)), clipk=0.05)  # low, flat-topped shell pauldron
            for j in (1, 2):  # two lames stepping down and out over the upper arm
                cl = sh + o * (1.25 + 0.2 * j) + (0, 0, 0.6 - 0.6 * j)
                sc.ellipsoid(cl, (1.8 - 0.1 * j, 1.8 - 0.1 * j, 0.8), ARM if j == 1 else ARM_DK, shell=0.2, k=0.1,
                             sharp=0.97, clip=((0, 0, -1), cl + (0, 0, -0.1)), clip2=(-o, sh + o * 0.6), clipk=0.05)
            sc.box(c_ + o * 0.2 + (0, 0, 0.95), (1.1, 1.6, 0.2), 0.08, TRIM, axes=(unit(o + (0, 0, -0.35)), (0, 1, 0)),
                   k=0.25, sharp=0.97)  # angular olive ridge along its top
            sc.torus(sh + o * 1.0 + (0, 0, 0.15), (0, 0, 1), 1.9, 0.16, Rv=1.85, colour=ARM_DK, k=0.08)  # rolled rim
            if s_ == L:  # unit marking
                q = sc.surface(sh + o * 4 + (0, 0, 0.1), -o)
                if q is not None:
                    for dz in (0.25, -0.15):
                        sc.box(q + (0, 0, dz), (0.06, 0.75, 0.1), 0.03, ACC, k=0.03)
        # ---- arms: upper plates, elbow cops, heavy gauntlets
        for s_ in (R, L):
            sh, el, wr = f.J["shoulder" + s_], f.J["elbow" + s_], f.J["wrist" + s_]
            o = np.array([sgn(s_), 0, 0])
            a, b = unit(el - sh), unit(wr - el)
            cplate(sc, sh + a * 1.3, el - a * 0.35, 1.15, 1.0, o + (0, -0.3, 0), -0.35, ARM, th=0.18)
            sc.sphere(el - a * 0.05, 0.62, ARM_DK, k=0.12, sharp=0.95)
            sc.capsule(el - a * 0.1, el - a * 0.1 + unit(a - b) * 0.9, 0.42, 0.12, ARM, k=0.1, sharp=0.97)  # elbow spur
            u_b, v_b = perp_frame(b)
            hl = (np.linalg.norm(wr - el) - 0.85) / 2
            sc.box(el + b * (0.55 + hl), (0.82, hl, 0.78), 0.3, ARM, axes=(u_b, b), k=0.12,
                   sharp=0.95)  # vambrace: a faceted box, not a tube
            sc.torus(wr - b * 0.35, b, 0.8, 0.14, colour=ARM_DK, k=0.06)
            if s_ == L:  # wrist unit with a glowing readout
                u_, _ = perp_frame(b)
                top = unit(np.cross(b, (1, 0, 0)))
                if top[2] < 0:
                    top = -top
                sc.box(el + b * 1.7 + top * 0.85, (0.55, 1.0, 0.3), 0.1, ARM_DK, axes=(np.cross(b, top), b), k=0.1)
                sc.box(el + b * 1.7 + top * 1.15, (0.35, 0.6, 0.05), 0.03, CORE, axes=(np.cross(b, top), b), k=0.03,
                       mat="glow")
        # ---- legs: thigh plates, pointed knee guards, greaves, armoured boots
        for s_ in (R, L):
            hip, kn, an = f.J["hip" + s_], f.J["knee" + s_], f.J["ankle" + s_]
            x = sgn(s_)
            cplate(sc, hip + (kn - hip) * 0.1, kn - (kn - hip) * 0.12, 1.85, 1.3, (x * 0.4, -1, 0), -0.4, ARM, th=0.2)
            cplate(sc, hip + (kn - hip) * 0.15, kn - (kn - hip) * 0.2, 1.8, 1.25, (x, 0.2, 0), -0.25, ARM_DK, th=0.18)
            sh_d = unit(an - kn)
            fwd = unit(np.cross(sh_d, (1, 0, 0)))
            if fwd[1] > 0:
                fwd = -fwd
            sc.ellipsoid(kn + fwd * 0.7 + (0, 0, 0.1), (0.78, 0.42, 0.9), ARM_DK, axes=((1, 0, 0), fwd), k=0.12,
                         sharp=0.95)
            sc.capsule(kn + fwd * 1.2, kn + fwd * 1.75 + (0, 0, 0.5), 0.3, 0.08, ARM, k=0.08, sharp=1.0)  # knee spike
            gl = np.linalg.norm(an - kn)
            sc.box((kn + an) / 2 + sh_d * 0.1 + fwd * 0.1, (1.2, 1.1, gl * 0.42), 0.28, ARM,
                   axes=(np.cross(sh_d, fwd), fwd), k=0.15, sharp=0.97)  # greave
            th_d = unit(kn - hip)
            tf = unit(np.cross(th_d, (1, 0, 0)))
            if tf[1] > 0:
                tf = -tf
            sc.box((hip + kn) / 2 + tf * 1.35, (1.05, 0.22, np.linalg.norm(kn - hip) * 0.36), 0.08, TRIM,
                   axes=(np.cross(th_d, tf), tf), k=0.1, sharp=0.97)  # thigh plate
            sc.box(kn + sh_d * 2.6 + fwd * 1.1, (0.2, 0.22, 1.9), 0.06, ARM_DK, axes=((1, 0, 0), fwd), k=0.1)  # ridge
            f.foot(s_, ARM_DK, 1.3)
            ft = f.J["foot" + s_]
            fh = unit(np.array([ft[0], ft[1], 0]))
            sc.box(np.array([an[0], an[1], 3.7]) + fh * 1.35, (1.0, 0.8, 0.5), 0.15, ARM,
                   axes=(np.cross(fh, (0, 0, 1)), fh), k=0.15)  # toe cap
            sc.torus(an + (0, 0, 0.25), (0, 0, 1), 1.05, 0.22, colour=ARM_DK, k=0.1)
        # ---- reactor pack and slung carbine
        sc.box(f.t(0, 3.05, 21.6), (2.25, 1.2, 2.45), 0.5, ARM_DK, k=0.25)
        sc.box(f.t(0, 3.6, 23.6), (1.7, 0.75, 0.6), 0.3, ARM, k=0.15)
        for x in (-1, 1):
            sc.cylinder(f.t(x * 1.45, 3.9, 24.4), (0, 0.35, 1), 0.55, 0.85, 0.15, ARM, k=0.1)  # exhausts
            sc.cylinder(f.t(x * 1.45, 4.2, 25.3), (0, 0.35, 1), 0.4, 0.06, 0.04, "#1a1a1a", k=0.04)
            sc.box(f.t(x * 1.1, 4.27, 20.4), (0.12, 0.06, 1.0), 0.04, CORE, k=0.03, mat="glow")  # cell lights
        gun(sc, f.t(0.6, 4.95, 21.2), unit((0.72, 0, 0.69)), (0, 1, 0), "carbine")
        # ---- the blade: a flat edge of hard light from a heavy emitter hilt
        g, s = f.J["gripR"], unit(f.J["gripaxisR"])
        sc.capsule(g - s * 1.1, g + s * 0.7, 0.3, None, ARM_DK, k=0.04)
        sc.sphere(g - s * 1.25, 0.38, ARM, k=0.04)
        w, _ = perp_frame(s)
        sc.box(g + s * 1.0, (0.55, 0.5, 0.36), 0.12, ARM, axes=(w, s), k=0.05)  # emitter
        sword(sc, g + s * 0.3, s, length=12.0, width=0.8, blade=BLADE, hilt=ARM_DK, grip=ARM_DK, guard=0.01,
              curved=0.07, face=(0, -1, 0), thick=0.2)  # a great hard-light blade, heroically oversized
        # ---- helmet: armoured cranium, swept brow, narrow visor, wedge faceplate, side sensors
        hp, hc = f.hp, f.J["head"]
        hf = unit(hp(0, -1, 0) - hc)
        with sc.dense(1.5):
            sc.ellipsoid(hp(0, 0.25, 0.4), (1.8, 2.05, 1.85), ARM, k=0.2, sharp=0.95, clip=((0, 0, -1), hp(0, 0, -0.75)),
                         clipk=0.12)
            sc.ellipsoid(hp(0, 0.9, -0.9), (1.75, 1.2, 0.95), ARM_DK, k=0.3, sharp=0.95)  # neck guard
            # dark wraparound visor under a brow ridge, an angular jaw guard below, sensor pods at the ears
            with sc.detail(0.06):
                sc.ellipsoid(hp(0, 0.05, 0.15), (1.95, 2.2, 0.36), "#0e1216", k=0.04, sharp=1.0,
                             clip=(-hf, hp(0, -0.5, 0)), clipk=0.05)
            sc.box(hp(0, -1.45, -0.95), (1.1, 0.75, 0.62), 0.3, ARM, axes=((1, 0, 0), unit(hf + (0, 0, -0.25))),
                   k=0.2, sharp=0.97)  # jaw guard
            sc.capsule(hp(0, -2.05, -0.55), hp(0, -1.85, -1.4), 0.14, 0.12, ARM_DK, k=0.08)  # its centre ridge
            for x in (-1, 1):  # filter cans either side of the jaw
                sc.cylinder(hp(x * 0.95, -1.5, -1.15), unit(hf * 0.7 + (x * 0.7, 0, -0.2)), 0.38, 0.3, 0.12, ARM_DK,
                            k=0.08)
            sc.capsule(hp(-1.5, -1.25, 0.72), hp(1.5, -1.25, 0.72), 0.2, None, ARM, k=0.15)  # brow ridge
            sc.box(hp(0, 0.1, 1.85), (0.22, 1.7, 0.2), 0.1, ARM_DK, k=0.15)  # crown ridge
            for x in (-1, 1):
                sc.box(hp(x * 1.75, 0.1, -0.25), (0.35, 0.85, 0.85), 0.25, ARM_DK, k=0.12)  # sensor pods
                q = sc.surface(hp(x * 0.55, -4, 0.15), hf)
                if q is not None:
                    sc.sphere(q, 0.17, VISOR, k=0.03, mat="glow")  # sensor eyes behind the visor
            sc.sphere(hp(0.25, -1.9, 0.0), 0.12, VISOR, k=0.03, mat="glow")
            sc.capsule(hp(-1.95, 0.4, 0.2), hp(-2.2, 1.6, 2.8), 0.08, 0.05, ARM_DK, k=0.03)  # antenna
    scale_joints(f, 1.12)
    return f


# ---------------------------------------------------------------- businessman
def businessman(sc):
    """Modern business suit: on the phone, briefcase in hand, mid-stride."""
    SKIN, HAIR, SUIT, SHIRT, TIE, SHOE = "#8a5a3c", "#1a1410", "#2a3242", "#f2f0ea", "#7a1e2a", "#141210"
    std_material(sc); sc.material("gloss", SHOE, "#101012"); sc.material("satin", TIE)
    base(sc, ground="#8a8a86", rock="#9a9a96", rocks=[], tufts=[])
    for x in (-4.0, 0.0, 4.0):  # paving joints
        with sc.part("base"):
            sc.box((x + 2.0, 0, 3.0), (0.05, np.sqrt(8.8 ** 2 - (x + 2.0) ** 2), 0.05), 0.02, "#6a6a66", k=0.02)
    f = Figure(sc, SKIN, build="avg", head_turn=0.3, head_tilt=-0.03, nose=1.05)
    legs(f, STRIDE)
    f.trousers(SUIT, thick=0.2)
    for s_ in (R, L):
        f.foot(s_, SHOE, 1.08)
    f.torso(colour=SUIT)
    f.shirt(SUIT, thick=0.2)
    # jacket skirt: its top starts up under the ribs, inside the shirt, and flares over the hips (no ledge, no hoop);
    # cut away at the front below the button like a real single-breasted jacket, with a vent behind
    skirt(sc, f, 19.6, 14.4, 1.6 * f.w, 2.85, SUIT, folds=4, famp=0.08, shell=0.16, expo=0.8, k=0.45,
          squash=1.25, clip=(unit((0, -1, -0.55)), f.t(0, -1.25, 17.4)), clipk=0.15)
    sc.box(f.t(0, 2.5, 15.0), (0.07, 0.45, 0.9), 0.03, None, op="s", k=0.03)  # rear vent
    with sc.detail(0.08):
        for z in np.arange(24.1, 20.2, -0.2):  # shirt V, lapels and tie, following the chest
            t = (24.1 - z) / 3.9
            wv = 0.95 * (1 - t) + 0.12
            q = sc.surface(f.t(0, -5, z), (0, 1, 0))
            if q is None:
                continue
            sc.box(q + (0, 0.02, 0), (wv, 0.06, 0.16), 0.03, SHIRT, k=0.08)
            for x in (-1, 1):
                sc.box(q + (x * (wv + 0.2), -0.04, 0), (0.22, 0.08, 0.16), 0.04, shade(SUIT, 0.75), k=0.08)
            if z < 23.7:
                sc.box(q + (0, -0.1, 0), (min(0.13 + 0.2 * t, wv - 0.04), 0.06, 0.16), 0.03, TIE, k=0.05)
        q = sc.surface(f.t(0, -5, 23.85), (0, 1, 0))
        if q is not None:
            sc.sphere(q + (0, -0.12, 0), 0.22, TIE, k=0.05)  # knot
        for z in (19.4, 18.2):
            q = sc.surface(f.t(0.15, -5, z), (0, 1, 0))
            if q is not None:
                sc.sphere(q, 0.13, "#101012", k=0.03)
        q = sc.surface(f.t(1.4, -5, 22.9), (0, 1, 0))
        if q is not None:
            sc.box(q, (0.35, 0.05, 0.14), 0.03, SHIRT, k=0.03)  # pocket square
    f.belt(17.0, "#141210", SILVER, thick=0.28)
    ear = f.hp(-1.55, 0.0, -0.3)  # phone pressed to the right ear
    place_hand(f, R, ear + np.array([-0.35, -0.2, -0.5]), (0.1, -0.1, 1), (1, 0, 0), "relaxed", pole=(-1, -0.3, -1))
    arm_down(f, L, "grip", out=0.3)
    for s_ in (R, L):
        f.sleeve(s_, SUIT, thick=0.2, to=0.88, cuff=SHIRT)
    sc.box(ear + np.array([-0.15, -0.15, -0.25]), (0.12, 0.45, 0.85), 0.08, "#101012", axes=((1, 0, 0), (0, 0.2, 1)),
           k=0.04)  # phone
    sc.torus(f.J["wristL"] + unit(f.J["elbowL"] - f.J["wristL"]) * 0.35, f.J["elbowL"] - f.J["wristL"], 0.5, 0.12,
             colour=SILVER, k=0.03)  # watch
    g = f.J["gripL"]
    sc.capsule(g + (0, -0.5, 0), g + (0, 0.5, 0), 0.14, None, "#2a1e16", k=0.03)  # briefcase handle
    cc = g + np.array([0.15, 0, -1.6])
    sc.box(cc, (0.5, 2.0, 1.4), 0.15, "#3a2418", k=0.05, mat="leather")
    for y in (-0.8, 0.8):
        sc.capsule(g + (0, y, 0), cc + (0, y, 1.3), 0.1, None, "#2a1e16", k=0.03)
        sc.box(cc + (0, y, 0.9), (0.55, 0.15, 0.15), 0.04, BRASS, k=0.03)
    f.head()
    f.brows(HAIR, 1.0)
    f.hair("short", HAIR)
    return f


# ---------------------------------------------------------------- suit of armour
def armour_statue(sc):
    """Empty suit of plate on display: sparrow-beaked great helm, fluted plates with lames at every joint, hands
    resting on a greatsword planted point-down."""
    STEEL_, STEEL_DK, PLUME, STONE, LEATH = "#a8acb4", "#9ca0a8", "#8a1e24", "#8a8478", "#4a3426"
    std_material(sc); sc.material("metal", STEEL_, STEEL_DK)
    base(sc, ground=STONE, rock="#9a9488", rocks=[], tufts=[])
    for x in (-3.5, 3.5):  # flagstone joints
        with sc.part("base"):
            sc.box((x, 0, 3.0), (0.06, np.sqrt(8.8 ** 2 - x ** 2), 0.06), 0.02, "#5a564e", k=0.02)
    f = Figure(sc, STEEL_, build="avg", head_tilt=0.0)  # one steel under the plates too: no two-grey speckle
    sc.material("metal", STEEL_)  # Figure() registers its skin colour as "skin": make the steel metal again
    legs(f, (((-1.9, -0.2, 10.4), (-2.1, 0.2, 4.1), (-0.3, -1, 0)), ((1.9, -0.2, 10.4), (2.1, 0.2, 4.1), (0.3, -1, 0))))
    f.torso(colour=STEEL_, chest=False)

    def lame_ring(c, axis, r, th=0.12, rv=None):  # raised rolled edge of a plate
        sc.torus(c, axis, r, th, Rv=rv, colour=STEEL_, k=0.05, sharp=0.97)

    def fan(c, out, up, size):  # flat fan-shaped wing on the outside of a couter or poleyn
        out, up = unit(out), unit(up)
        sc.ellipsoid(c + out * 0.35, (size * 0.75, size, 0.12), STEEL_, axes=(unit(np.cross(up, out)), up), k=0.12,
                     sharp=0.97)
        sc.capsule(c + out * 0.45 + up * size * 0.8, c + out * 0.45 - up * size * 0.8, 0.07, None, STEEL_DK, k=0.04)

    # ---- breastplate: a flat-fronted box with a keel, a plackart overlapping its lower edge, backplate
    ch = f.J["chest"]
    # rounded, pigeon-breasted plates: a deep egg-shaped front, a flatter back
    sc.ellipsoid(ch + (0, -0.05, -0.25), (2.7, 1.95, 2.65), STEEL_, k=0.1, sharp=0.97, shell=0.2,
                 clip=((0, 1, 0), ch + (0, 0.2, 0)), clipk=0.05)
    sc.ellipsoid(ch + (0, -0.3, -0.9), (2.2, 1.75, 1.9), STEEL_, k=0.6, sharp=0.97)  # swell of the belly
    sc.ellipsoid(ch + (0, 0.0, 1.0), (2.6, 1.8, 1.55), STEEL_, k=0.5, sharp=0.97)  # fills out the upper chest
    sc.ellipsoid(ch + (0, 0.15, -0.15), (2.65, 1.75, 2.6), STEEL_, k=0.1, sharp=0.97, shell=0.2,
                 clip=((0, -1, 0), ch + (0, 0.2, 0)), clipk=0.05)
    q = sc.surface(f.t(0, -6, 21.8), (0, 1, 0))
    if q is not None:
        sc.capsule(q + (0, 0.05, 1.8), q + (0, 0.05, -1.6), 0.16, 0.12, STEEL_, k=0.12, sharp=0.97)  # keel
    q = sc.surface(f.t(0, -6, 19.6), (0, 1, 0))
    if q is not None:  # plackart: pointed upper edge
        sc.box(q + (0, 0.2, -0.4), (1.7, 0.35, 1.0), 0.3, STEEL_, k=0.12, sharp=0.97)
        sc.box(q + (0, 0.2, 0.55), (0.75, 0.3, 0.75), 0.2, STEEL_, axes=((1, 0, 1), (0, 1, 0)), k=0.12, sharp=0.97)
    sc.torus(f.J["neck"] + (0, 0.1, -0.35), (0, 0.1, 1), 1.55, 0.42, colour=STEEL_, k=0.2)  # gorget
    lame_ring(f.J["neck"] + (0, 0.1, -0.05), (0, 0.1, 1), 1.4, 0.13)
    # ---- fauld: stacked hoops (lames) flaring over the hips, tassets hanging in front of the thighs
    for i, z in enumerate((17.3, 16.6, 15.9, 15.2)):
        r = 2.45 + 0.13 * i
        sc.cone(0, 0.1, z - 0.75, z, r + 0.12, r - 0.12, STEEL_, folds=0, famp=0, shell=0.14, expo=1.0, k=0.08,
                squash=1.2)
        lame_ring((0, 0.1, z - 0.72), (0, 0, 1), r + 0.17, 0.08, rv=(r + 0.17) / 1.2)
    for sd in (R, L):
        x = sgn(sd)
        for i in range(3):  # tassets: three lames each
            c = f.t(x * 1.45, -1.75 - 0.08 * i, 14.2 - 0.95 * i)
            sc.box(c, (1.0 - 0.05 * i, 0.12, 0.55), 0.1, STEEL_, axes=((1, 0, 0), (0, 1, -0.25)), k=0.06, sharp=0.97)
            sc.capsule(c + (-0.95, -0.12, -0.5), c + (0.95, -0.12, -0.5), 0.07, None, STEEL_, k=0.04)
    gs = np.array([0, -3.0, 17.0])  # sword grip, both hands resting on it
    d = np.array([0, 0, -1.0])
    hold_shaft(f, R, gs - d * 0.35, d, (1, 0, 0), pole=(-1, 0.4, -0.6))
    hold_shaft(f, L, gs + d * 0.45, d, (-1, 0, 0), pole=(1, 0.4, -0.6))
    for sd in (R, L):
        x = sgn(sd)
        o = np.array([x, 0, 0])
        sh, el, wr = f.J["shoulder" + sd], f.J["elbow" + sd], f.J["wrist" + sd]
        a, b = unit(el - sh), unit(wr - el)
        # pauldron: a domed cop with three lames stepping down the arm and a standing haute-piece
        sc.ellipsoid(sh + o * 0.55 + (0, 0, 0.35), (1.65, 1.6, 1.05), STEEL_, shell=0.16, k=0.12, sharp=0.97,
                     clip=((0, 0, -1), sh + (0, 0, -0.2)), clipk=0.05)
        sc.sphere(sh + o * 0.4, 1.05, STEEL_DK, k=0.2)  # padding so the shell never floats
        for i in range(3):
            c = sh + o * (0.8 + 0.12 * i) + a * (0.55 + 0.55 * i)
            sc.capsule(c - (0, 0.9 - 0.1 * i, 0), c + (0, 0.9 - 0.1 * i, 0), 0.95 - 0.12 * i, None, STEEL_, k=0.08,
                       sharp=0.97, clip=(-o, c - o * 0.15), clipk=0.05)
        sc.box(sh + o * 0.05 + (0, 0, 1.35), (0.1, 1.1, 0.5), 0.08, STEEL_, axes=(unit(o + (0, 0, 0.5)), (0, 1, 0)),
               k=0.06, sharp=0.97)  # haute-piece guarding the neck
        # rerebrace, couter with a fan wing, vambrace flared at the cuff, bell-cuffed gauntlet
        sc.capsule(sh + a * 2.2, el - a * 0.45, 0.72, 0.62, STEEL_, k=0.1, sharp=0.97)
        lame_ring(el - a * 0.5, a, 0.66, 0.09)
        sc.sphere(el, 0.66, STEEL_, k=0.1, sharp=0.97)
        lame_ring(el + b * 0.45, b, 0.62, 0.09)
        fan(el, o + (0, 0.3, 0), unit(a - b), 0.85)
        sc.capsule(el + b * 0.55, wr - b * 0.7, 0.6, 0.5, STEEL_, k=0.1, sharp=0.97)
        side = unit(o - b * np.dot(o, b))
        sc.capsule(el + b * 0.8 + side * 0.55, wr - b * 0.9 + side * 0.46, 0.08, 0.06, STEEL_, k=0.05)  # ridge
        bell = wr - b * 0.2
        sc.capsule(wr - b * 1.05, wr - b * 0.1, 0.52, 0.78, STEEL_, k=0.08, sharp=0.97, shell=0.12,
                   clip=(b, bell), clipk=0.04)  # flared gauntlet cuff
        # legs: cuisse with a rolled top edge, poleyn cup with fan wing and lames, shaped greave, laminated sabaton
        hip, kn, an = f.J["hip" + sd], f.J["knee" + sd], f.J["ankle" + sd]
        th_d, sh_d = unit(kn - hip), unit(an - kn)
        cplate(sc, hip + th_d * 0.9, kn - th_d * 0.45, 1.5, 1.1, (x * 0.3, -1, 0), -0.25, STEEL_, th=0.16)
        lame_ring(hip + th_d * 1.2 + (0, -0.15, 0), th_d, 1.3, 0.1, rv=1.25)
        for t in (0.75, 0.4):
            lame_ring(kn - th_d * t, th_d, 0.98, 0.09)
        sc.ellipsoid(kn + (0, -0.35, 0), (0.85, 0.7, 0.9), STEEL_, k=0.1, sharp=0.97)  # poleyn cup
        fan(kn + (x * 0.55, -0.2, 0), (x, -0.2, 0), (0, 0, 1), 0.8)
        lame_ring(kn + sh_d * 0.75, sh_d, 0.88, 0.09)
        sc.chain([kn + sh_d * 0.9, kn + sh_d * 2.6 + (0, 0.25, 0), an - sh_d * 0.6], [0.82, 0.92, 0.66], STEEL_,
                 k=0.15, sharp=0.97)  # greave swelling over the calf
        sc.capsule(kn + sh_d * 1.0 + (0, -0.8, 0), an - sh_d * 0.8 + (0, -0.62, 0), 0.1, 0.08, STEEL_, k=0.08)  # shin ridge
        f.foot(sd, STEEL_, 1.15)  # sabatons
        ft = f.J["foot" + sd]
        fh = unit(np.array([ft[0], ft[1], 0]))
        for i in range(4):  # lames over the instep
            c = np.array([an[0], an[1], 4.15 - 0.12 * i]) + fh * (0.35 + 0.42 * i)
            sc.capsule(c - np.cross(fh, (0, 0, 1)) * 0.6, c + np.cross(fh, (0, 0, 1)) * 0.6, 0.1, None, STEEL_DK,
                       k=0.05)
    sword(sc, gs, d, length=12.2, width=0.6, blade="#dfe6ee", hilt="#3a3c42", grip=LEATH, guard=1.6,
          face=(1, 0, 0), thick=0.11)
    # ---- helm: a tall crown with a comb, a pointed sparrow-beak visor with one sight slit, a bevor below
    hp, hc = f.hp, f.J["head"]
    up, fw, rt = unit(hp(0, 0, 1) - hc), unit(hp(0, -1, 0) - hc), unit(hp(1, 0, 0) - hc)
    with sc.dense(1.5):
        sc.ellipsoid(hp(0, 0.25, 0.35), (1.45, 1.75, 1.95), STEEL_, k=0.15, sharp=0.97)  # crown: narrow, tall
        sc.box(hp(0, 0.2, 1.4), (0.14, 1.6, 0.85), 0.12, STEEL_, axes=(rt, fw), k=0.15, sharp=0.97)  # comb
        diag = (unit(rt + fw), unit(-rt + fw))  # box turned 45 degrees about the vertical: its edge points forward
        sc.box(hp(0, -0.55, -0.15), (1.12, 1.12, 1.0), 0.18, STEEL_, axes=diag, k=0.12, sharp=0.97,
               clip=(-fw, hp(0, -0.2, 0)), clipk=0.05)  # sparrow-beak visor
        sc.capsule(hp(0, -2.05, 0.65), hp(0, -2.05, -0.95), 0.1, 0.08, STEEL_, k=0.1)  # the beak's edge
        sc.box(hp(0, -1.6, 0.35), (1.6, 1.0, 0.07), 0.02, None, axes=(rt, fw), op="s", k=0.02)  # sight slit
        for z in (-0.45, -0.75):
            for x in (-0.55, -0.35, 0.35, 0.55):
                sc.sphere(hp(x, -1.55, z), 0.09, None, op="s", k=0.02)  # breaths
        sc.ellipsoid(hp(0, -0.2, -1.45), (1.5, 1.6, 0.8), STEEL_, k=0.25, sharp=0.97)  # bevor
        sc.cylinder(hp(0, -0.35, 0.35), rt, 0.2, 1.6, 0.05, STEEL_DK, k=0.05)  # visor pivots
        sc.chain([hp(0, 0.6, 2.15), hp(0, 1.6, 2.7), hp(0, 2.7, 2.3), hp(0, 3.3, 1.0)], [0.35, 0.45, 0.35, 0.15], PLUME,
                 k=0.3, noise=(0.04, 8, 1))  # plume
    return f


TROUPE = {"elf_blade": elf_blade, "elf_archer": elf_archer, "elf_wizard": elf_wizard,
          "businessman": businessman, "armour_statue": armour_statue}
