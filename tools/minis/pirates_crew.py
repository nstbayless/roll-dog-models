"""Pirates, the rest of the crew (built on the shared kit in pirates.py): grounded golden-age sea robbers, a mixed
crew of many origins, ages and builds in faded, patched and mismatched slop clothing, each caught in a real moment.

  pirate_musket        a West African musketeer down on one knee, firing: the long musket in his shoulder, a gout
                       of smoke from the muzzle, powder horn and cartridge box; a kerchief tied over his head
  pirate_pistol        a fair, freckled young woman side-on in a duellist's stance, firing one pistol at arm's length
                       with its twin held up ready by her shoulder, both hung on a ribbon round her neck; tricorn
  pirate_sword         a slim Fujianese swordsman in a long fencing lunge with a heavy hanger, the off arm flung back;
                       shaved forehead and queue
  pirate_brute         the big burly boy: a huge, bald, bearded Caribbean sailor striding in with a capstan bar over
                       his shoulder and a boarding axe swinging in his other fist, grinning
  pirate_youngun       the yung 'un: a teenage powder monkey running bare-footed with a wooden cartridge case hugged
                       to her chest, a battered straw hat on the back of her head
  pirate_gunner        a Miskito gunner touching off a carriage gun: the linstock at arm's length on the touch-hole,
                       leaning away, face screwed up and a hand clapped over his ear
  pirate_surgeon       the ship's surgeon, a grizzled, balding old sawbones in a bloodied leather apron, sleeves
                       shoved up, checking the teeth of his bone saw, a rum bottle hanging from his other fist
  nurse                (adventurers) the earlier surgeon kept as her own model: a middle-aged Mediterranean woman
                       in a stained leather apron and spectacles, bone saw raised, heavy bag in her other hand
  pirate_boatswain     an old, very pale woman boatswain piping the hands to quarters, the call at her lips and a
                       knotted rope's end in her fist
  pirate_quartermaster a grey-bearded Gujarati quartermaster in a turban and a faded prize coat, tallying a prize in
                       an open ledger, a pistol held up idle by his shoulder
No peg legs, no parrots, no skulls, no glows. Read NOTES.md first."""
import numpy as np

from body import Figure, R, L, sgn, scale_joints
from scene import unit, shade, perp_frame
from characters2 import skirt, ribbon
from correspondents import torso_axes
from marines import rot, grip_on, aim_dir
from squad import place_hand, KNEEL, KNEEL_DROP
from quarterstaffs import stance
from linetroops import Gun, gframe, two_hands
from raiders import scar
from pirates import (materials, deck_base, rope_coil, bare_foot, slops, sash, short_jacket, jacket_sleeves, patch,
                     neckerchief, knit_cap, tricorn, queue, cutlass, flintlock, boarding_axe, hand_on_hip, vest_armholes, soft_eyes, _hf,
                     STEEL, STEEL_LT, IRON, PEWTER, WOOD, WOOD_DK, HEMP)

LEATHER, LEATHER_DK = "#6b4a2e", "#3f2b1c"
SMOKE, SMOKE_DK = "#bdb9b0", "#8f8b84"
EMBER = "#a8401c"
LINEN = "#d6cdb6"
PAGE = "#ddd3b8"
INK = "#3a3026"
Z = np.array([0, 0, 1.0])


# ---------------------------------------------------------------- body helpers
def crew(sc, C, legs, drop, seed, build="avg", female=False, feet="bare", angle=0.3, radius=10.5, kneel=False,
         lifted=None, **kw):
    """Deck base, a Figure on its legs, and feet: bare, or worn shoes over stockings. kneel: the right knee and
    shin rest on the deck (KNEEL), its toes tucked under. lifted: a side whose bare foot is off the deck."""
    materials(sc)
    sc.material("matte", *[v for k, v in C.items() if k not in ("SKIN", "HAIR", "BEARD", "EYE", "LIPS")
                           and not k.startswith("_")])
    sc.material("leather", LEATHER, LEATHER_DK)
    sc.material("matte", SMOKE, SMOKE_DK, EMBER, PAGE, INK)
    deck_base(sc, seed=seed, angle=angle, radius=radius)
    f = Figure(sc, C["SKIN"], build=build, female=female, drop=drop, eye=C.get("EYE", "#1e140e"), **kw)
    for side, (kn, an, ft) in zip((R, L), legs):
        f.leg(side, kn, an, foot=ft, grounded=False)
    for side in (R, L):
        if kneel and side == R:
            toes_tucked(f, R, C["SKIN"])
            continue
        if side == lifted:
            an = f.J["ankle" + side]
            bare_foot(f, side, C["SKIN"], floor=an[2] - 1.05)
            continue
        if feet == "bare":
            bare_foot(f, side, C["SKIN"])
        else:
            shoe(f, side, C.get("SHOE", LEATHER_DK), C.get("STOCKING"), C.get("BUCKLE", PEWTER))
    if kneel:  # the kneeling shin lies on the deck
        kn, an = f.J["kneeR"], f.J["ankleR"]
        sc.capsule(kn + (an - kn) * 0.1 - Z * 0.35, an - Z * 0.3, 0.7, 0.5, C["SKIN"], k=0.4, sharp=0.85)
    return f


def shoe(f, side, colour, stocking=None, buckle=PEWTER):
    """A worn square-toed shoe with a buckle on the instep, over a wool stocking up to the knee."""
    sc = f.sc
    kn, an = f.J["knee" + side], f.J["ankle" + side]
    if stocking:
        sc.capsule(kn + (an - kn) * 0.1, an, 0.82 * min(f.m, 1.18) + 0.08, 0.5 * min(f.m, 1.18) + 0.1, stocking,
                   sharp=0.9, k=0.2)
        lm = min(f.m, 1.18)
        sc.ellipsoid(kn + (an - kn) * 0.3 + [0, 0.25, 0], (0.68 * lm + 0.09, 0.7 * lm + 0.09, 1.6), stocking,
                     axes=perp_frame(unit(an - kn)), sharp=0.9, k=0.3)
    f.foot(side, colour, scale=1.05)
    fh = unit(f.J["foot" + side] - [0, 0, f.J["foot" + side][2]])
    q = sc.surface(an + fh * 0.75 + Z * 2.0, -Z, reach=4)
    if q is not None and buckle:
        sc.box(q - Z * 0.05, (0.36, 0.26, 0.1), 0.05, buckle, axes=(np.cross(fh, Z), fh), k=0.03, sharp=1.0)
        sc.box(q - fh * 0.35 + Z * 0.05, (0.5, 0.3, 0.12), 0.08, colour, axes=(np.cross(fh, Z), unit(fh + Z * 1.2)),
               k=0.08, sharp=1.0)  # tongue


def push_off_foot(f, side, skin):
    """A bare foot pushing off behind a running stride: heel high, the sole to the rear, the ball of the foot and
    the toes flat on the deck (the figure's footing)."""
    sc = f.sc
    an = f.J["ankle" + side]
    s = 1.12
    toe = np.array([an[0], an[1] - 1.15, 3.18])
    fd = unit(toe - an)
    sc.ellipsoid((an + toe) / 2, (0.6 * s, np.linalg.norm(toe - an) / 2 + 0.35, 0.48 * s), skin,
                 axes=((1, 0, 0), fd), k=0.3, sharp=0.85)
    sc.sphere(an + Z * 0.05 + unit(fd + Z * 2.5) * -0.2, 0.55 * s, skin, k=0.3, sharp=0.85)  # the raised heel
    sc.ellipsoid(toe + np.array([0, -0.45, 0.02]), (0.62, 0.75, 0.27), skin, k=0.2, sharp=0.85)  # toes splayed flat


def toes_tucked(f, side, skin):
    """The trailing foot of a kneel: heel up, sole to the rear, toes bent flat on the deck."""
    sc = f.sc
    an = f.J["ankle" + side]
    fd = unit((0, 0.35, -1))
    s = 1.12
    sc.ellipsoid(an + fd * 0.95, (0.6 * s, 0.5 * s, 1.2 * s), skin, axes=((1, 0, 0), unit((0, 1, 0.35))), k=0.3,
                 sharp=0.85)
    sc.ellipsoid(np.array([an[0], an[1] - 1.0, 3.25]), (0.62, 0.8, 0.3), skin, k=0.25, sharp=0.85)  # toes


def waistcoat(sc, f, colour, hem=17.0, gap=(0.04, 0.3), buttons=None, edge=None, flat=False):
    """A sleeveless waistcoat, buttoned: the short jacket's body, cut shorter, without a collar, and thick enough
    to stand clear of the shirt (a thin one let the shirt's paint bleed through in smears). flat: fill the waist
    out to the chest so a man's front runs straight down instead of curving in like a bust."""
    r = short_jacket(sc, f, colour, hem=hem, gap=gap, th=0.48, buttons=None, collar=False, edge=edge)
    if flat:
        ex, ez, fw = r
        sc.ellipsoid(f.t(0, -0.1, 19.7), (2.05 * f.w + 0.3, 1.85, 2.6), colour, k=0.6, sharp=0.95,
                     clip=(-ez, f.t(0, 0, hem + 0.3)), clipk=0.2)
    if buttons:
        front_buttons(sc, f, buttons, gap=gap, hem=hem)
    return r


def front_buttons(sc, f, colour, gap=(0.04, 0.3), hem=17.0, top=23.3, n=5, r=0.17):
    """Buttons down the left front edge, each probed onto the cloth and sampled finely so it paints as a clean
    round button, not a star-shaped smear."""
    ex, ez, fw = torso_axes(f, 21.0)
    with sc.dense(1.5), sc.detail(0.05):
        for z in np.linspace(top, hem + 0.8, n):
            x = gap[0] + (gap[1] - gap[0]) * (24.0 - z) / (24.0 - hem) + 0.36
            q = sc.surface(f.t(x, -6, z), -fw, reach=8)
            if q is not None:
                sc.sphere(q + fw * 0.02, r, colour, k=0.03, sharp=1.0)


def coat_skirts(sc, f, colour, z_top=17.0, hem=11.2, gap=(1.1, 2.4), flare=3.6, folds=7):
    """Long coat skirts from the waist to about the knee, open at the front and parting toward the hem."""
    ex, ez, fw = torso_axes(f, 17.0)
    a = (gap[0] - gap[1]) / (z_top - hem)
    for s in (-1, 1):
        n = unit(-ex * s + ez * a)
        skirt(sc, f, z_top, hem, 2.0 * f.w + 0.3, flare, colour, folds=folds, famp=0.22, shell=0.2, k=0.4,
              noise=(0.035, 5, 0), clip=(n, f.t(s * gap[0], 0, z_top)), clipk=0.08)


def sleeves(f, colour, to=0.95, rolled=None, thick=0.2):
    """Shirt sleeves on both arms; rolled: roll them up to this fraction of the forearm with a cuff roll."""
    for sd in (R, L):
        t = rolled if rolled else to
        f.sleeve(sd, colour, thick=thick, to=t, flare=0.05)
        if rolled:
            el, wr = f.J["elbow" + sd], f.J["wrist" + sd]
            e = el + (wr - el) * rolled
            f.sc.torus(e, wr - el, 0.6 * f.m ** 0.8 + thick - 0.02, 0.2, colour=shade(colour, 0.92), sharp=0.9, k=0.1)


def tuck(sh, ang, out=0.22):
    """A point on the sash's ellipse at angle ang (0 = the left side, pi/2 = the front), pushed `out` along its
    outward normal, and that normal."""
    cc, rx, ry, ex, ez, fw = sh
    p = cc + ex * np.cos(ang) * rx + fw * np.sin(ang) * ry
    n = unit(ex * np.cos(ang) / rx + fw * np.sin(ang) / ry)
    return p + n * out, n


def tucked_pistol(sc, f, sh, ang, wood=WOOD, iron=IRON, cap=PEWTER, s=1.4, lean=0.25):
    """A pistol thrust down through the sash at angle ang: the barrel probed onto the cloth so it lies under the
    wraps (never through the body), the lock and butt above the sash, the butt curving up and out."""
    cc, rx, ry, ex, ez, fw = sh
    p0, n = tuck(sh, ang, 0.0)
    side = unit(np.cross(ez, n))
    pts = []
    for dz in (1.0, -2.6):
        c = p0 + ez * dz + side * lean * dz
        q = sc.surface(c + n * 4, -n, reach=6)
        pts.append((q if q is not None else c) + n * 0.24)
    d = unit(pts[1] - pts[0])
    g = unit(-n * 0.55 - ez * 0.85)
    g = unit(g - d * np.dot(g, d))
    top = pts[0] - d * 0.2
    grip = top - g * 0.75 * s
    flintlock(sc, grip, g, d, s=s, wood=wood, iron=iron, cap=cap, hook=False)
    return grip


def cross_strap(sc, f, colour, x=1.0, r=0.24, to=None):
    """A strap over one shoulder (x = +1 left, -1 right) and across the chest and back to the other hip, every
    point probed onto the body. Returns the front points (top first)."""
    front, back = [], []
    for t in np.linspace(0, 1, 8):
        xx = x * (1.1 - 2.6 * t)
        zz = 24.6 - 7.0 * t
        for y, store in ((-1, front), (1, back)):
            c = f.t(xx * 0.6, 0.15, zz)
            p = f.t(xx * 0.6, y * 6.0, zz)
            dd = unit(p - c)
            q = sc.surface(c + dd * 6, -dd, reach=6.5)
            if q is not None:
                store.append(q + dd * r * 0.45)
    top = f.t(x * 1.35, 0.3, 25.0)
    q = sc.surface(top + Z * 4, -Z, reach=6)
    pts = back[::-1] + ([q + Z * r * 0.4] if q is not None else []) + front
    if len(pts) > 2:
        sc.chain(pts, [r] * len(pts), colour, k=0.08, sharp=0.95)
    return front


def powder_horn(sc, at, along, out, colour="#d8c8a0", tip=IRON, plug=WOOD_DK):
    """A cow-horn powder flask hanging at `at`: the wide plugged base, the horn curving to a capped spout."""
    along, out = unit(along), unit(out)
    pts = [at - along * 1.6, at - along * 0.4 + out * 0.15, at + along * 0.9 + out * 0.2, at + along * 1.9 - out * 0.1]
    sc.chain(pts[:2], [0.62, 0.55], colour, k=0.2, sharp=0.95, mat="satin")
    sc.chain(pts[1:], [0.55, 0.38, 0.2], shade(colour, 0.62), k=0.2, sharp=0.9, mat="satin")  # darkening to the tip
    sc.cylinder(pts[0] - along * 0.05, along, 0.6, 0.12, 0.05, plug, k=0.05)
    sc.capsule(pts[-1], pts[-1] + along * 0.4, 0.17, 0.14, tip, k=0.03, sharp=1.0)
    for t in (0.35, 0.65):
        q = pts[1] + (pts[2] - pts[1]) * t
        sc.torus(q, pts[2] - pts[1], 0.48 - 0.1 * t, 0.06, colour=shade(colour, 0.7), k=0.03)


def cartridge_box(sc, at, out, up, colour=LEATHER_DK, flap=LEATHER):
    """A leather cartridge box worn on the belt: a block with a deep flap."""
    out, up = unit(out), unit(up)
    x = unit(np.cross(up, out))
    sc.box(at, (1.05, 0.42, 0.65), 0.15, colour, axes=(x, out), k=0.08, sharp=1.0)
    sc.box(at + out * 0.38 + up * 0.15, (1.12, 0.09, 0.55), 0.08, flap, axes=(x, up), k=0.05, sharp=1.0)


def smoke(sc, tip, d, seed=0, n=5, r0=0.45, grow=0.22, step=0.75, colour=SMOKE):
    """A gout of powder smoke from tip along d: lumpy puffs that grow and drift up, each overlapping the last."""
    rng = np.random.default_rng(seed)
    d = unit(d)
    side = unit(np.cross(d, Z)) if abs(d[2]) < 0.95 else np.array([1.0, 0, 0])
    p = np.asarray(tip, float)
    r = r0
    for i in range(n):
        sc.sphere(p, r, colour if i % 2 else shade(colour, 0.93), k=0.3, sharp=0.8, noise=(0.07, 4, 0))
        p = p + d * step * (1 + 0.25 * i) + Z * 0.12 * i + side * rng.uniform(-0.25, 0.25)
        r += grow
    return p


# ---------------------------------------------------------------- head helpers
def head_wrap(sc, f, colour, tails=True, brow=0.12):
    """A kerchief tied tight over the head, knotted at the nape with two short ends. brow: the height of the
    folded front edge (raise it when the head is tipped down, so the edge stays on the forehead, clear of the
    brows and the nose)."""
    hp = f.hp
    hc, up, fwd, x = _hf(f)
    with sc.dense(1.3), sc.detail(0.12):
        rim = unit(up - fwd * 0.38)  # the edge plane: high across the brow, low at the nape
        sc.ellipsoid(hp(0, 0.22, 0.45), (1.62, 1.86, 1.75), colour, k=0.15, sharp=0.95, noise=(0.07, 4, 0),
                     clip=(-rim, hp(0, 0.1, brow)), clipk=0.1)
        sc.torus(hp(0, 0.1, brow), rim, 1.58, 0.12, Rv=1.84, u=x, colour=shade(colour, 0.9),
                 k=0.1, sharp=0.95)  # the folded edge across the brow
        k = hp(0.2, 1.85, -0.25)
        sc.ellipsoid(k, (0.42, 0.32, 0.36), colour, k=0.12, sharp=0.95)
        if tails:
            for o in (-0.35, 0.35):
                sc.chain([k, hp(0.2 + o, 2.25, -1.1), hp(0.2 + o * 1.4, 2.3, -1.8)], [0.22, 0.17, 0.12], colour,
                         k=0.1, sharp=0.95)


def turban(sc, f, colour, tail=None):
    """A wound turban: a dome and several crossing wraps over the brow, the loose end tucked at the side."""
    hp = f.hp
    hc, up, fwd, x = _hf(f)
    with sc.dense(1.3):
        sc.ellipsoid(hp(0, 0.25, 1.0), (1.72, 1.95, 1.3), colour, k=0.2, sharp=0.95, noise=(0.03, 6, 0),
                     clip=(-up, hp(0, 0, 0.35)), clipk=0.1)
        for i, (z, tl) in enumerate(((0.62, 0.22), (0.95, -0.25), (1.28, 0.2), (1.55, -0.15))):
            nrm = unit(up - fwd * 0.2 + x * tl)
            sc.torus(hp(0, 0.25, z), nrm, 1.72 - 0.13 * i, 0.32, Rv=1.94 - 0.13 * i, u=x,
                     colour=shade(colour, 0.95 if i % 2 else 1.0), k=0.15, sharp=0.95, noise=(0.03, 8, 0))
        if tail:
            sc.chain([hp(-1.6, 0.6, 0.9), hp(-1.95, 0.9, 0.1), hp(-1.9, 1.3, -0.9)], [0.35, 0.3, 0.22], tail,
                     k=0.15, sharp=0.95)


def straw_hat(sc, f, colour, band=None, R_=3.2, lift=0.0):
    """A battered wide straw hat: a low round crown, a band, and a broad brim with a ragged edge."""
    hc, up, fwd, x = _hf(f)
    def hp(a, b, c):
        return f.hp(a, b, c + lift)
    weave = (0.025, 12, 0)
    with sc.dense(1.2):
        sc.ellipsoid(hp(0, 0.15, 1.2), (1.55, 1.7, 1.05), colour, k=0.12, sharp=0.95, noise=weave,
                     clip=(-up, hp(0, 0, 0.6)), clipk=0.08)
        sc.ellipsoid(hp(0, 0.15, 0.62), (R_, R_ * 1.05, 0.15), colour, axes=(x, fwd), k=0.1, sharp=0.95,
                     noise=(0.04, 7, 0))
        sc.torus(hp(0, 0.15, 0.68), up, R_ - 0.05, 0.16, Rv=R_ * 1.05 - 0.05, u=x, colour=shade(colour, 0.88),
                 k=0.08, sharp=0.95, noise=(0.05, 9, 0))  # rolled, ragged edge
        if band:
            sc.torus(hp(0, 0.15, 0.85), up, 1.5, 0.18, Rv=1.65, u=x, colour=band, k=0.06, sharp=1.0)


def crown_hair(sc, f, colour):
    """Hair on the back of the crown only: the forehead and front of the scalp shaved (the Qing queue style)."""
    hp = f.hp
    hc, up, fwd, x = _hf(f)
    sc.material("satin", colour)
    with sc.detail(0.15):
        sc.ellipsoid(hp(0, 0.28, 0.4), (1.56, 1.8, 1.8), colour, sharp=0.97, k=0.15, noise=(0.05, 9, 1),
                     clip=(unit(fwd + up * 0.3), hp(0, -0.05, 0.9)), clip2=(-up, hp(0, 0, -0.9)), clipk=0.15)


def headband(sc, f, colour):
    hc, up, fwd, x = _hf(f)
    sc.torus(f.hp(0, 0.2, 0.5), unit(up - fwd * 0.2), 1.62, 0.2, Rv=1.88, u=x, colour=colour, k=0.08, sharp=1.0)
    sc.chain([f.hp(0.4, 2.05, 0.85), f.hp(0.6, 2.4, -0.1), f.hp(0.75, 2.45, -1.1)], [0.18, 0.15, 0.12], colour,
             k=0.08, sharp=1.0)


def spectacles(sc, f, rim=IRON):
    """Round iron-rimmed spectacles over the eyes, the arms back to the ears."""
    hp = f.hp
    hc, up, fwd, x = _hf(f)
    with sc.dense(1.6):
        for s in (-1, 1):
            c = hp(s * 0.55, -1.95, 0.02)
            sc.torus(c, fwd, 0.4, 0.09, colour=rim, k=0.02, sharp=1.0)
            sc.capsule(c + x * s * 0.4, hp(s * 1.42, -0.9, 0.12), 0.09, None, rim, k=0.02, sharp=1.0)
            sc.capsule(hp(s * 1.42, -0.9, 0.12), hp(s * 1.5, 0.1, -0.05), 0.09, None, rim, k=0.03, sharp=1.0)
        sc.capsule(hp(-0.16, -1.98, 0.1), hp(0.16, -1.98, 0.1), 0.09, None, rim, k=0.02, sharp=1.0)


def pigtails(f, colour, below=0.62, length=2.9, tie="#5a2a26"):
    """Hair under a hat: the scalp cut off flat below the hat's crown (Figure.hair's cap reached up through the
    brim), and two plaited pigtails from behind the ears down onto the shoulders, tied at the ends."""
    sc, hp = f.sc, f.hp
    hc, up, fwd, x = _hf(f)
    strands = (0.06, 9.0, 1)
    sc.material("satin", colour)
    with sc.detail(0.15):
        n = unit(f.hp(0, -0.75, -0.66) - hc)
        sc.ellipsoid(hp(0, 0.28, 0.4), (1.58, 1.82, 1.82), colour, sharp=0.97, k=0.15, noise=strands,
                     clip=(n, hp(0, -0.6, 0.55)), clip2=(up, hp(0, 0, below)), clipk=0.15)
        for s in (-1, 1):
            # short and splaying out to the sides, clear of the back and the collar (laid on the cloth, a
            # longer plait's paint interleaved with the waistcoat's)
            pts = [hp(s * 1.3, 0.75, -0.45), hp(s * 1.75, 0.8, -1.3), hp(s * 2.2, 0.6, -2.2),
                   hp(s * 2.5, 0.4, -0.6 - length)]
            for i in range(len(pts) - 1):
                for t in np.linspace(0, 1, 4, endpoint=False):
                    sc.sphere(pts[i] + (pts[i + 1] - pts[i]) * t, 0.36 - 0.04 * i, colour, k=0.12, sharp=0.97)
            sc.torus(pts[-1] + up * 0.1, up, 0.22, 0.09, colour=tie, k=0.03, sharp=1.0)
            sc.sphere(pts[-1] - up * 0.3, 0.2, colour, k=0.1, sharp=0.97)  # the brush below the tie


def mouth_open(sc, f, w=0.38, h=0.26, inside="#3a1418"):
    hc, up, fwd, x = _hf(f)
    with sc.dense(2.0):
        sc.ellipsoid(f.hp(0, -1.68, -1.05), (w, 0.3, h), None, axes=(x, fwd), op="s", k=0.05)
        sc.ellipsoid(f.hp(0, -1.34, -1.05), (w * 0.9, 0.22, h * 0.85), inside, axes=(x, fwd), k=0.04)


def grin(sc, f, teeth="#e2dccb"):
    """A broad, closed-lipped-to-toothy grin: cheeks pushed up, the mouth open in a wide flat crescent."""
    hc, up, fwd, x = _hf(f)
    with sc.dense(2.0):
        for s in (-1, 1):
            sc.sphere(f.hp(s * 0.7, -1.25, -0.6), 0.3, f.skin, k=0.25, sharp=0.8)
        sc.ellipsoid(f.hp(0, -1.7, -1.02), (0.46, 0.3, 0.14), None, axes=(x, fwd), op="s", k=0.04)
        sc.ellipsoid(f.hp(0, -1.4, -0.98), (0.42, 0.22, 0.07), teeth, axes=(x, fwd), k=0.02, sharp=1.0)


def freckles(sc, f, colour, seed=0, n=14):
    rng = np.random.default_rng(seed)
    hc, up, fwd, x = _hf(f)
    with sc.detail(0.06):
        for _ in range(n):
            s = rng.choice((-1, 1))
            p = f.hp(s * rng.uniform(0.25, 0.95), -3.0, rng.uniform(-0.6, -0.15))
            q = sc.surface(p, -fwd, reach=3.5)
            if q is not None:
                sc.point(q, colour, 1.0)


def stubble(sc, f, colour):
    """A painted shadow of stubble over the jaw and upper lip."""
    hc, up, fwd, x = _hf(f)
    with sc.detail(0.08):
        for xx in np.linspace(-1.0, 1.0, 11):
            for zz in np.linspace(-1.75, -1.15, 4):
                if abs(xx) < 0.45 and zz > -1.25:
                    continue
                q = sc.surface(f.hp(xx, -3.0, zz), unit(hc - f.hp(xx * 0.6, -1, zz * 0.6)), reach=3.5)
                if q is not None:
                    sc.point(q, colour, 0.8)


# ---------------------------------------------------------------- props
MUSKET_S = 1.3


def _musket(sc, P0, d, u, wood=WOOD, iron=IRON, cap=PEWTER, sling=LEATHER):
    """A long sea-service musket: a heavy wooden stock with a pewter-capped butt, an iron lock with a cock and pan,
    the long barrel pinned into a full-length fore-stock, a ramrod under it and a leather sling."""
    d, u, v = gframe(d, u)
    ax = (v, d)
    g = unit(u - d * 0.25)
    sc.capsule(P0 - u * 0.3, P0 - g * 1.0, 0.24, 0.22, wood, k=0.06)                               # wrist
    sc.capsule(P0 - u * 0.38 + d * 0.1, P0 - d * 1.6 - u * 0.78, 0.26, 0.32, wood, k=0.08)
    sc.box(P0 - d * 2.65 - u * 0.86, (0.3, 1.1, 0.58), 0.16, wood, axes=ax, k=0.15)                 # butt
    sc.box(P0 - d * 3.72 - u * 0.88, (0.33, 0.07, 0.62), 0.04, cap, axes=ax, k=0.03, sharp=1.0)     # butt plate
    sc.capsule(P0 + d * 0.15 - u * 0.24, P0 + d * 7.4 - u * 0.2, 0.3, 0.24, wood, k=0.08)            # fore-stock
    sc.capsule(P0 - d * 0.2, P0 + d * 8.9, 0.17, 0.16, iron, k=0.03, sharp=1.0)                    # barrel
    sc.cylinder(P0 + d * 8.85, d, 0.21, 0.08, 0.03, iron, k=0.02)                                   # muzzle
    sc.cylinder(P0 + d * 8.95, d, 0.09, 0.2, 0.0, None, op="s", k=0.02)                             # the bore
    sc.capsule(P0 + d * 1.2 - u * 0.52, P0 + d * 8.6 - u * 0.4, 0.08, None, WOOD_DK, k=0.03)        # ramrod
    for t in (3.4, 5.6, 7.3):
        sc.torus(P0 + d * t - u * 0.12, d, 0.31, 0.06, colour=iron, k=0.02, sharp=1.0)            # barrel bands
    sc.box(P0 + d * 0.45 + v * 0.27, (0.06, 0.55, 0.26), 0.04, iron, axes=ax, k=0.02, sharp=1.0)   # lock plate
    sc.chain([P0 + d * 0.05 + v * 0.33 - u * 0.05, P0 - d * 0.1 + v * 0.33 + u * 0.4,
              P0 + d * 0.12 + v * 0.33 + u * 0.55], [0.09, 0.08, 0.1], iron, k=0.02)               # cock
    sc.box(P0 + d * 0.72 + v * 0.3 + u * 0.28, (0.06, 0.1, 0.24), 0.03, iron, axes=ax, k=0.02)      # frizzen
    sc.torus(P0 + d * 0.25 - u * 0.62, v, 0.28, 0.07, colour=iron, k=0.02, sharp=1.0)              # trigger guard
    if sling:
        sc.chain([P0 - d * 2.8 - u * 1.45, P0 + d * 1.6 - u * 0.9, P0 + d * 5.2 - u * 0.52],
                 [0.08, 0.08, 0.08], sling, k=0.03)
        sc.torus(P0 + d * 5.2 - u * 0.4, v, 0.18, 0.06, colour=iron, k=0.02)


MUSKET = Gun(_musket, MUSKET_S, butt=(-3.72, -0.88), fore=3.0, bolt=(0.0, 0.5, 0.33), muzzle=(9.0, 0.0), girth=0.18)


def pistol_in_hand(f, side, G, d, up=Z, pole=None, s=1.45, **kw):
    """A flintlock in the fist: the hand closed round the butt (fingers along the barrel, palm toward the grip),
    the barrel along d. Returns the muzzle."""
    d = unit(d)
    u = unit(np.asarray(up, float) - d * np.dot(up, d))
    g = unit(u - d * 0.3)
    palm = np.cross(g, d) if side == R else np.cross(d, g)
    place_hand(f, side, G, d, palm, "grip", pole=pole)
    gp = f.J["grip" + side]
    kw.setdefault("cap", IRON)
    mz = flintlock(f.sc, gp, g, d, s=s, hook=False, **kw)
    return mz, gp - (g * 0.72 + d * 0.32) * s


def ledger(sc, c, n, along, w=1.7, h=2.4, cover=LEATHER_DK, page=PAGE, ink=INK, open_=0.25):
    """An open ledger: two covers in a shallow V about the spine (running along `along`), the pages on top, a few
    ruled lines of figures."""
    n, along = unit(n), unit(along)
    x = unit(np.cross(along, n))
    for s in (-1, 1):
        o = unit(x * s + n * open_)
        nn = unit(np.cross(along, o) * -s)
        sc.box(c + o * w * 0.5, (w * 0.5, h * 0.5, 0.08), 0.04, cover, axes=(o, along), k=0.03, sharp=1.0)
        pc = c + o * w * 0.48 + nn * 0.17
        sc.box(pc, (w * 0.46, h * 0.47, 0.1), 0.04, page, axes=(o, along), k=0.03, sharp=1.0)
        with sc.detail(0.06):
            for i in range(5):
                q = pc + nn * 0.11 + along * (h * 0.32 - i * 0.3)
                for t in np.linspace(-0.3, 0.3, 4):
                    sc.point(q + o * w * t, ink, 1.0)
    sc.capsule(c - along * h * 0.5, c + along * h * 0.5, 0.12, None, cover, k=0.03)  # spine


def bone_saw(sc, g, h, b, steel=STEEL, frame=IRON, handle=WOOD_DK):
    """A surgeon's bow saw in the fist at g: a turned wooden handle along h, a straight toothed blade running out
    along b from the bottom of the handle, and an iron bow from the top of the handle to the blade's end."""
    h, b = unit(h), unit(b - unit(h) * np.dot(b, unit(h)))
    n = np.cross(h, b)
    sc.capsule(g - h * 0.75, g + h * 0.7, 0.25, 0.22, handle, k=0.04, noise=(0.02, 10, 2))
    sc.sphere(g - h * 0.85, 0.28, handle, k=0.04)
    a = g + h * 0.75
    e = g + h * 0.85 + b * 4.4
    sc.chain([a, a + b * 0.6 + h * 0.5, a + b * 2.4 + h * 0.75, e + h * 0.35, e - h * 0.35], [0.13] * 5, frame,
             k=0.04, sharp=1.0, mat="metal")
    bl0, bl1 = g + h * 0.2 + b * 0.1, e - h * 0.45
    dd = unit(bl1 - bl0)
    nb = unit(np.cross(dd, n))
    sc.box((bl0 + bl1) / 2, (np.linalg.norm(bl1 - bl0) / 2, 0.32, 0.1), 0.04, steel, axes=(dd, nb), k=0.03,
           sharp=1.0, mat="metal")
    for t in np.linspace(0.08, 0.95, 12):  # teeth on the lower edge
        p = bl0 + (bl1 - bl0) * t - nb * 0.32
        sc.capsule(p, p - nb * 0.16 + dd * 0.08, 0.06, 0.03, steel, k=0.01, mat="metal")


def doctor_bag(sc, g, axis, colour=LEATHER_DK, trim=LEATHER, brass=PEWTER):
    """A heavy leather bag hanging from the fist at g by its two handles (gripped along `axis`)."""
    axis = unit(axis - Z * np.dot(axis, Z))
    y = unit(np.cross(Z, axis))
    sc.capsule(g - axis * 0.6, g + axis * 0.6, 0.17, None, trim, k=0.03)
    for s in (-1, 1):
        sc.chain([g + axis * s * 0.55, g + axis * s * 0.95 - Z * 0.6, g + axis * s * 1.1 - Z * 1.3],
                 [0.14, 0.14, 0.14], trim, k=0.04)
    c = g - Z * 2.7
    sc.box(c, (1.8, 1.0, 1.3), 0.45, colour, axes=(axis, y), k=0.1, sharp=0.95, noise=(0.03, 5, 0))
    sc.capsule(c + Z * 1.2 - axis * 1.75, c + Z * 1.2 + axis * 1.75, 0.22, None, trim, k=0.05)  # frame top
    sc.box(c + y * -1.02 + Z * 0.6, (0.22, 0.06, 0.25), 0.04, brass, axes=(axis, y), k=0.02, sharp=1.0)  # clasp
    for s in (-1, 1):
        sc.box(c + axis * s * 1.0 - y * 1.0, (0.12, 0.05, 1.25), 0.03, trim, axes=(axis, y), k=0.02)  # straps


def capstan_bar(sc, a, b, colour=WOOD, band=IRON):
    """A capstan bar: a heavy squared ash bar tapering to its outer end, iron-shod at the inner end."""
    d = unit(b - a)
    x = unit(np.cross(d, Z)) if abs(d[2]) < 0.95 else np.array([1.0, 0, 0])
    y = np.cross(d, x)
    Ln = np.linalg.norm(b - a)
    n = 6
    for i in range(n):
        t0, t1 = i / n, (i + 1) / n
        r = 0.6 - 0.22 * (t0 + t1) / 2
        sc.box(a + (b - a) * (t0 + t1) / 2, (r, Ln / n / 2 + 0.05, r), 0.18, colour, axes=(x, d), k=0.15,
               noise=(0.02, 8, 1))
    sc.box(a + d * 0.5, (0.66, 0.5, 0.66), 0.12, band, axes=(x, d), k=0.04, sharp=1.0)


def cartridge_case(sc, c, axis, colour=WOOD, band=IRON, lid=WOOD_DK, r=1.15, half=1.45):
    """A wooden cartridge case (a salt box) for carrying powder from the magazine: a stave tub, banded, lidded."""
    axis = unit(axis)
    sc.cylinder(c, axis, r, half, 0.2, colour, k=0.1, noise=(0.015, 10, 1))
    for t in (-0.7, 0.62):
        sc.torus(c + axis * t * half, axis, r + 0.03, 0.12, colour=band, k=0.03, sharp=1.0)
    sc.cylinder(c + axis * (half + 0.05), axis, r + 0.05, 0.16, 0.08, lid, k=0.05)
    sc.capsule(c + axis * (half + 0.27) - np.cross(axis, (1, 0, 0)) * 0.5,
               c + axis * (half + 0.27) + np.cross(axis, (1, 0, 0)) * 0.5, 0.15, None, band, k=0.03)


def carriage_gun(sc, at=(5.0, 0.0), z_axis=7.6, iron="#3c3a37", wood="#5e4630", wood_dk="#46331f", s=1.0,
                 length=7.2, girth=1.0):
    """A ship's carriage gun on its truck carriage, pointing -Y, drawn s times bigger about the deck under it:
    stepped cheeks, axletrees, four wooden trucks, the iron barrel with its reinforces, trunnions in the cheeks,
    cascabel at the breech and the quoin under it. Returns the touch-hole point."""
    pv = np.array([at[0], at[1], 3.0])
    with sc.scaled(s, pivot=pv):
        th = _carriage_gun(sc, at, z_axis, iron, wood, wood_dk, length, girth)
    return pv + (th - pv) * s


def _carriage_gun(sc, at, z_axis, iron, wood, wood_dk, length, girth):
    cx, cy = at
    with sc.tag("cannon"):
        for s in (-1, 1):  # cheeks: two steps, taller at the front
            x = cx + s * 1.25
            sc.box((x, cy - 1.2, 5.4), (0.36, 2.0, 1.85), 0.12, wood, k=0.05, sharp=1.0, noise=(0.015, 6, 1))
            sc.box((x, cy + 2.2, 4.7), (0.36, 1.5, 1.15), 0.12, wood, k=0.05, sharp=1.0, noise=(0.015, 6, 1))
            sc.box((x, cy - 0.9, 6.95), (0.3, 0.55, 0.15), 0.05, iron, k=0.03, sharp=1.0)  # cap square
        for y_, r in ((cy - 2.2, 1.15), (cy + 2.9, 1.0)):
            sc.box((cx, y_, 3.0 + r), (2.0, 0.45, 0.4), 0.1, wood_dk, k=0.05, sharp=1.0)  # axletree
            for s in (-1, 1):
                sc.cylinder((cx + s * 1.95, y_, 3.0 + r - 0.05), (1, 0, 0), r, 0.32, 0.12, wood_dk, k=0.05,
                            noise=(0.015, 8, 0))
                sc.cylinder((cx + s * 2.3, y_, 3.0 + r - 0.05), (1, 0, 0), 0.22, 0.08, 0.03, iron, k=0.02)
        sc.box((cx, cy + 0.6, 4.1), (1.05, 3.2, 0.22), 0.08, wood_dk, k=0.05)  # the bed
        sc.box((cx, cy + 2.6, 5.4), (0.75, 1.1, 1.0), 0.1, wood, axes=((1, 0, 0), unit((0, 1, -0.22))), k=0.05,
               clip=((0, 0, 1), (cx, cy + 2.6, 6.6)))  # quoin, from the bed up under the breech
        b0, b1 = np.array([cx, cy + 3.4, z_axis]), np.array([cx, cy - length, z_axis + 0.1])
        dd = unit(b1 - b0)
        G = girth
        sc.capsule(b0, b1, 1.1 * G, 0.78 * G, iron, k=0.1, sharp=1.0, mat="metal")
        for t, r in ((0.02, 1.22), (0.38, 1.08), (0.62, 0.97), (0.98, 0.97)):
            sc.torus(b0 + (b1 - b0) * t, dd, (r - 0.1) * G, 0.14, colour=iron, k=0.05)
        sc.cylinder(b1 + dd * 0.05, dd, 0.98 * G, 0.25, 0.1, iron, k=0.06)  # muzzle swell
        sc.cylinder(b1 + dd * 0.2, dd, 0.48 * G, 0.8, 0.0, None, op="s", k=0.05)  # bore
        sc.capsule(b0 - dd * 0.4, b0 - dd * 1.1, 0.4 * G, None, iron, k=0.1)
        sc.sphere(b0 - dd * 1.25, 0.48 * G, iron, k=0.05)  # cascabel
        sc.cylinder(np.array([cx, cy - 0.9, z_axis - 0.1]), (1, 0, 0), 0.38, 1.45, 0.08, iron, k=0.05)  # trunnions
        th = np.array([cx, cy + 2.5, z_axis + 1.12 * G])
        sc.sphere(th, 0.2, None, op="s", k=0.03)  # the touch-hole
        for p in ((cx - 2.9, cy + 4.4), (cx - 2.1, cy + 4.9), (cx - 2.55, cy + 5.6)):  # round shot by the trucks
            sc.sphere((p[0], p[1], 3.65), 0.68, iron, k=0.05, sharp=1.0)
    return th


# ================================================================ the crew
# ---------------------------------------------------------------- pirate_musket
MK = dict(SKIN="#3b251a", HAIR="#141010", BEARD="#16110e", EYE="#140c08", SHIRT="#c4b99f", SLOPS="#6e6a5c",
          VEST="#7c3a2a", VEST_PATCH="#5a5040", WRAP="#3d4c66", BELT=LEATHER_DK, HORN="#c8ae80", KERCHIEF="#a8863e")


def pirate_musket(sc):
    """Down on one knee on the deck and firing: the long musket laid on target with its butt in his shoulder and
    his cheek on the stock, a gout of smoke from the muzzle. A West African sailor with a short beard, a faded
    rust waistcoat over a linen shirt with the sleeves rolled, grey canvas slops, a powder horn on a cord across
    his chest and a cartridge box on his belt; a yellow kerchief tied tight over his head; bare feet."""
    C = MK
    f = crew(sc, C, KNEEL, KNEEL_DROP, seed=21, angle=-0.4, kneel=True, lean=0.22, twist=0.45, head_tilt=0.18,
             head_turn=0.04, nose=1.15)
    slops(sc, f, C["SLOPS"])
    # under a closed waistcoat the body and shirt are built in the vest's colour: the shirt shows only at
    # the sleeves, and nothing of it can bleed through the vest at the chest, shoulders or armholes
    f.torso(colour=C["VEST"])
    f.shirt(C["VEST"], thick=0.2, noise=(0.03, 4, 0))
    waistcoat(sc, f, C["VEST"], buttons=WOOD_DK, flat=True)
    belt_c = f.belt(17.3, C["BELT"], PEWTER, rw=2.35, ry=1.85)
    P0, d, u = MUSKET.shoulder(f, aim_dir(f.twist, 0.03))
    two_hands(f, MUSKET, P0, d, u, poleR=(-1, 0.5, -0.4), poleL=(0.6, -0.2, -1))
    sleeves(f, C["SHIRT"], rolled=0.3, thick=0.2)
    vest_armholes(sc, f, C["VEST"])
    MUSKET(sc, P0, d, u)
    smoke(sc, MUSKET.tip(P0, d, u), d, seed=3, n=6, r0=0.5, grow=0.2)
    cross_strap(sc, f, C["BELT"], x=-1.0, r=0.16)  # the horn's cord: right shoulder to left hip
    ex, ez, fw = torso_axes(f, 17.5)
    horn_at = f.t(2.3, 0.5, 16.0)
    q = sc.surface(horn_at + ex * 4, -ex, reach=5)
    powder_horn(sc, (q if q is not None else horn_at) + ex * 0.5, unit(fw * 0.55 - ez * 0.85), ex, colour=C["HORN"])
    qb = sc.surface(f.t(-1.25, -5, 16.9), -fw, reach=6)
    cartridge_box(sc, (qb if qb is not None else f.t(-1.25, -1.8, 16.9)) + fw * 0.45, fw, ez)
    patch(sc, f.t(1.3, -1, 20.5), fw, (0.5, 0.45), C["VEST_PATCH"])
    kn, hip = f.J["kneeL"], f.J["hipL"]
    patch(sc, hip + (kn - hip) * 0.6, unit(fw + ex * 0.4), (0.55, 0.5), shade(C["SLOPS"], 0.8), up=unit(hip - kn))
    f.head()
    soft_eyes(sc, f)
    f.brows(C["HAIR"], 1.0)
    f.beard("short", C["BEARD"])
    head_wrap(sc, f, C["WRAP"], brow=0.5)
    neckerchief(sc, f, C["KERCHIEF"], knot=False)
    return f


# ---------------------------------------------------------------- pirate_pistol
PS = dict(SKIN="#ecc6aa", HAIR="#a2441e", EYE="#3d5a4a", SHIRT="#958d7b", SLOPS="#2c3746", VEST="#3c4027",
          HAT="#2e2a28", SASH="#5a2430", RIBBON="#8a2a26", STOCKING="#9a927f", SHOE=LEATHER_DK, FRECKLE="#b97a5a")


def pirate_pistol(sc):
    """Side-on in a duellist's stance, right foot leading, firing a flintlock at full stretch (smoke from the
    muzzle); its twin held up cocked by her left shoulder. Both hang from one red silk ribbon round her neck. A
    fair, freckled young woman with a long ginger braid under a battered tricorn, a faded olive waistcoat over a
    linen shirt, navy slops, a wine sash, stockings and buckled shoes."""
    C = PS
    legs = stance(0.7, 1.0, (((-4.0, -0.4, 4.1), (-1, -0.3, 0.2), (-0.95, -0.3, 0)),
                             ((2.4, 0.8, 4.1), (0.3, -1, 0.0), (0.25, -1, 0))), female=True)
    f = crew(sc, C, legs, 0.7, seed=22, build="slim", female=True, feet="shoes", angle=0.9, lean=0.0, twist=-0.3,
             head_turn=-1.1, head_tilt=0.04, nose=0.95)
    slops(sc, f, C["SLOPS"], flare=0.3)
    # under a closed waistcoat the body and shirt are built in the vest's colour: the shirt shows only at
    # the sleeves, and nothing of it can bleed through the vest at the chest, shoulders or armholes
    f.torso(colour=C["VEST"])
    f.shirt(C["VEST"], thick=0.2, noise=(0.03, 4, 0))
    waistcoat(sc, f, C["VEST"], hem=16.4, buttons=WOOD_DK)
    sh = sash(sc, f, C["SASH"], z=17.5, side=L, back=0.7, tails=(3.0, 2.4))
    # the firing arm at full stretch out to her right, side-on like a duellist
    d = unit((-1, -0.14, 0.04))
    G = f.J["shoulderR"] + d * 6.3 + np.array([0, 0, -0.3])
    mz, buttR = pistol_in_hand(f, R, G, d, pole=(0, 0.5, -1))
    smoke(sc, mz + d * 0.2, d, seed=5, n=4, r0=0.42, grow=0.18, step=0.65)
    # the second pistol held up in front of the left shoulder, muzzle to the sky
    ex, ez, fw = torso_axes(f, 22.0)
    dL = unit(ez * 1.0 + fw * 0.2)
    GL = f.J["shoulderL"] + fw * 2.3 - ex * 0.3 - ez * 0.5
    _, buttL = pistol_in_hand(f, L, GL, dL, up=unit(-fw), pole=(1, 0.2, -1))
    sleeves(f, C["SHIRT"], to=0.92, thick=0.2)
    vest_armholes(sc, f, C["VEST"])
    # the ribbon: round the neck, one end out to each pistol's butt cap
    # tied round the neck column itself, well above the collar: laid over the shoulders it ran along the cloth
    # at a grazing angle and smeared red across them. A ring round the neck capsule's own axis (Figure.torso's
    # neck: J["neck"] to hp(0, 0.25, -1.35), radius about 0.65) crosses the skin squarely.
    n0, n1 = f.J["neck"], f.hp(0, 0.25, -1.35)
    na = unit(n1 - n0)
    nc = n0 + (n1 - n0) * 0.68
    u_ = unit(fw - na * np.dot(fw, na))
    v_ = np.cross(na, u_)
    loop = [nc + (u_ * np.sin(t) + v_ * np.cos(t)) * 0.72 for t in np.linspace(0, 2 * np.pi, 17)]
    sc.chain(loop, [0.13] * len(loop), C["RIBBON"], k=0.04, sharp=1.0)
    sc.ellipsoid(nc + u_ * 0.78, (0.24, 0.15, 0.17), C["RIBBON"], axes=(v_, u_), k=0.03, sharp=1.0)  # the knot
    front = nc + u_ * 0.8
    for bt, s_, sag in ((buttR, -1, 1.2), (buttL, 1, 0.4)):
        a = front + ex * s_ * 0.15 + u_ * 0.05
        mid = (a + bt) / 2 - ez * sag + fw * 0.4
        sc.chain([a, mid, bt], [0.13, 0.12, 0.13], C["RIBBON"], k=0.05, sharp=1.0)
    patch(sc, f.t(-1.0, -1, 21.3), fw, (0.4, 0.42), shade(C["VEST"], 0.75))
    f.head()
    soft_eyes(sc, f)
    f.brows(shade(C["HAIR"], 0.8), 0.8)
    pigtails(f, C["HAIR"])
    tricorn(sc, f, C["HAT"], cock=0.25)
    return f


# ---------------------------------------------------------------- pirate_sword
SW = dict(SKIN="#cf9f76", HAIR="#14110f", BEARD="#1a1512", EYE="#1a120c", SHIRT="#bdb6a2", JACKET="#2c3a52",
          TROUSERS="#9a8a66", SASH="#5d6a44", CUFF="#22304a")


def pirate_sword(sc):
    """A long fencing lunge: right foot stamped far forward, back leg straight, a heavy hanger driven out at full
    stretch, the left arm flung back and up for balance. A slim Fujianese seaman with a shaved forehead and a long
    queue, a thin moustache, a faded indigo jacket, loose knee breeches, a green sash and bare feet."""
    C = SW
    legs = stance(2.6, 0.88, (((-6.5, -0.6, 4.1), (-1, -0.15, 0.3), (-1, -0.1, 0)),
                              ((5.5, 0.9, 4.1), (0.3, -1, -0.1), (0.2, -1, 0))))
    f = crew(sc, C, legs, 2.6, seed=23, build="slim", angle=0.0, lean=0.05, twist=-0.25, head_turn=-1.15,
             head_tilt=0.05, nose=0.9)
    slops(sc, f, C["TROUSERS"], flare=0.35, to=0.3)
    f.torso(colour=C["SHIRT"])
    f.shirt(C["SHIRT"], thick=0.2, noise=(0.03, 4, 0))
    short_jacket(sc, f, C["JACKET"], hem=16.8, gap=(0.5, 1.0), th=0.46, buttons=None, collar=False)
    sh = sash(sc, f, C["SASH"], z=17.5, side=L, back=0.6, tails=(2.8, 2.2))
    h = unit((-1, -0.08, 0.1))
    G = f.J["shoulderR"] + unit((-1, -0.12, -0.05)) * 6.1
    grip_on(f, R, G, h, (0, 0.1, -1), pole=(0, 0.5, -1))
    ex, ez, fw = torso_axes(f, 22.0)
    GL = f.J["shoulderL"] + np.array([3.0, 1.5, 1.3])
    place_hand(f, L, GL, unit((0.8, 0.4, 0.3)), unit((0, 0.2, -1)), "relaxed", pole=(0.5, 0.5, -1))
    jacket_sleeves(f, C["JACKET"], shirt=C["SHIRT"], cuff=C["CUFF"])
    cutlass(sc, f.J["gripR"], h, (0, 0.1, -1), L=7.0, W=0.62)
    # the scabbard tucked under the sash at the left hip, angled back
    p, n = tuck(sh, 0.35, 0.28)
    a, b = p + ez * 0.9 - fw * 0.5, p - ez * 2.2 - fw * 3.6
    sc.capsule(a, b, 0.32, 0.22, LEATHER_DK, k=0.06)
    sc.capsule(b, b + unit(b - a) * 0.3, 0.24, None, IRON, k=0.03)
    patch(sc, f.t(1.4, -1, 20.0), fw, (0.45, 0.4), shade(C["JACKET"], 1.25))
    f.head()
    soft_eyes(sc, f)
    f.brows(C["HAIR"], 0.8)
    crown_hair(sc, f, C["HAIR"])
    f.beard("moustache", C["BEARD"])
    queue(sc, f, C["HAIR"], length=5.0, tie=C["SASH"])
    mouth_open(sc, f, w=0.28, h=0.18)
    return f


# ---------------------------------------------------------------- pirate_brute
BR = dict(SKIN="#55301f", BEARD="#18120e", EYE="#160d08", VEST="#30393a", SLOPS="#8a826c", SASH="#a8823a",
          SCAR="#6a4232")
BRUTE_S = 1.16


def open_vest_body(f, skin, vest, gap, hem, top=24.0, belly=((0, -0.4, 18.6), (2.0, 1.45, 1.9))):
    """The bare torso under an open waistcoat, for a heavy, bare-chested build. The skin forms (pecs, lats,
    trapezius, belly) bulge past the vest's shell in places, and wherever they poke through or sit within a
    sample of its surface their skin paint smeared over the leather. So the torso is built in the vest's colour
    and the skin is only laid in the open front between the two panel planes (the same planes short_jacket cuts
    its panels with), plus the neck. Whatever pokes through now matches the vest."""
    sc, w, m = f.sc, f.w, f.m
    f.torso(colour=vest, chest=True)
    ex, ez, fw = torso_axes(f, 21.0)
    g0, g1 = gap
    a = (g0 - g1) / (top - hem)
    cl = [(unit(ex * s - ez * a), f.t(s * (g0 + 0.1), 0, top)) for s in (-1, 1)]  # normals point out of the gap
    kw = dict(clip=cl[0], clip2=cl[1], clipk=0.08)
    sc.ellipsoid(f.t(*belly[0]), belly[1], vest, k=0.9, sharp=0.8)
    e = 0.07  # the skin copies stand just proud of the vest-coloured forms so they win the paint cleanly
    sc.ellipsoid(f.t(*belly[0]), np.add(belly[1], e), skin, k=0.9, sharp=0.8, **kw)
    sc.ellipsoid(f.t(0, 0.05, 19.4), (1.75 * w + e, 1.3 + e, 2.0 + e), skin, sharp=0.8, k=0.8, **kw)
    sc.ellipsoid(f.J["chest"], (2.4 * w + e, 1.55 * min(m, 1.12) + e, 2.1 + e), skin, sharp=0.8, k=0.8, **kw)
    for s in (-1, 1):
        a_ = s * 0.42
        sc.ellipsoid(f.t(s * 0.95 * w, -0.95, 22.75), (1.02 * w + e, 0.5 + e, 0.78 + e), skin,
                     axes=((np.cos(a_), np.sin(a_), 0), (-np.sin(a_), np.cos(a_), 0)), sharp=0.8, k=0.45, **kw)
        for z in (20.9, 19.9, 18.9):
            sc.ellipsoid(f.t(s * 0.48, -1.2, z), (0.42 + e, 0.25 + e, 0.4 + e), skin, sharp=0.8, k=0.25, **kw)
    nm = 0.72 * 1.25
    sc.capsule(f.J["neck"], f.hp(0, 0.25, -1.35), nm, nm * 0.92, skin, sharp=0.8, k=0.45)


def pirate_brute(sc):
    """The big burly boy: a huge sailor striding in to the fight with a capstan bar over his right shoulder and a
    boarding axe swinging low in his left fist, grinning. Bald, a full black beard and an old scar across his
    scalp, bare-armed in an open leather waistcoat, a teal sash round a big belly, wide canvas slops, bare feet."""
    C = BR
    materials(sc)
    sc.material("matte", C["SLOPS"], C["SASH"], C["VEST"], C["SCAR"])
    sc.material("leather", LEATHER, LEATHER_DK)
    deck_base(sc, seed=24, angle=0.2, radius=11.5)
    with sc.scaled(BRUTE_S):
        legs = stance(0.7, 1.22, (((-2.4, 2.4, 4.1), (-0.3, -1, 0.0), (-0.35, -1, 0)),
                                  ((2.3, -3.4, 4.1), (0.3, -1, 0.1), (0.3, -1, 0))))
        f = Figure(sc, C["SKIN"], build="heavy", drop=0.7, lean=0.1, twist=-0.25, head_turn=0.3, head_tilt=-0.04,
                   nose=1.25, eye=C["EYE"])
        for side, (kn, an, ft) in zip((R, L), legs):
            f.leg(side, kn, an, foot=ft, grounded=False)
        for side in (R, L):
            bare_foot(f, side, C["SKIN"], scale=1.08)
        slops(sc, f, C["SLOPS"], flare=0.5)
        open_vest_body(f, C["SKIN"], C["VEST"], gap=(1.4, 2.3), hem=17.2)
        short_jacket(sc, f, C["VEST"], hem=17.2, gap=(1.4, 2.3), th=0.5, collar=False, noise=None)
        sh = sash(sc, f, C["SASH"], z=17.4, side=R, back=0.4, tails=(3.2, 2.6), wide=0.5)
        # the capstan bar resting on the right shoulder, the fist under it in front
        S = f.J["shoulderR"] + rot(f, (0.1, 0.0, 1.5))
        hb = unit(rot(f, (0.12, -1, 0.42)))
        G = S + hb * 3.6 - Z * 0.65
        grip_on(f, R, G, hb, rot(f, (0.4, 0, 1)), pole=(-1, 0.2, -1))
        a, b = S - hb * 6.5, S + hb * 7.5
        # the bar line through the fist and the shoulder top
        ax = unit(f.J["gripR"] - S)
        capstan_bar(sc, S - ax * 6.5, S + ax * 8.2)
        # the axe hanging from the left fist, swinging back a little as he walks
        ex, ez, fw = torso_axes(f, 20.0)
        GL = f.J["shoulderL"] + ex * 1.1 + fw * 0.7 - ez * 6.5
        ha = unit(-ez * 0.8 + fw * 0.6)
        grip_on(f, L, GL, ha, unit(-ex), pole=(1, 0.4, -0.6))
        vest_armholes(sc, f, C["VEST"])
        # the haft at its own girth through the closed fist (scaling it up had pushed it out through the fingers)
        boarding_axe(sc, f.J["gripL"], ha, unit(fw - ez * 0.3), below=1.0, above=5.6)
        f.head()
        soft_eyes(sc, f)
        f.brows(C["BEARD"], 1.35)
        f.beard("full", C["BEARD"])
        grin(sc, f)
        hc, up, fwd, x = _hf(f)
        scar(sc, f.hp(-1.1, -0.7, 1.3), f.hp(-1.45, 0.7, 0.5), -x, colour=C["SCAR"], r=0.07, stitches=False, seed=4)
        for s in (-1, 1):  # heavy ears
            sc.ellipsoid(f.hp(s * 1.45, 0.05, -0.15), (0.26, 0.42, 0.62), C["SKIN"], k=0.15)
    scale_joints(f, BRUTE_S)
    return f


# ---------------------------------------------------------------- pirate_youngun
YG = dict(SKIN="#93613f", HAIR="#1b1410", EYE="#1d130c", SHIRT="#b9ad90", SLOPS="#4b5b4a", HAT="#c9ad6e",
          HATBAND="#7a3a2a", CORD=HEMP, CASE="#7a5a3c")
TEEN_S, TEEN_HEAD = 0.84, 1.12


def pirate_youngun(sc):
    """The yung 'un: a teenage powder monkey running bare-footed across the deck from the magazine, a wooden
    cartridge case hugged to her chest, head up and keen. Cropped curly hair under a battered straw hat, an
    oversized linen shirt with the sleeves shoved up, patched green slops and a rope belt."""
    C = YG
    materials(sc)
    sc.material("matte", C["SHIRT"], C["SLOPS"], C["HAT"], C["HATBAND"], C["CASE"])
    deck_base(sc, seed=11, angle=0.35)
    with sc.scaled(TEEN_S):
        # mid-stride: the right foot behind pushing off on its toes, the left knee driving up in front
        # the rear leg near straight behind her, pushing off; the front thigh driven forward with the shin folded
        # back under the knee and the foot tucked up, like a sprinter's recovery
        legs = stance(1.5, 0.88, (((-1.0, 5.0, 4.8), (0, -1, 0.1), (0, -1, 0)),
                                  ((1.0, -0.6, 8.6), (0.1, -1, 0.35), (0.05, -1, -0.35))), female=True)
        f = Figure(sc, C["SKIN"], build="slim", female=True, drop=1.5, lean=0.52, twist=0.12, head_turn=-0.12,
                   head_tilt=-0.15, nose=0.8, eye=C["EYE"])
        for side, (kn, an, ft) in zip((R, L), legs):
            f.leg(side, kn, an, foot=ft, grounded=False)
        push_off_foot(f, R, C["SKIN"])
        anL = f.J["ankleL"]
        bare_foot(f, L, C["SKIN"], floor=anL[2] - 1.0)
        slops(sc, f, C["SLOPS"], flare=0.3, to=0.2)
        f.torso(colour=C["SHIRT"])
        f.shirt(C["SHIRT"], thick=0.28, noise=(0.04, 4, 0))
        sc.torus(f.t(0, 0.1, 17.3), (0, 0, 1), 2.05 * f.w + 0.2, 0.22, Rv=1.75, colour=C["CORD"], k=0.08,
                 noise=(0.03, 10, 2))  # rope belt
        ex, ez, fw = torso_axes(f, 20.0)
        cc = f.t(0, -3.0, 20.0)
        axis = unit(ez * 0.85 + fw * 0.35 + ex * 0.15)
        cartridge_case(sc, cc, axis, colour=C["CASE"], r=1.5, half=1.75)
        # left arm under the case, right arm round its far side
        place_hand(f, L, cc - axis * 1.6 + fw * 0.5 + ex * 0.3, unit(-ex * 0.7 + fw * 0.4), unit(axis), "relaxed",
                   pole=(1, 0.3, -1))
        place_hand(f, R, cc + fw * 1.1 - ex * 0.3 + axis * 0.35, unit(ex * 0.8 + fw * 0.3 - axis * 0.2),
                   unit(-fw), "open", pole=(-1, 0.3, -0.6))
        sleeves(f, C["SHIRT"], rolled=0.35, thick=0.26)
        hip, kn = f.J["hipR"], f.J["kneeR"]
        patch(sc, hip + (kn - hip) * 0.55, (-0.5, -0.8, 0.1), (0.5, 0.45), shade(C["SLOPS"], 1.3), up=unit(hip - kn))
        with sc.scaled(TEEN_HEAD, pivot=f.J["neck"]):
            f.head()
            soft_eyes(sc, f)
            f.brows(C["HAIR"], 0.7)
            f.hair("short", C["HAIR"])
            hc, up, fwd, x = _hf(f)
            for i, (xx, yy, zz) in enumerate(((-1.35, 0.2, -0.75), (1.35, 0.2, -0.75), (-1.05, 1.0, -0.9),
                                              (1.05, 1.0, -0.9), (0, 1.45, -0.95), (-0.6, 1.35, -1.15),
                                              (0.6, 1.35, -1.15))):
                sc.sphere(f.hp(xx, yy, zz), 0.36, C["HAIR"], k=0.15, noise=(0.05, 9, 0))  # curls below the hat
            mouth_open(sc, f, w=0.24, h=0.16)
            f.turn += 0.0
            straw = f.tilt
            f.tilt = straw - 0.22  # the hat pushed back on her head, sat on top of the curls
            straw_hat(sc, f, C["HAT"], band=C["HATBAND"], R_=2.9, lift=0.3)
            f.tilt = straw
        f.J["head"] = f.J["neck"] + TEEN_HEAD * (f.J["head"] - f.J["neck"])
    scale_joints(f, TEEN_S)
    return f


# ---------------------------------------------------------------- pirate_gunner
GN = dict(SKIN="#9c5f3a", HAIR="#121010", EYE="#160e08", SHIRT="#a8a090", SLOPS="#5b4a3c", SASH="#8a3a22",
          BAND="#2e3a5a", VEST="#3f4a3e")


def pirate_gunner(sc):
    """Touching off the gun: leaning away from his carriage gun with the linstock at arm's length on the
    touch-hole, a puff of priming smoke spitting up, face screwed up and turned away, his other hand clapped over
    his ear. A Miskito gunner in his forties, long black hair under a woven band, a grey linen shirt, a green
    waistcoat, a rust sash, brown slops and bare feet."""
    C = GN
    th = None
    materials(sc)
    f = None
    legs = stance(0.6, 1.0, (((-2.9, 1.2, 4.1), (-0.4, -1, 0.0), (-0.3, -1, 0)),
                             ((1.4, -1.8, 4.1), (0.6, -1, 0.1), (0.5, -1, 0))))
    f = crew(sc, C, legs, 0.6, seed=26, build="muscular", angle=1.2, radius=12.0, lean=-0.12, twist=0.4,
             head_turn=-1.05, head_tilt=0.12, nose=1.15)
    th = carriage_gun(sc, at=(5.9, 0.9), s=1.65, length=4.0, girth=1.18)
    slops(sc, f, C["SLOPS"])
    # under a closed waistcoat the body and shirt are built in the vest's colour: the shirt shows only at
    # the sleeves, and nothing of it can bleed through the vest at the chest, shoulders or armholes
    f.torso(colour=C["VEST"])
    f.shirt(C["VEST"], thick=0.2, noise=(0.03, 4, 0))
    waistcoat(sc, f, C["VEST"], hem=17.2, buttons=WOOD_DK, flat=True)
    sh = sash(sc, f, C["SASH"], z=17.4, side=R, back=0.6, tails=(3.0, 2.4))
    # the linstock from the left fist down to the touch-hole
    tip = th + np.array([0, 0, 0.35])
    GL = f.J["shoulderL"] + np.array([2.2, 0.6, -3.2])
    hl = unit(tip - GL)
    grip_on(f, L, GL, hl, (0, 0, -1), pole=(1, 0.5, -0.5))
    g = f.J["gripL"]
    hl = unit(tip - g)
    Ls = np.linalg.norm(tip - g)
    sc.capsule(g - hl * 2.6, g + hl * (Ls - 1.2), 0.2, 0.17, WOOD, k=0.05, noise=(0.02, 8, 1))
    fk = g + hl * (Ls - 1.2)
    side = unit(np.cross(hl, Z))
    for s in (-1, 1):  # the forked iron head, the slow match wound round one prong
        sc.chain([fk, fk + hl * 0.5 + side * s * 0.4, fk + hl * 1.15 + side * s * 0.45], [0.12, 0.1, 0.09], IRON,
                 k=0.03, sharp=1.0)
    sc.chain([fk + hl * 0.3 + side * 0.42, fk + hl * 0.75 - side * 0.1 + Z * 0.15, tip - hl * 0.1],
             [0.13, 0.13, 0.15], HEMP, k=0.05)
    sc.sphere(tip, 0.18, EMBER, k=0.05)
    smoke(sc, th + Z * 0.15, unit((0.1, 0.25, 1)), seed=7, n=4, r0=0.35, grow=0.16, step=0.55)
    # the right fist set on his hip, elbow out, as he leans away from the gun
    hand_on_hip(f, R, z=18.2)
    hc, up, fwd, x = _hf(f)
    sleeves(f, C["SHIRT"], to=0.9, thick=0.2)
    vest_armholes(sc, f, C["VEST"])
    patch(sc, f.t(-1.2, -1, 20.0), (0, -1, 0), (0.45, 0.42), shade(C["VEST"], 1.3))
    f.head()
    soft_eyes(sc, f)
    f.brows(C["HAIR"], 1.0)
    f.hair("long", C["HAIR"], length=0.85)
    f.beard("moustache", C["HAIR"])
    headband(sc, f, C["BAND"])
    with sc.dense(2.0):  # eyes screwed shut against the blast: lids drawn over
        for s in (-1, 1):
            sc.ellipsoid(f.hp(s * 0.52, -1.58, 0.02), (0.3, 0.12, 0.13), f.skin, axes=(x, fwd), k=0.05)
    return f


# ---------------------------------------------------------------- pirate_surgeon
SG = dict(SKIN="#c29470", HAIR="#8e8982", BEARD="#7e7a73", EYE="#2a1a10", SHIRT="#b0a38a", SLOPS="#3e3a34",
          APRON="#4e3a2a", BLOOD="#5c1712", BLOOD_DK="#3a0e0b", GLASS="#33452a", CORK="#8a6a44",
          STOCKING="#5a554c", SHOE=LEATHER_DK)


def fringe(f, colour, top=0.5):
    """A balding man's hair: Figure.hair's cap with the crown cut off flat, leaving the fringe round the sides
    and back."""
    sc, hp = f.sc, f.hp
    hc, up, fwd, x = _hf(f)
    sc.material("satin", colour)
    with sc.detail(0.15):
        n = unit(f.hp(0, -0.75, -0.66) - hc)
        sc.ellipsoid(hp(0, 0.28, 0.4), (1.6, 1.84, 1.84), colour, sharp=0.97, k=0.15, noise=(0.06, 9.0, 1),
                     clip=(n, hp(0, -0.6, 0.3)), clip2=(up, hp(0, 0, top)), clipk=0.15)


def rum_bottle(sc, g, glass="#33452a", cork="#8a6a44"):
    """A squat green-glass case bottle held by the neck in the fist at g, hanging straight down."""
    sc.capsule(g + Z * 0.55, g - Z * 0.9, 0.2, 0.24, glass, k=0.05, sharp=1.0)            # the neck
    sc.cylinder(g + Z * 0.72, Z, 0.17, 0.2, 0.05, colour=cork, k=0.03)                     # the cork
    sc.ellipsoid(g - Z * 2.0, (0.72, 0.72, 1.1), glass, k=0.25, sharp=1.0)                 # the body
    sc.capsule(g - Z * 0.9, g - Z * 1.3, 0.24, 0.55, glass, k=0.2, sharp=1.0)               # the shoulder


def pirate_surgeon(sc):
    """The ship's surgeon up from the cockpit between cases: a grizzled old sawbones stumping forward with his
    bone saw raised in his right fist to look at its teeth, a bottle of rum (all the anaesthetic there is) hanging
    by the neck from his left. Balding, a grey fringe and a short grey beard, a collarless shirt open at the neck
    with the sleeves shoved up past the elbows, bloodied forearms, a long leather apron streaked with old and
    fresh blood over dark slops; stockings and shoes."""
    C = SG
    legs = stance(0.5, 1.02, (((-1.4, -2.5, 4.1), (-0.2, -1, 0.15), (-0.15, -1, 0)),
                              ((1.5, 2.3, 4.1), (0.3, -1, 0.0), (0.3, -1, 0))))
    f = crew(sc, C, legs, 0.5, seed=27, build="avg", feet="shoes", angle=0.6, lean=0.1,
             twist=-0.2, head_turn=-0.15, head_tilt=0.3, nose=1.3)
    slops(sc, f, C["SLOPS"], flare=0.25)
    f.torso(colour=C["SHIRT"])
    f.shirt(C["SHIRT"], thick=0.3, noise=(0.05, 4, 0))
    ex, ez, fw = torso_axes(f, 18.0)
    # the apron: a long leather skirt down the front to mid-shin, tied round the waist
    with sc.tag("apron"):
        skirt(sc, f, 18.4, 8.3, 2.2, 3.5, C["APRON"], folds=5, famp=0.15, shell=0.24, k=0.3, noise=(0.03, 4, 0),
              clip=(-fw, f.t(0, 0.2, 17.0)), clipk=0.15, expo=1.1)
        sc.torus(f.t(0, 0.1, 18.3), ez, 2.1 * f.w * 0.95 + 0.2, 0.18, Rv=1.65, u=ex, colour=C["APRON"], k=0.08)
    # blood on the apron: broad old brown smears wiped down it, and fresher dark-red splashes
    with sc.detail(0.08):
        rng = np.random.default_rng(11)
        for i in range(26):
            p = f.t(rng.uniform(-1.4, 1.4), -5, rng.uniform(9.2, 17.8))
            q = sc.surface(p, -fw, reach=6)
            if q is None:
                continue
            col = C["BLOOD"] if i % 3 else C["BLOOD_DK"]
            ln = rng.uniform(0.2, 0.9)
            for t in np.linspace(0, 1, 5):  # a short downward wipe
                for dx in (-0.12, 0.0, 0.12):
                    sc.point(q + ex * dx - ez * ln * t, col, 0.9)
    # the saw raised in the right hand, teeth turned up to be looked at
    G = f.J["shoulderR"] + rot(f, (-0.6, -3.6, -1.8))
    h = unit(rot(f, (0.3, -0.3, 1)))
    grip_on(f, R, G, h, rot(f, (1, 0.2, 0)), pole=(-1, 0.3, -1))
    bone_saw(sc, f.J["gripR"], h, rot(f, (0.55, -1, -0.15)))
    # the rum bottle hanging by its neck from the left fist
    GL = f.J["shoulderL"] + rot(f, (0.9, 0.3, -6.6))
    grip_on(f, L, GL, Z, rot(f, (-1, 0, 0)), pole=(1, 0.3, -0.2))
    rum_bottle(sc, f.J["gripL"], C["GLASS"], C["CORK"])
    sleeves(f, C["SHIRT"], rolled=0.05, thick=0.24)  # shoved up past the elbows
    # bloodied forearms and hands
    with sc.detail(0.08):
        rng = np.random.default_rng(4)
        for sd in (R, L):
            el, wr = f.J["elbow" + sd], f.J["wrist" + sd]
            a = unit(wr - el)
            for i in range(10):
                c = el + (wr - el) * rng.uniform(0.35, 1.0)
                dr = unit(np.cross(a, rng.normal(size=3)))
                q = sc.surface(c + dr * 2.0, -dr, reach=2.5)
                if q is not None:
                    for dd in (0.0, 0.1, -0.1):
                        sc.point(q + a * dd, C["BLOOD"] if i % 2 else C["BLOOD_DK"], 0.9)
    f.head()
    soft_eyes(sc, f)
    f.brows(C["HAIR"], 1.0)
    fringe(f, C["HAIR"])
    f.beard("short", C["BEARD"])
    stubble(sc, f, shade(C["BEARD"], 0.9))
    return f


# ---------------------------------------------------------------- nurse (adventurers)
NU = dict(SKIN="#b88760", HAIR="#2a1d16", GREY="#8e8a84", EYE="#2a1a10", SHIRT="#c6bca6", SLOPS="#4a4038",
          APRON="#6e5038", VEST="#5a3a3e", STAIN="#4e2420", STOCKING="#55504a", SHOE=LEATHER_DK, KERCHIEF="#5a6e78")


def nurse(sc):
    """The nurse (in the adventurers, kept from an earlier pirate surgeon): on her way to work, walking forward with a bone saw raised in her right hand, peering over
    her spectacles at its teeth, a heavy leather bag swinging from her left. A middle-aged Mediterranean woman,
    dark hair streaked with grey pinned in a bun, shirt sleeves rolled to the elbow, a long stained leather apron
    over dark slops, a faded blue neckerchief, stockings and shoes."""
    C = NU
    legs = stance(0.5, 1.0, (((-1.3, -2.6, 4.1), (-0.2, -1, 0.15), (-0.12, -1, 0)),
                             ((1.4, 2.4, 4.1), (0.3, -1, 0.0), (0.3, -1, 0))), female=True)
    f = crew(sc, C, legs, 0.5, seed=27, build="avg", female=True, feet="shoes", angle=0.6, lean=0.06,
             twist=-0.2, head_turn=-0.15, head_tilt=0.28, nose=1.15)
    slops(sc, f, C["SLOPS"], flare=0.25)
    # under a closed waistcoat the body and shirt are built in the vest's colour: the shirt shows only at
    # the sleeves, and nothing of it can bleed through the vest at the chest, shoulders or armholes
    f.torso(colour=C["VEST"])
    f.shirt(C["VEST"], thick=0.2, noise=(0.03, 4, 0))
    waistcoat(sc, f, C["VEST"], hem=17.6, buttons=WOOD_DK)
    ex, ez, fw = torso_axes(f, 18.0)
    # the apron: a long leather skirt down the front to mid-shin, tied round the waist
    with sc.tag("apron"):
        skirt(sc, f, 18.2, 8.5, 2.1, 3.4, C["APRON"], folds=5, famp=0.15, shell=0.22, k=0.3, noise=(0.03, 4, 0),
              clip=(-fw, f.t(0, 0.2, 17.0)), clipk=0.15, expo=1.1)
        sc.torus(f.t(0, 0.1, 18.1), ez, 2.1 * f.w * 0.95 + 0.15, 0.17, Rv=1.6, u=ex, colour=C["APRON"], k=0.08)
    # stains on the apron front
    with sc.detail(0.1):
        rng = np.random.default_rng(5)
        for _ in range(16):
            p = f.t(rng.uniform(-1.2, 1.2), -5, rng.uniform(9.5, 17.5))
            q = sc.surface(p, -fw, reach=6)
            if q is not None:
                for dx, dz in ((0, 0), (0.15, 0.05), (-0.12, 0.1), (0.05, -0.15)):
                    sc.point(q + ex * dx + ez * dz, C["STAIN"], 0.9)
    # the saw raised in the right hand, teeth turned up to be looked at
    G = f.J["shoulderR"] + rot(f, (-0.6, -3.6, -1.8))
    h = unit(rot(f, (0.3, -0.3, 1)))
    grip_on(f, R, G, h, rot(f, (1, 0.2, 0)), pole=(-1, 0.3, -1))
    bone_saw(sc, f.J["gripR"], h, rot(f, (0.55, -1, -0.15)))
    # the bag hanging from the left fist
    GL = f.J["shoulderL"] + rot(f, (0.8, 0.5, -6.9))
    grip_on(f, L, GL, rot(f, (0, 1, 0)), rot(f, (-1, 0, 0)), pole=(1, 0.3, -0.2))
    doctor_bag(sc, f.J["gripL"], rot(f, (0, 1, 0)))
    sleeves(f, C["SHIRT"], rolled=0.25, thick=0.2)
    vest_armholes(sc, f, C["VEST"])
    f.head()
    soft_eyes(sc, f)
    f.brows(C["HAIR"], 0.9)
    f.hair("bun", C["HAIR"])
    hc, up, fwd, x = _hf(f)
    with sc.detail(0.1):  # grey streaks from the temples back into the bun
        for s in (-1, 1):
            sc.chain([f.hp(s * 1.1, -0.85, 0.9), f.hp(s * 1.3, 0.2, 1.3), f.hp(s * 0.5, 1.3, 1.45)],
                     [0.16, 0.16, 0.14], C["GREY"], k=0.08, sharp=0.97)
    spectacles(sc, f)
    neckerchief(sc, f, C["KERCHIEF"])
    return f


# ---------------------------------------------------------------- pirate_boatswain
BS = dict(SKIN="#f0d2c0", HAIR="#b4aea6", EYE="#4e6272", SHIRT="#c2b9a2", SLOPS="#2f2c2a", JACKET="#3e4f63",
          CAP="#7a2e26", KERCHIEF="#c6a65a", STOCKING="#8a8478", SHOE=LEATHER_DK, ROPE="#6e5a3e", CHAIN=PEWTER,
          CHEEK="#d99a8a")


def pirate_boatswain(sc):
    """Piping the hands to quarters: feet planted wide, chin up, the boatswain's call at her lips under her right
    hand, a knotted rope's end hanging from her left fist. An old, very pale, wind-reddened woman, cropped grey
    hair under a red knit cap, a blue sea jacket over a linen shirt, tarred black slops, an ochre neckerchief,
    stockings and shoes."""
    C = BS
    legs = stance(0.5, 1.0, (((-3.0, 0.4, 4.1), (-0.5, -1, 0.0), (-0.45, -1, 0)),
                             ((3.0, -0.8, 4.1), (0.5, -1, 0.0), (0.45, -1, 0))), female=True)
    f = crew(sc, C, legs, 0.5, seed=28, build="avg", female=True, feet="shoes", angle=-0.7, lean=-0.06, twist=0.15,
             head_turn=-0.35, head_tilt=-0.22, nose=1.2)
    slops(sc, f, C["SLOPS"])
    f.torso(colour=C["SHIRT"])
    f.shirt(C["SHIRT"], thick=0.2, noise=(0.03, 4, 0))
    short_jacket(sc, f, C["JACKET"], hem=16.2, gap=(0.4, 1.0), th=0.46, buttons=None)
    front_buttons(sc, f, PEWTER, gap=(0.4, 1.0), hem=16.2)
    f.belt(17.2, LEATHER_DK, PEWTER, rw=2.3, ry=1.8)
    hc, up, fwd, x = _hf(f)
    # the call: the pipe in her lips, angled down and to her right, the buoy cupped in her hand
    mouth = f.hp(0, -1.72, -1.02)
    pd = unit(fwd * 0.75 - x * 0.45 - up * 0.45)
    buoy = mouth + pd * 2.0
    place_hand(f, R, buoy + unit(-up * 0.6 + fwd * 0.2) * 0.35 - x * 0.1, unit(x * 0.6 + up * 0.3 + fwd * 0.4),
               unit(up * 0.7 - fwd * 0.3), "relaxed", pole=(-1, 0.3, -0.6))
    sc.capsule(mouth - pd * 0.15, buoy, 0.11, 0.13, C["CHAIN"], k=0.03, sharp=1.0, mat="metal")
    sc.sphere(buoy, 0.42, C["CHAIN"], k=0.04, mat="metal")
    sc.box(buoy - up * 0.42 - pd * 0.4, (0.1, 0.6, 0.22), 0.05, C["CHAIN"], axes=(x, pd), k=0.03, mat="metal")
    # the call's chain down from the keel and round the neck
    ex, ez, fw = torso_axes(f, 23.0)
    nk = f.J["neck"]
    sc.chain([buoy - up * 0.55 - pd * 0.4, (buoy + nk + fw * 1.4) / 2 - ez * 0.7, nk + fw * 1.25 - ez * 0.4],
             [0.1, 0.1, 0.1], C["CHAIN"], k=0.03, mat="metal")
    # the rope's end hanging from the left fist, its knotted end swinging
    GL = f.J["shoulderL"] + rot(f, (1.6, -1.4, -6.4))
    grip_on(f, L, GL, rot(f, (0.1, -1, 0)), rot(f, (-1, 0, 0)), pole=(1, 0.3, -0.4))
    g = f.J["gripL"]
    pts = [g + rot(f, (0, 0.7, 0.2)), g, g + rot(f, (0.4, -0.6, -1.6)), g + rot(f, (0.2, -1.0, -3.4)),
           g + rot(f, (-0.4, -0.6, -4.9))]
    sc.chain(pts, [0.24, 0.26, 0.24, 0.24, 0.24], C["ROPE"], k=0.06, noise=(0.03, 10, 0))
    sc.sphere(pts[-1], 0.42, C["ROPE"], k=0.08, noise=(0.04, 10, 0))  # the knot
    sc.sphere(pts[-3] + rot(f, (0.0, 0.1, 0.1)), 0.36, C["ROPE"], k=0.08, noise=(0.04, 10, 0))
    jacket_sleeves(f, C["JACKET"], shirt=C["SHIRT"])
    patch(sc, f.t(-1.2, -1, 19.0), fw, (0.5, 0.45), shade(C["JACKET"], 1.3))
    f.head()
    soft_eyes(sc, f)
    f.brows(shade(C["HAIR"], 0.9), 1.0)
    f.hair("short", C["HAIR"])
    with sc.detail(0.1):  # wind-reddened cheeks and nose
        for xx, zz in ((-0.8, -0.5), (0.8, -0.5), (0, -0.45)):
            q = sc.surface(f.hp(xx, -3.2, zz), -fwd, reach=3.5)
            if q is not None:
                for dx in (-0.15, 0, 0.15):
                    sc.point(q + x * dx, C["CHEEK"], 0.6)
    neckerchief(sc, f, C["KERCHIEF"])
    knit_cap(sc, f, C["CAP"], slouch=0.6)
    return f


# ---------------------------------------------------------------- pirate_quartermaster
QM = dict(SKIN="#9b6a49", BEARD="#8e8a84", HAIR="#8e8a84", EYE="#24160c", SHIRT="#c9c1ac", SLOPS="#4e4436",
          COAT="#2f4a4c", CUFF="#22302f", TURBAN="#9a5a2a", SASH="#5e6a3a", STOCKING="#7e7668", SHOE=LEATHER_DK)


def pirate_quartermaster(sc):
    """Taking the tally of a prize: standing at ease on one leg, an open ledger on his left hand and his eyes on
    the figures, a pistol held up idle by his right shoulder. A grey-bearded Gujarati quartermaster in a white
    turban, a faded claret prize coat with dark cuffs over a waistcoat-less linen shirt, a saffron sash, dark
    breeches, stockings and shoes."""
    C = QM
    legs = stance(0.3, 1.0, (((-1.4, 0.6, 4.1), (-0.2, -1, 0.0), (-0.3, -1, 0)),
                             ((1.6, -1.8, 4.1), (0.3, -1, 0.4), (0.45, -1, 0))))
    f = crew(sc, C, legs, 0.3, seed=29, build="avg", feet="shoes", angle=0.4, lean=0.04, twist=-0.15,
             head_turn=0.25, head_tilt=0.4, nose=1.2)
    slops(sc, f, C["SLOPS"], flare=0.2, to=0.18)
    f.torso(colour=C["SHIRT"])
    f.shirt(C["SHIRT"], thick=0.2, noise=(0.03, 4, 0))
    short_jacket(sc, f, C["COAT"], hem=16.6, gap=(0.6, 1.2), th=0.46, buttons=None)
    front_buttons(sc, f, PEWTER, gap=(0.6, 1.2), hem=16.6)
    coat_skirts(sc, f, C["COAT"], z_top=17.4, hem=10.8, gap=(1.1, 2.3), flare=3.5)
    sh = sash(sc, f, C["SASH"], z=17.5, side=R, back=0.5, tails=(2.8, 2.2))
    ex, ez, fw = torso_axes(f, 20.0)
    # the ledger open on the left hand, in front of the belly
    GL = f.J["shoulderL"] + fw * 3.4 - ex * 1.8 - ez * 4.2
    place_hand(f, L, GL, unit(-ex * 0.8 + fw * 0.4), Z, "open", pole=(1, 0.2, -1))
    wr = f.J["wristL"]
    lc = f.J["gripL"] + Z * 0.35 - ex * 0.2
    ledger(sc, lc, unit(Z - fw * 0.55), unit(-ex * 0.2 + fw * 0.35 + Z * 0.3), w=2.1, h=3.0, open_=0.12)
    # the pistol held up by the right shoulder, muzzle up
    G = f.J["shoulderR"] + fw * 2.8 - ex * 0.9 - ez * 1.4  # well out in front of the coat
    pistol_in_hand(f, R, G, unit(ez * 1.0 + fw * 0.1 - ex * 0.2), up=unit(-fw), pole=(-1, 0.4, -1))
    jacket_sleeves(f, C["COAT"], shirt=C["SHIRT"], cuff=C["CUFF"], to=0.72)
    tucked_pistol(sc, f, sh, 1.62)  # in the coat's front opening, clear of the skirts
    patch(sc, f.t(1.4, -1, 20.5), fw, (0.42, 0.45), shade(C["COAT"], 0.75))
    f.head()
    soft_eyes(sc, f)
    f.brows(C["BEARD"], 1.2)
    f.beard("full", C["BEARD"])
    turban(sc, f, C["TURBAN"])
    return f


PIRATES_CREW = {
    "pirate_musket": pirate_musket,
    "pirate_pistol": pirate_pistol,
    "pirate_sword": pirate_sword,
    "pirate_brute": pirate_brute,
    "pirate_youngun": pirate_youngun,
    "pirate_gunner": pirate_gunner,
    "pirate_surgeon": pirate_surgeon,
    "pirate_boatswain": pirate_boatswain,
    "pirate_quartermaster": pirate_quartermaster,
    "nurse": nurse,
}
