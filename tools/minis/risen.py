"""The risen: one reanimated rank-and-filer per army (<army>_risen), a few weeks dead and raised by that army's
necromancer to stand beside it. Each wears its army's own kit, torn and stained, so it reads as one of them; the skin
has gone waxy and mottled (grey-green, bruised purple or sallow, shifted from the army's living tones), the eyes and
cheeks have sunk and the jaw hangs slack. Restrained: a wound or two, a bandage, a tag, dried stains, no gore. They
shamble, each in its own way, and still hold a weapon, but wrongly or loosely. The eyes glow faintly in the
necromancer's colour, except the skeleton host's, whose only glow is its necromancer's.
  lg_risen      lurching forward on a dragging foot, head lolled, rifle dragged by the barrel, butt scraping behind
  sq_risen      helmetless and stiff-legged, head thrown back, a bare dead arm clawing forward, carbine dangling
                muzzle-down from one fist
  rd_risen      biker caught mid-stagger, one boot crossed over the other, head on his shoulder, wrench hanging slack
  ma_risen      hunched over bent knees, shotgun hugged crosswise to the chest like a log
  pa_risen      the armour shambles on a seized, locked-straight leg; no helm, the bare zombie head lolling;
                a powered-down sword held reversed, its point scraping the deck
  ct_risen      creeping hunched on bent knees, head thrust forward and cocked; the ritual dagger held point-down;
                the bone mask still on, askew and cracked; the robe in rags
  fmr_risen     dead-wood fern soldier sunk on a buckled knee, twisted round; bracket fungus and moss on the rotting
                bark; her cedar sword held by the blade
  orc_risen     knuckle-dragging crouch, cleaver dangling from a slack arm, jaw hanging open between the tusks
  elf_risen     hunched and twisted on a scissored step, head hanging forward and wrenched round, the moon-blade
                dangling point-down
  kobold_risen  round-faced kobold (after kobold_crossbow), knock-kneed and toes-in, its crossbow cradled upside down
  skel_risen    a skeleton of the host smashed and crudely put back together (a borrowed femur, a short arm, splints
                and rusty wire, the jaw tied on with twine), pitched into a stumble, his hatchet held upside down
Shared pieces: deaden (living skin to dead), dead_tone (per-scheme skin, a layout branch), dead_face (sunken eyes and
cheeks, slack mouth, mottling), mottle_limb, wound, bandage, tag, turned_earth, loll (head roll on any figure)."""
from contextlib import contextmanager
from functools import wraps

import numpy as np

from body import R, L, sgn, scale_joints
from scene import unit, perp_frame, shade
from marines import rot
from pikemen import grip
from squad import place_hand
from quarterstaffs import stance
from monsters import Frame
import squad as sq
import legion as lg
import raiders as rd
import marines as mr
import powerarmour as pa
import cultists as ct
import fae
import greenskins as gs
import elfarmy as ea
import kobolds as kb

Z = np.array([0, 0, 1.0])

# ---------------------------------------------------------------- dead skin
GREEN, BRUISE, SALLOW, GREY = "#7a8a5a", "#7a6e80", "#a09858", "#868a80"
STAIN, STAIN_DK, LINEN, TEETH, GUM = "#4a2a20", "#2e1a16", "#b4a888", "#bfb18c", "#1e1214"
MILK, MILK_DK = "#a9a796", "#6e6c62"

# the necromancers' spell-light, darkened so the risen's eyes only smoulder (riders.GH_DK, wanderers.GHOST_DK, ...)
GLOW = dict(lg="#1f9e5a", sq="#1f9e5a", ma="#1f9e5a", rd="#2fb87a", ct="#2fb87a", fmr="#2fb87a", orc="#2fb87a",
            kobold="#2fb87a", pa="#3e9e4c", elf="#36a458", skel=None)

# per army: (living skin, decay tint) for the build and its three schemes, so each scheme raises another dead man
TONES = dict(
    lg=[("#b98a60", GREEN), ("#7a5034", BRUISE), ("#e0b48e", SALLOW), ("#9a6a46", GREY)],
    sq=[("#7a4e34", GREEN), ("#d9b08c", BRUISE), ("#482d1f", GREY), ("#c8977a", SALLOW)],
    rd=[("#c08a62", GREEN), ("#5a3a2a", BRUISE), ("#d0a080", GREY), ("#7a4e32", GREEN)],
    ma=[("#8a5a3c", GREEN), ("#e0b48e", BRUISE), ("#c99a72", SALLOW), ("#604d3d", GREY)],
    pa=[("#c99a72", GREEN), ("#5a3a26", GREEN), ("#e0b48e", BRUISE), ("#8a5a3c", SALLOW)],
    ct=[("#e0b48e", GREEN), ("#8a5a3c", BRUISE), ("#5a3a26", GREY), ("#c99a72", SALLOW)],
    orc=[("#56683a", GREY), ("#63724a", BRUISE), ("#4b5e33", SALLOW), ("#506540", GREY)],
    elf=[("#e0b898", GREY), ("#8a5b3d", GREEN), ("#f0d2bc", SALLOW), ("#6f4732", BRUISE)],
    kobold=[("#a85a32", GREY), ("#9c6a36", GREEN), ("#a24e2e", BRUISE), ("#8e6634", SALLOW)],
    skel=[("#c99a72", GREEN), ("#5a3a26", BRUISE), ("#e8c4a6", SALLOW), ("#8a5a3c", GREY)],
)
# each army palette's three scheme names (palettes/*.py): the scheme picks the dead man's tone
SCHEMES = dict(lg=("bluecoat", "sirocco", "jubilee"), sq=("whiteout watch", "ember guard", "veldt rangers"),
               rd=("chrome saints", "ash wolves", "sump rats"), ma=("sand viper", "tiger line", "harbour night"),
               pa=("glacier", "oathsworn", "blight"), ct=("ashen", "drowned", "exalted"),
               orc=("redsun", "checkmaw", "rimefang"), elf=("starwatch", "underdark", "harvest court"),
               kobold=("greenbrood", "ashclaw", "hoardwatch"), skel=("barrow", "sunbleached", "ossuary"))


def _rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255.0


def _hex(c):
    return "#%02x%02x%02x" % tuple(int(round(x * 255)) for x in np.clip(c, 0, 1))


def mix(a, b, t):
    return _hex(_rgb(a) * (1 - t) + _rgb(b) * t)


def deaden(living, tint, amt=0.5):
    """Living skin to weeks dead: drain most of the colour, keep roughly the living lightness (so the dead keep
    their ethnicity), pull toward the decay tint, flatten a little (waxy)."""
    c, t = _rgb(living), _rgb(tint)
    lum = c.mean()
    drained = c * 0.5 + lum * 0.5
    tt = t * (lum / max(t.mean(), 1e-3))
    return _hex((drained * (1 - amt) + tt * amt) * 0.82 + 0.03)


def dead_tone(sc, army, amt=0.5):
    """The dead skin hex for this army, chosen by the colour scheme being painted (a paint-only layout branch:
    the same parts in another colour)."""
    i = 0
    if sc.scheme in SCHEMES.get(army, ()):
        i = 1 + SCHEMES[army].index(sc.scheme)
    living, tint = TONES[army][i]
    out = deaden(living, tint, amt)
    if army in SATIN:
        sc._risen_satin = getattr(sc, "_risen_satin", set()) | {out}
    return out


# armies whose palettes recolour every "skin" paint (the gangs' reskin, the warren's scale ramps): their dead skin is
# painted satin (a waxy sheen) so each scheme keeps the dead man laid out for it here
SATIN = ("rd", "kobold")


def decay(dk):
    """The mottling paints for a dead skin: bruise, green-grey, a dark, the bloodless lips, the socket shadow."""
    return dict(bruise=mix(shade(dk, 0.78), "#4a3450", 0.4), green=mix(shade(dk, 0.85), "#4e5a3a", 0.4),
                pale=mix(dk, "#d8d4c0", 0.25), dark=shade(dk, 0.6), lip=mix(shade(dk, 0.7), "#4a3a4a", 0.45),
                sock=mix(shade(dk, 0.45), "#2e2232", 0.4), deep=mix(shade(dk, 0.22), "#140a10", 0.65))


def sunk_sockets(sc, f, dk, eye=None, xs=0.52):
    """Opt-in for zombies drawn outside this module, after a plain f.head(): carve deep sockets, darken their backs,
    sink a dull filmed eye far back in each under a heavy lid, and paint the skin round them near-black."""
    hp, hc = f.hp, f.J["head"]
    hx, fw = unit(hp(1, 0, 0) - hc), unit(hp(0, -1, 0) - hc)
    D = decay(dk)
    with sc.dense(2.0), sc.detail(0.05):
        for s in (-1, 1):
            sc.ellipsoid(hp(s * xs, -1.5, 0.0), (0.34, 0.4, 0.3), None, axes=(hx, fw), op="s", k=0.1)
            sc.ellipsoid(hp(s * xs, -1.0, 0.0), (0.3, 0.16, 0.24), D["deep"], axes=(hx, fw), k=0.08, mat="matte")
            sc.sphere(hp(s * xs, -1.16, -0.04), 0.16, eye or MILK, k=0.03, sharp=1.0, mat="satin")
            sc.ellipsoid(hp(s * xs, -1.26, 0.09), (0.24, 0.15, 0.11), dk, axes=(hx, fw), k=0.06)
    for s in (-1, 1):
        socket_shadow(sc, f, hp(s * xs, -1.16, -0.04), dk, seed=5 + s)


def socket_shadow(sc, f, e, dk, r=0.5, eye_r=0.17, seed=0):
    """Paint a sunken eye socket and the skin ringing it near-black, fading to bruise at the edge, leaving the eye
    at e itself alone. Only surfaces close to the socket take paint (a cap peak or brim in front is skipped)."""
    hc = f.J["head"]
    fw, u, v = unit(f.hp(0, -1, 0) - hc), unit(f.hp(1, 0, 0) - hc), unit(f.hp(0, 0, 1) - hc)
    D = decay(dk)
    lobes = np.random.default_rng(seed).uniform(0.78, 1.0, 7)
    with sc.detail(0.05):
        for x in np.arange(-r, r + 1e-6, 0.045):
            for y in np.arange(-r * 0.85, r * 0.85 + 1e-6, 0.045):
                rr = np.hypot(x, y / 0.85)
                a = np.arctan2(y, x) % (2 * np.pi)
                if rr < eye_r or rr > r * lobes[int(a / (2 * np.pi) * 7) % 7]:
                    continue
                q = sc.surface(e + u * x + v * y + fw * 1.5, -fw, reach=2.5)
                if q is not None and np.linalg.norm(q - e) < r + 0.3:
                    sc.point(q, D["deep"] if rr < r * 0.8 else mix(D["bruise"], D["deep"], 0.5), mat="matte")


@contextmanager
def patched(obj, **kv):
    """Swap module attributes or dict entries for the duration of a build (army helpers read them at call time)."""
    get = (lambda k: obj[k]) if isinstance(obj, dict) else (lambda k: getattr(obj, k))
    put = (lambda k, v: obj.__setitem__(k, v)) if isinstance(obj, dict) else (lambda k, v: setattr(obj, k, v))
    saved = {k: get(k) for k in kv}
    for k, v in kv.items():
        put(k, v)
    try:
        yield
    finally:
        for k, v in saved.items():
            put(k, v)


def loll(f, roll):
    """Let the head flop toward a shoulder: give any Figure the raiders' head roll."""
    if not isinstance(f, rd.RFigure):
        f.__class__ = rd.RFigure
    f.roll = roll
    return f


def dead_skin(sc, f, dk):
    f.skin = dk
    f.lips = decay(dk)["lip"]
    f.eye = MILK_DK
    sc.material("skin", dk)


# ---------------------------------------------------------------- the face
def _disc(sc, c, n, r, colour, seed, reach=1.5, near=None, lim=0.6, step=0.07, mat="matte"):
    """Paint an irregular blotch of radius r on the surface under c (looking along -n)."""
    n = unit(n)
    u, v = perp_frame(n)
    rng = np.random.default_rng(seed)
    lobes = rng.uniform(0.55, 1.0, 6)
    for x in np.arange(-r, r + 1e-6, step):
        for y in np.arange(-r, r + 1e-6, step):
            a = np.arctan2(y, x) % (2 * np.pi)
            if np.hypot(x, y) > r * lobes[int(a / (2 * np.pi) * 6) % 6]:
                continue
            q = sc.surface(c + u * x + v * y + n * reach * 0.5, -n, reach=reach)
            if q is not None and (near is None or np.linalg.norm(q - near) < lim):
                sc.point(q + n * 0.01, colour, mat=mat)


def dead_face(sc, f, dk, glow=None, gape=0.4, seed=0, mottle=4, teeth=True, mouth=True, zmax=0.35, rmax=1.95):
    """Weeks dead: sockets carved deep and dark, the skin round them near-black and bruised, a filmed, half-lidded
    eye sunk far back in each (a faint glow in the pupil if the necromancer has one), hollowed cheeks under the cheekbones, the jaw slack on a dark open mouth with yellowed
    teeth, and the skin mottled in bruise and green-grey. Call after f.head() and any headgear."""
    hp, hc = f.hp, f.J["head"]
    hx, fw, up = unit(hp(1, 0, 0) - hc), unit(hp(0, -1, 0) - hc), unit(hp(0, 0, 1) - hc)
    D = decay(dk)
    with sc.dense(2.0), sc.detail(0.05):
        for s in (-1, 1):  # sunken sockets, carved deep
            sc.ellipsoid(hp(s * 0.52, -1.5, 0.0), (0.34, 0.4, 0.3), None, axes=(hx, fw), op="s", k=0.1)
        for s in (-1, 1):  # gaunt cheeks: hollows under the cheekbones
            sc.sphere(hp(s * 0.86, -1.42, -0.66), 0.3, None, op="s", k=0.25)
        eyes = []
        for s in (-1, 1):  # the dark back of the socket, then the eye sunk far back in it
            sc.ellipsoid(hp(s * 0.52, -1.0, 0.0), (0.3, 0.16, 0.24), D["deep"], axes=(hx, fw), k=0.08, mat="matte")
            e = hp(s * 0.52, -1.16, -0.04)
            eyes.append(e)
            sc.sphere(e, 0.16, MILK, k=0.03, sharp=1.0, mat="satin")
            look = unit(fw + hx * s * 0.08 - up * 0.15)
            sc.ellipsoid(e + look * 0.17, (0.07, 0.035, 0.07), MILK_DK, axes=(hx, look), k=0.02, sharp=1.0,
                         mat="gloss")
            if glow:
                sc.ellipsoid(e + look * 0.18, (0.06, 0.035, 0.06), glow, axes=(hx, look), k=0.01, sharp=1.0, mat="glow")
            sc.ellipsoid(hp(s * 0.52, -1.26, 0.09), (0.24, 0.15, 0.11), dk, axes=(hx, fw), k=0.06)  # heavy upper lid
        if mouth:  # the jaw hangs: a dark open mouth, lips drawn back off yellowed teeth
            zc = -1.08 - gape * 0.12
            sc.ellipsoid(hp(0, -1.75, zc), (0.36, 0.42, 0.14 + gape * 0.22), None, axes=(hx, fw), op="s", k=0.06)
            sc.ellipsoid(hp(0, -1.2, zc), (0.33, 0.3, 0.12 + gape * 0.2), GUM, axes=(hx, fw), k=0.04)
            if teeth:
                sc.box(hp(0, -1.42, -0.95), (0.26, 0.09, 0.07), 0.04, TEETH, axes=(hx, fw), k=0.02, sharp=1.0)
                for x in (-0.17, 0.0, 0.15):
                    sc.box(hp(x, -1.4, zc - 0.1 - gape * 0.16), (0.05, 0.08, 0.06), 0.02, TEETH, axes=(hx, fw),
                           k=0.02, sharp=1.0)
    for i, e in enumerate(eyes):  # the socket and the skin round it gone near-black, bruised at the edge
        socket_shadow(sc, f, e, dk, seed=seed + 20 + i)
    rng = np.random.default_rng(seed + 7)
    for i in range(mottle):  # mottling over the face, temples and jaw, kept off any headgear
        x, z = rng.uniform(-1.3, 1.3), rng.uniform(-1.9, zmax)
        c = hp(x, -2.8, z)
        q = sc.surface(c, -fw, reach=4)
        if q is None or np.linalg.norm(q - hc) > rmax:
            continue
        n = unit(q - hc)
        _disc(sc, q, n, rng.uniform(0.18, 0.34), (D["bruise"], D["green"], D["dark"], D["pale"])[i % 4], seed + i,
              near=q, lim=0.45)
    for s in (-1, 1):  # a vein or two at the temple, darkened
        o = unit(hp(s, -0.6, 0) - hc)
        pts = [hp(s * 1.25, -0.9 + 0.12 * k_, 0.3 - 0.2 * k_ + 0.06 * np.sin(k_ * 2.0)) + o * 2.0 for k_ in range(5)]
        sc.daub(pts, -o, D["bruise"], width=0.08, spacing=0.05, reach=3.0)


def mottle_limb(sc, a, b, dk, seed=0, n=6, rad=0.9):
    """Bruise and green-grey blotches on a bare limb segment a-b (probed in from around it)."""
    D = decay(dk)
    rng = np.random.default_rng(seed + 31)
    ax = unit(np.asarray(b, float) - a)
    u, v = perp_frame(ax)
    for i in range(n):
        t, ang = rng.uniform(0.1, 0.9), rng.uniform(0, 2 * np.pi)
        c = a + (b - a) * t
        o = u * np.cos(ang) + v * np.sin(ang)
        q = sc.surface(c + o * 3.0, -o, reach=3.5)
        if q is None or np.linalg.norm(q - c) > rad:
            continue
        _disc(sc, q, o, rng.uniform(0.2, 0.4), (D["bruise"], D["green"], D["dark"])[i % 3], seed + i, near=q, lim=0.5)


def wound(sc, p, n, along, dk, length=1.0, w=0.3, seed=0, stain=1.0, drip=1.6):
    """A torn hole: cloth (and whatever is under it) carved in a short gash, its floor dead flesh with a dark
    slit down the middle, a dried brown stain spreading round it and run down below. Restrained: no gore."""
    n = unit(n)
    q = sc.surface(np.asarray(p, float) + n * 3.0, -n, reach=5.0)
    if q is None:
        return None
    along = unit(np.asarray(along, float) - n * np.dot(along, n))
    side = np.cross(n, along)
    D = decay(dk)
    with sc.detail(0.05):
        sc.capsule(q - along * length / 2, q + along * length / 2, w, None, None, op="s", k=0.06)
        for t in np.linspace(-0.5, 0.5, 9):
            for o in np.linspace(-1, 1, 5):
                c = q + along * length * t * 0.9 + side * w * o * 0.8
                h = sc.surface(c + n * 1.0, -n, reach=2.0)
                if h is not None:
                    sc.point(h, STAIN_DK if abs(o) < 0.3 else D["bruise"], mat="matte")
    if stain:
        dp = -Z - n * np.dot(-Z, n)
        down = unit(dp) if np.linalg.norm(dp) > 0.2 else along
        rng = np.random.default_rng(seed)
        for k_ in range(3):
            c = q + down * (0.3 + 0.4 * k_) + side * rng.uniform(-0.2, 0.2)
            _disc(sc, c, n, (length * 0.55 + w) * stain * (1 - 0.18 * k_), STAIN, seed + k_, near=c, lim=1.2,
                  step=0.08)
        for k_ in range(2):  # a run or two down below
            a = q + down * 0.9 + side * (k_ - 0.5) * length * 0.5
            pts = [a + down * drip * t for t in np.linspace(0, 1, 5)]
            sc.daub([pp + n * 0.8 for pp in pts], -n, STAIN, width=0.14, spacing=0.06, reach=1.6)
    return q


def bandage(sc, c, axis, r, turns=3, spread=0.36, stain=True, seed=0):
    """A few turns of grubby linen round a limb (c on its axis), one turn slipped and trailing a short tail."""
    axis = unit(axis)
    u, v = perp_frame(axis)
    for i in range(turns):
        t = (i - (turns - 1) / 2) * spread
        sc.torus(c + axis * t, unit(axis + u * 0.15 * (i - 1)), r, 0.14, colour=LINEN, k=0.05, noise=(0.03, 8, 0))
    if stain:
        q = c + axis * 0.0 + v * (r + 0.14)
        _disc(sc, q, v, 0.3, STAIN, seed, near=q, lim=0.5)
    e = c - axis * spread * turns * 0.5 + v * r
    sc.capsule(e, e + v * 0.3 - axis * 1.0 - Z * 0.4, 0.13, 0.1, LINEN, k=0.04)


def tag(sc, top, down=(0, 0, -1), length=0.9, colour="#c8bfa4", metal=False):
    """An identity tag hung on a short cord from top (a toe tag, a dog tag, a disc)."""
    top = np.asarray(top, float)
    d = unit(down)
    e = top + d * length
    sc.capsule(top, e, 0.07, None, "#3a3228", k=0.02)
    u, _ = perp_frame(d)
    if metal:
        sc.cylinder(e + d * 0.3, u, 0.32, 0.05, 0.03, colour, k=0.02, mat="metal")
    else:
        sc.box(e + d * 0.45, (0.3, 0.45, 0.05), 0.04, colour, axes=(u, d), k=0.02)
        for i in range(2):
            sc.point(e + d * (0.35 + 0.2 * i) + np.cross(u, d) * 0.06, "#3a2a20")


def turned_earth(sc, seed, colour="#3a3026", n=7, r=(4.5, 8.8)):
    """Low clods of disturbed grave-earth on the base, where it has come up out of the ground."""
    rng = np.random.default_rng(seed + 900)
    with sc.part("base"):
        for i in range(n):
            a, rr = rng.uniform(0, 2 * np.pi), rng.uniform(*r)
            c = np.array([rr * np.cos(a), rr * np.sin(a), 3.0])
            sc.ellipsoid(c, (rng.uniform(0.6, 1.1), rng.uniform(0.5, 0.9), rng.uniform(0.25, 0.4)), colour, k=0.2,
                         noise=(0.05, 5, 0))


def hand_mottle(sc, f, side, dk, seed=0):
    if "wrist" + side in f.J and "grip" + side in f.J:
        mottle_limb(sc, f.J["wrist" + side], f.J["grip" + side], dk, seed, n=4, rad=0.75)


def forearm_mottle(sc, f, side, dk, seed=0, n=6):
    if "elbow" + side in f.J:
        mottle_limb(sc, f.J["elbow" + side], f.J["wrist" + side], dk, seed, n=n)


def strip(sc, top, d, length, w, colour, seed=0, n=None):
    """A torn rag hanging from top along d (a ripped sleeve, a hem gone to tatters)."""
    d = unit(d)
    n = unit(np.cross(d, Z)) if n is None else unit(n)
    c = np.asarray(top, float) + d * length / 2
    sc.box(c, (w, length / 2, 0.07), 0.04, colour, axes=(n, d), k=0.1, noise=(0.04, 5, 1))


# ---------------------------------------------------------------- legion: rifle dragged by the barrel
def lg_risen(sc):
    """A legion rifleman weeks in the mud, lurching forward on his right foot while the left drags behind turned
    over on its side; head lolled onto his right shoulder under a helmet knocked back. He drags his rifle by the
    end of the barrel, the butt scraping the ground behind him; the left arm swings loose. A bullet hole over the
    heart, a field dressing gone brown on the left forearm, his identity disc on its cord."""
    C = lg.C
    dk = dead_tone(sc, "lg")
    drop = 2.3
    legs = stance(drop, 1.05, (((-2.0, -3.8, 4.1), (-0.4, -1, 0.2), (-0.15, -1, 0)),
                               ((2.4, 5.8, 4.4), (0.6, -1, 0.1), (1.0, 0.35, 0))))
    with patched(C, SKIN=(dk,)):
        f = lg.soldier(sc, 101, legs=legs, drop=drop, lean=0.5, twist=-0.4, head_turn=-0.35, head_tilt=0.35, skin=0)
    dead_skin(sc, f, dk)
    loll(f, 0.45)
    lg.dress_body(sc, f, cross_strap=False)
    gR = f.J["shoulderR"] + rot(f, (-1.0, 1.6, -6.3))
    butt = np.array([-3.6, 7.6, 3.2])
    d = unit(gR - butt)
    u = unit(np.cross(d, unit(np.cross(Z, d))))
    P0 = gR - d * 8.1
    print(f"  lg butt plate z {(P0 - d * 4.1 - u * 0.9 * lg.RIFLE_T)[2]:.2f}")
    grip(f, R, gR, d, pole=(-1, 0.3, 0.2))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (0.5, -2.4, -6.3)), rot(f, (0.15, -0.35, -1)), rot(f, (-1, 0, 0)),
               "relaxed", pole=(1, 0.4, 0.0))
    lg.dress_arms(sc, f)
    lg.rifle(sc, P0, d, u, T=lg.RIFLE_T)
    lg.canteen(sc, f)
    lg.helmet(sc, f, tip=0.55)
    dead_face(sc, f, dk, GLOW["lg"], gape=0.45, seed=101, zmax=0.1)
    fwd = rot(f, (0, -1, 0))
    wound(sc, f.t(1.2, -1.0, 22.0), fwd, Z, dk, length=0.6, w=0.24, seed=101)
    el, wr = f.J["elbowL"], f.J["wristL"]
    bandage(sc, el + (wr - el) * 0.5, wr - el, 0.98, seed=101)
    nk = f.J["neck"]
    tag(sc, nk + rot(f, (0.0, -1.1, -0.9)), rot(f, (0, -0.3, -1)), length=0.9, colour=lg.C["BRASS"], metal=True)
    hand_mottle(sc, f, R, dk, 101)
    hand_mottle(sc, f, L, dk, 102)
    for x in (-1.6, 0.4, 1.8):  # the tunic skirt hanging in torn strips
        q = sc.surface(f.t(x, -5, 15.0), fwd * -1, reach=6)
        if q is not None:
            strip(sc, q - Z * 0.2, -Z + fwd * 0.15, 1.2 + 0.3 * abs(x), 0.32, C["WOOL"])
    lg_sully(sc, f, dk, fwd)
    turned_earth(sc, 101, "#3e3830")
    return f


def lg_sully(sc, f, dk, fwd):
    """Weeks in a shell hole on the legion dead: wet mud caked up both legs (over the knee on the dragging one),
    splashed up the tunic skirt, back and sleeves, dark stains run down the chest, and the wool worn through in torn
    holes on the thigh, the upper arm and the back. Paint, bar the small carved tears."""
    MUD, MUD_LT, MUD_DK = "#3b3024", "#5a4a36", "#2a221a"
    rng = np.random.default_rng(1010)
    for sd, top in ((R, 0.3), (L, 0.75)):  # caked legs: strokes wrapped round the shin, ragged at the top
        hip, kn, an = f.J["hip" + sd], f.J["knee" + sd], f.J["ankle" + sd]
        u, v = perp_frame(unit(kn - an))
        for i, a in enumerate(np.linspace(0, 2 * np.pi, 9, endpoint=False)):
            o = u * np.cos(a) + v * np.sin(a)
            hi = top * rng.uniform(0.55, 1.0)
            path = [an + (kn - an) * t for t in np.linspace(-0.05, 1.0, 6)] + \
                   [kn + (hip - kn) * t for t in np.linspace(0.15, hi, 3)]
            pts = []
            for c in path:
                q = sc.surface(c + o * 3.0, -o, reach=3.5)
                if q is not None and np.linalg.norm(q - c) < 2.0:
                    pts.append(q + o * 0.3)
            if len(pts) > 2:
                sc.daub(pts, -o, (MUD, MUD_DK, MUD)[i % 3], width=0.8, spacing=0.12, reach=1.5)

    def spatter(c, n, k_, r=(0.22, 0.45), lim=0.7):
        q = sc.surface(c + n * 3.0, -n, reach=6)
        if q is not None:
            _disc(sc, q, n, rng.uniform(*r), (MUD, MUD_LT, MUD_DK)[k_ % 3], 1010 + k_, near=q, lim=lim)

    for k_ in range(26):  # splashes up the skirt and belly, front and back, thicker low down
        side = fwd if k_ % 2 else -fwd
        z = 14.2 + 7.0 * rng.uniform(0, 1) ** 1.6
        spatter(f.t(rng.uniform(-2.0, 2.0), 0, z), side, k_)
    for k_, (a_, b_) in enumerate((("shoulderR", "elbowR"), ("elbowR", "wristR"), ("shoulderL", "elbowL"),
                                   ("elbowL", "wristL"))):  # flecks on the sleeves
        a, b = f.J[a_], f.J[b_]
        u, v = perp_frame(unit(b - a))
        for j in range(3):
            ang = rng.uniform(0, 2 * np.pi)
            spatter(a + (b - a) * rng.uniform(0.15, 0.85), u * np.cos(ang) + v * np.sin(ang), k_ * 3 + j,
                    r=(0.18, 0.32), lim=0.5)
    for x in (-1.3, 0.6, 1.7):  # dark stains run down the front of the tunic
        pts = []
        for z in np.linspace(22.5 - abs(x), 17.0, 6):
            q = sc.surface(f.t(x, 0, z) + fwd * 5, -fwd, reach=6)
            if q is not None:
                pts.append(q + fwd * 0.3)
        if len(pts) > 2:
            sc.daub(pts, -fwd, STAIN_DK, width=0.32, spacing=0.08, reach=1.5)
    hR, kR = f.J["hipR"], f.J["kneeR"]  # the wool worn through: torn holes with the dead flesh showing
    wound(sc, hR + (kR - hR) * 0.55, fwd, kR - hR, dk, length=0.7, w=0.2, seed=1011, stain=0.5)
    sL, eL = f.J["shoulderL"], f.J["elbowL"]
    wound(sc, (sL + eL) / 2, rot(f, (1, 0, 0)), eL - sL, dk, length=0.6, w=0.18, seed=1012, stain=0.4)
    wound(sc, f.t(-1.0, 0, 19.5), -fwd, Z, dk, length=0.8, w=0.2, seed=1013, stain=0.6)


# ---------------------------------------------------------------- squad: stiff-legged, carbine dangling
def sq_risen(sc):
    """A squad trooper without his helmet, stiff-legged on locked knees and hunched far over, the head lolled over
    on one shoulder, mouth open: the left sleeve and glove are gone and the bare dead arm claws forward; the carbine hangs
    muzzle-down from his right fist by its grip. A hole punched through the chest plate, dog tags at the throat."""
    P = sq.P
    dk = dead_tone(sc, "sq")
    drop = 0.15
    legs = stance(drop, 1.22, (((-3.2, 0.6, 4.1), (-0.6, -1, 0.0), (-0.6, -1, 0)),
                               ((2.6, -2.8, 4.1), (0.5, -1, 0.0), (0.7, -0.6, 0))))
    f = sq.soldier(sc, 102, legs=legs, drop=drop, lean=0.7, twist=0.3, head_turn=-0.3, head_tilt=-0.3)
    loll(f, -0.5)
    # the carbine: hanging by its pistol grip, muzzle down and a little forward (the arm hangs plumb from the
    # hunched shoulder, not along the bent back)
    d = unit(rot(f, (0.1, -0.35, 0)) * np.array([1, 1, 0]) + np.array([0, 0, -1.0]))
    u = unit(rot(f, (-1, 0, 0)) - d * np.dot(rot(f, (-1, 0, 0)), d))
    G = f.J["shoulderR"] + rot(f, (-0.9, -0.4, 0)) * np.array([1, 1, 0]) + np.array([0, -0.6, -6.5])
    g = unit(u - d * 0.25)
    P0 = G + g * 0.85
    place_hand(f, R, G, d, np.cross(g, d), pole=(-1, 0.4, 0.0))
    f.skin = dk  # the bare left arm, glove and sleeve gone
    sc.material("skin", dk)
    place_hand(f, L, f.J["shoulderL"] + rot(f, (-0.4, -6.0, 1.8)), rot(f, (-0.1, -1, 0.35)), (0, 0, -1), "claw",
               pole=(1, 0.2, -1))
    f.skin = P["UNDER"]
    sq.kit(sc, f, bare=(L,))
    sq.gun(sc, P0, d, u, "carbine")
    sq.gear(sc, f, "knife")
    sq.bare_head(sc, f, dk, "#16100c", "short")
    dead_skin(sc, f, dk)
    dead_face(sc, f, dk, GLOW["sq"], gape=0.75, seed=102)
    forearm_mottle(sc, f, L, dk, 102, n=8)
    mottle_limb(sc, f.J["shoulderL"], f.J["elbowL"], dk, 103, n=5)
    hand_mottle(sc, f, L, dk, 104)
    sh, el = f.J["shoulderL"], f.J["elbowL"]
    strip(sc, sh + (el - sh) * 0.15 + rot(f, (0.6, 0, -0.3)), unit(el - sh), 1.4, 0.3, P["UNDER"])  # torn sleeve
    fwd = rot(f, (0, -1, 0))
    wound(sc, f.t(-1.0, -1.2, 21.8), fwd, rot(f, (1, 0, 0.4)), dk, length=0.8, w=0.3, seed=102)
    nk = f.J["neck"]
    for o in (-0.15, 0.2):
        tag(sc, nk + rot(f, (o, -1.15, -1.1)), rot(f, (0, -0.25, -1)), length=0.7 + o, colour=P["GUN_LT"], metal=True)
    turned_earth(sc, 102, "#2e2c2a")
    return f


# ---------------------------------------------------------------- raiders: mid-stagger, wrench hanging slack
def rd_risen(sc):
    """A dead biker caught mid-stagger, the right boot crossed over in front of the left, torso wrenched round, the
    head fallen onto his shoulder with the goggles still up on the brow: the right arm hangs straight with a big
    wrench hanging head-down out of a slack fist, the left flung out wide. Torn cut over a rag shirt, a knife hole
    in the belly, a filthy bandage round the left bicep."""
    K = rd.K
    dk = dead_tone(sc, "rd", amt=0.7)
    drop = 1.2
    legs = stance(drop, 1.0, (((0.9, -2.8, 4.1), (-0.2, -1, 0.1), (0.25, -1, 0)),
                              ((3.0, 1.8, 4.1), (0.6, -1, 0.1), (0.85, -0.4, 0))))
    f = rd.raider(sc, 103, dk, legs=legs, build="heavy", roll=0.5, lean=0.16, twist=0.5, drop=drop, head_turn=0.45,
                  head_tilt=0.3)
    dead_skin(sc, f, dk)
    f.trousers(K["CLOTH"], thick=0.24)
    rd.boots(f, K["LEATHER_DK"], height=0.5, cuff=K["SCRAP"])
    f.torso(colour=K["CLOTH"])
    f.shirt(K["CLOTH"], thick=0.18, noise=(0.07, 4, 0))
    rd.biker_cut(sc, f, K["LEATHER_DK"])
    f.belt(17.4, K["LEATHER_DK"], K["CHROME"], thick=0.45)
    gp = f.J["shoulderR"] + rot(f, (-0.7, -0.2, -6.8))
    wd = unit(rot(f, (-0.15, -0.25, -1)))
    rd.hold_shaft(f, R, gp, wd, rot(f, (1, 0, 0)), pole=(-1, 0.3, 0.1))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (5.0, -1.4, -3.2)), rot(f, (1, -0.3, -0.7)), (0, 0, -1), "relaxed",
               pole=(1, 0.5, -0.4))
    f.sleeve(R, K["CLOTH"], thick=0.18, to=0.45, noise=(0.07, 4, 0))
    f.sleeve(L, K["CLOTH"], thick=0.18, to=0.3, noise=(0.07, 4, 0))
    rd.wrench(sc, f.J["gripR"], wd, size=1.35)
    f.head()
    rd.knit_brows(sc, f, "#2a1a12", 1.0)
    dead_face(sc, f, dk, GLOW["rd"], gape=0.5, seed=103)
    rd.goggles(sc, f, on_eyes=False)
    rd.mohawk(sc, f, "#3a2a1e", 0.75)
    for sd, s_ in ((R, 103), (L, 104)):
        forearm_mottle(sc, f, sd, dk, s_, n=7)
        hand_mottle(sc, f, sd, dk, s_ + 10)
    sh, el = f.J["shoulderL"], f.J["elbowL"]
    bandage(sc, sh + (el - sh) * 0.55, el - sh, 1.0, turns=3, seed=103)
    fwd = rot(f, (0, -1, 0))
    wound(sc, f.t(0.5, -1.0, 18.8), fwd, rot(f, (1, 0, 0.2)), dk, length=0.9, w=0.25, seed=103)
    turned_earth(sc, 103, "#4a3e30")
    return f


# ---------------------------------------------------------------- marines: hunched, shotgun hugged like a log
def ma_risen(sc):
    """A marine hunched far over on bent, shuffling knees, his face hanging forward under the patrol cap: the pump
    shotgun hugged crosswise against his chest in both arms like a length of wood, one fist round the stock, the
    other round the barrel. A bloodied field dressing round the right thigh, a tear in the left sleeve, tags at
    the throat."""
    M = mr.M
    dk = dead_tone(sc, "ma")
    drop = 2.6
    legs = stance(drop, 1.1, (((-2.4, -2.2, 4.1), (-0.3, -1, 0.25), (0.05, -1, 0)),
                              ((2.4, 2.6, 4.1), (0.4, -1, 0.1), (-0.15, -1, 0))))
    f = mr.marine(sc, 104, legs, drop=drop, skin=dk, lean=0.52, twist=-0.25, head_turn=0.15, head_tilt=-0.35)
    dead_skin(sc, f, dk)
    loll(f, 0.3)
    d = unit(rot(f, (1, -0.25, 0.42)))
    u = unit(rot(f, (0, -1, 0.4)) - d * np.dot(rot(f, (0, -1, 0.4)), d))
    P0 = f.t(-0.6, -3.4, 21.0) - d * 0.6
    grip(f, R, P0 - d * 1.8 * mr.WS - u * 0.2, d, pole=(-1, 0.2, -1))
    grip(f, L, P0 + d * 3.6 * mr.WS, d, flip=True, pole=(1, 0.2, -1))
    mr.sleeves(sc, f)
    mr.camo(sc, f, 104)
    mr.armour(sc, f)
    mr.webbing(sc, f, pouches=2, canteen=False)
    mr.mr_shotgun(sc, P0, d, u)
    mr.head(sc, f, 104, cap="patrol")
    dead_face(sc, f, dk, GLOW["ma"], gape=0.55, seed=104, zmax=0.0)
    for sd, s_ in ((R, 104), (L, 105)):
        hand_mottle(sc, f, sd, dk, s_)
    hip, kn = f.J["hipR"], f.J["kneeR"]
    bandage(sc, hip + (kn - hip) * 0.55, kn - hip, 1.42, turns=3, seed=104)
    nk = f.J["neck"]
    tag(sc, nk + rot(f, (0.2, -1.2, -0.9)), rot(f, (0, -0.6, -1)), length=0.8, colour=M["GUN_LT"], metal=True)
    sh, el = f.J["shoulderL"], f.J["elbowL"]
    o = unit(rot(f, (1, 0.2, 0.2)))
    wound(sc, sh + (el - sh) * 0.6, o, el - sh, dk, length=0.8, w=0.28, seed=105, stain=0.6, drip=0.8)
    turned_earth(sc, 104, "#3a3226")
    return f


# ---------------------------------------------------------------- power armour: seized leg, visor smashed open
def dead_sword(sc, g, h, b, L=8.0, w=0.62):
    """The army's power sword, powered down: no field lines lit, the emitter dead, the blade nicked."""
    A = pa.A
    with sc.scaled(pa.MS, pivot=g):
        h = unit(h)
        b = unit(b - h * np.dot(b, h))
        s = np.cross(h, b)
        sc.capsule(g - h * 0.85, g + h * 0.6, 0.22, 0.21, A["LEATHER"], k=0.04, noise=(0.02, 10, 2))
        sc.torus(g - h * 1.3, s, 0.4, 0.13, colour=A["BRONZE"], sharp=1.0, k=0.04)
        gc = g + h * 0.75
        sc.box(gc, (1.15, 0.22, 0.24), 0.08, A["BRONZE"], axes=(b, h), k=0.05)
        sc.box(gc + h * 0.45, (0.4, 0.3, 0.3), 0.08, A["GUN"], axes=(b, h), k=0.04)
        b0 = gc + h * 0.7
        sc.box(b0 + h * (L / 2), (w, L / 2, 0.11), 0.05, A["BLADE"], axes=(b, h), k=0.05, sharp=1.0,
               clip=(unit(h + b * 0.9), b0 + h * (L - 0.15) - b * w * 0.2),
               clip2=(unit(h - b * 0.9), b0 + h * (L - 0.15) + b * w * 0.2), mat="metal")
        for e, t in ((1, 0.35), (-1, 0.6), (1, 0.78)):  # nicks in the edges
            sc.sphere(b0 + h * L * t + b * e * w, 0.22, None, op="s", k=0.02)
        for e in (-1, 1):  # the dead field lines, dark
            sc.capsule(b0 + b * e * (w - 0.08) + h * 0.2, b0 + b * e * (w - 0.12) + h * (L - 0.9), 0.1, 0.08,
                       A["GUN"], k=0.03)
        return b0 + h * L


def dead_pack(sc, f):
    """pa.power_pack with the reactor gone cold: the same housing, cowl and bay, the drum's core a dead dark glass,
    the cell lights out, one exhaust stack bent, a scorch down the housing."""
    A = pa.A
    P, PD, B = A["PLATE"], A["PLATE_DK"], A["BRONZE"]
    X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    ax = (X, Y)
    sc.box(f.t(0, 3.2, 21.5), (2.5, 1.45, 2.85), 0.6, PD, axes=ax, k=0.25)
    sc.box(f.t(0, 3.85, 23.35), (1.95, 0.85, 0.7), 0.3, P, axes=ax, k=0.15)
    sc.box(f.t(0, 3.9, 19.6), (1.95, 0.9, 0.95), 0.35, P, axes=ax, k=0.15)
    rc = f.t(0, 4.45, 21.5)
    sc.cylinder(rc, Y, 1.2, 0.5, 0.2, P, k=0.12)
    with sc.detail(0.07):
        sc.torus(rc + Y * 0.5, Y, 1.0, 0.14, colour=B, sharp=1.0, k=0.04)
    sc.cylinder(rc + Y * 0.52, Y, 0.78, 0.06, 0.04, "#1a2224", k=0.03, mat="gloss")
    sc.sphere(rc + Y * 0.5, 0.3, "#222a2a", k=0.03)
    for t in (0.0, np.pi / 2):
        v = X * np.cos(t) + Z * np.sin(t)
        sc.box(rc + Y * 0.62, (0.85, 0.07, 0.07), 0.03, PD, axes=(v, Y), k=0.02)
    for x in (-1, 1):
        sc.box(f.t(x * 1.3, 4.82, 19.6), (0.12, 0.06, 0.7), 0.04, "#202424", axes=ax, k=0.03)
    for x, tip in ((-1, (0, 0.35, 1)), (1, (0.7, 0.6, 0.5))):  # the right stack knocked over sideways
        up = unit(rot(f, tip))
        b = f.t(x * 1.55, 3.6, 24.2)
        sc.cylinder(b, up, 0.62, 0.95, 0.15, P, k=0.1)
        sc.cylinder(b + up * 0.95, up, 0.44, 0.08, 0.04, "#141414", k=0.04)
        with sc.detail(0.07):
            sc.torus(b + up * 0.3, up, 0.64, 0.1, colour=B, sharp=1.0, k=0.03)
    q = sc.surface(f.t(0.9, 5.5, 22.4), -Y, reach=3)
    if q is not None:
        sc.daub([q, q - Z * 1.6 + X * 0.2, q - Z * 3.0 - X * 0.1], Y, "#2a2620", 0.35)


def corpse_head(sc, f, dk, glow=None, seed=0, hair="#2a2620", s=1.18):
    """pa_risen's bare head, a rotting corpse's: sunken temples and hollow cheeks under jutting cheekbones, deep dark
    sockets ringed near-black with a dull filmed eye sunk far back in each, the lips rotted off one side of the
    mouth down to the teeth and gums, grey-green skin mottled with bruising, a torn patch under the jaw, a torn scalp,
    and thin matted hair. Drawn s times bigger about the neck so it reads on the big suit."""
    hp, hc = f.hp, f.J["head"]
    hx, fw, up = unit(hp(1, 0, 0) - hc), unit(hp(0, -1, 0) - hc), unit(hp(0, 0, 1) - hc)
    grey = mix(dk, "#69725f", 0.55)
    D = decay(grey)
    with sc.scaled(s, pivot=f.J["neck"]):
        f.skin, f.lips, f.eye = grey, D["lip"], MILK_DK
        sc.material("skin", grey)
        f.head()
        with sc.dense(2.0), sc.detail(0.05):
            for sd in (-1, 1):
                sc.sphere(hp(sd * 1.35, -0.75, 0.35), 0.38, None, op="s", k=0.25)                       # sunken temple
                sc.ellipsoid(hp(sd * 0.95, -1.12, -0.62), (0.48, 0.46, 0.46), None, op="s", k=0.2)      # hollow cheek
                sc.sphere(hp(sd * 1.5, -0.55, -0.95), 0.55, None, op="s", k=0.3)                         # wasted jaw
                sc.ellipsoid(hp(sd * 0.5, -1.62, -0.02), (0.36, 0.42, 0.3), None, op="s", k=0.1)        # deep socket
                sc.ellipsoid(hp(sd * 0.5, -1.05, -0.02), (0.32, 0.18, 0.26), D["deep"], k=0.08, mat="matte")
                e = hp(sd * 0.5, -1.22, -0.06)
                sc.sphere(e, 0.15, MILK, k=0.03, sharp=1.0, mat="satin")                                # filmed eye
                look = unit(fw + hx * sd * 0.1 - up * 0.2)
                sc.ellipsoid(e + look * 0.15, (0.06, 0.03, 0.06), MILK_DK, axes=(hx, look), k=0.02, sharp=1.0)
                if glow:
                    sc.ellipsoid(e + look * 0.16, (0.035, 0.02, 0.035), glow, axes=(hx, look), k=0.01, sharp=1.0,
                                 mat="glow")
                sc.ellipsoid(hp(sd * 0.5, -1.27, 0.08), (0.2, 0.12, 0.1), grey, axes=(hx, fw), k=0.05)  # drooping lid
            # the mouth hangs open; on the right the lips and cheek have rotted back off the teeth
            sc.ellipsoid(hp(0, -1.85, -1.1), (0.42, 0.5, 0.27), None, axes=(hx, fw), op="s", k=0.06)
            sc.ellipsoid(hp(-0.55, -1.6, -0.98), (0.4, 0.42, 0.34), None, axes=(hx, fw), op="s", k=0.08)
            sc.ellipsoid(hp(-0.15, -1.15, -1.05), (0.55, 0.32, 0.28), GUM, axes=(hx, fw), k=0.04)
            sc.capsule(hp(-0.8, -1.12, -0.76), hp(-0.15, -1.48, -0.76), 0.1, None, "#4a2a2a", k=0.04)    # dried gum
            for x in np.linspace(-0.78, 0.25, 7):
                sc.box(hp(x, -1.55 + 0.5 * (x / 0.8) ** 2, -0.88), (0.065, 0.07, 0.12), 0.02, TEETH, axes=(hx, fw),
                       k=0.015, sharp=1.0)
            for x in np.linspace(-0.66, 0.15, 6):
                sc.box(hp(x, -1.5 + 0.5 * (x / 0.8) ** 2, -1.27), (0.06, 0.07, 0.1), 0.02, TEETH, axes=(hx, fw),
                       k=0.015, sharp=1.0)
        for sd in (-1, 1):  # the sockets and the skin round them near-black, bruised at the edge
            socket_shadow(sc, f, hp(sd * 0.5, -1.22, -0.06), grey, r=0.55, eye_r=0.16, seed=seed + 20 + sd)
        rng = np.random.default_rng(seed + 7)
        for i in range(16):  # grey-green mottling and bruises over face, scalp and jaw
            d = unit(fw * rng.uniform(-0.3, 1.0) + hx * rng.uniform(-1, 1) + up * rng.uniform(-0.6, 1.0))
            q = sc.surface(hc + d * 3.0, -d, reach=3.5)
            if q is None:
                continue
            _disc(sc, q, unit(q - hc), rng.uniform(0.2, 0.38), (D["bruise"], D["green"], D["dark"], D["green"])[i % 4],
                  seed + i, near=q, lim=0.5)
        for sd in (-1, 1):  # bruised bags under the sockets
            q = sc.surface(hp(sd * 0.5, -3.0, -0.42), -fw, reach=3)
            if q is not None:
                _disc(sc, q, fw, 0.2, D["bruise"], seed + 30 + sd, near=q, lim=0.3, step=0.05)
        o = unit(hp(0.85, -0.55, -1.45) - hc)  # torn under the jaw
        wound(sc, hc + o * 3.0, o, unit(hp(0, -1, 0.4) - hc), grey, length=0.8, w=0.25, seed=seed + 2, stain=0.7,
              drip=0.8)
        o = unit(hp(-0.6, -0.2, 0.8) - hc)  # a torn scalp where the helm was wrenched off
        wound(sc, hc + o * 3.0, o, unit(hp(0, -1, 0.3) - hc), grey, length=0.7, w=0.22, seed=seed, stain=0.8, drip=0.9)
        # thin matted hair: patchy on the scalp, a few lank clumps plastered down the sides and back
        with sc.detail(0.05):
            a1, a2 = unit(rng.normal(size=3)), unit(rng.normal(size=3))
            for _ in range(900):
                d = unit(rng.normal(size=3))
                if np.dot(d, up) < 0.05 or np.dot(d, fw) > 0.45:
                    continue
                if np.sin(6.0 * np.dot(d, a1) + 1.0) + np.sin(7.5 * np.dot(d, a2)) < -0.2:
                    continue  # bald patches
                q = sc.surface(hc + d * 3.0, -d, reach=3.0)
                if q is not None:
                    sc.point(q + d * 0.01, hair, mat="matte")
        for k_ in range(7):
            ang = np.pi * (0.25 + 0.5 * k_ / 6) + np.pi * (k_ % 2)
            d = unit(hx * np.cos(ang) - fw * np.sin(ang) * 0.6 + up * 0.5)
            if np.dot(d, fw) > 0.2:
                continue
            q = sc.surface(hc + d * 3.0, -d, reach=3.0)
            if q is None:
                continue
            out = unit(q - hc)
            pts = [q, q + out * 0.06 - up * 0.45, q + out * 0.02 - up * 0.9 + fw * 0.05 * (k_ - 3)]
            sc.chain(pts, [0.16, 0.14, 0.11], hair, k=0.08, mat="matte")
    f.skin = grey


def shell_hole(sc, f, dk, at=(1.5, 20.9)):
    """A shell burst through the left of the breastplate: the plate torn into broad jagged shards bent outward
    and back like a burst tin can, sooted at the edge, and in the dark cavity behind, the suit's guts: torn cables (two dangling out over the lip), a
    cracked actuator, a ruptured coolant line, two little cyan arcs jumping between broken contacts, a faint core glow
    deep inside, and behind it all the dead man's ribs. Call after pa.finish, inside the suit block."""
    X, Y = rot(f, (1, 0, 0)), rot(f, (0, 1, 0))
    q = sc.surface(f.t(at[0], -7, at[1]), Y, reach=8)
    if q is None:
        return
    n = unit(-Y + X * 0.3)
    v = unit(Z - n * np.dot(Z, n))
    u = np.cross(v, n)
    rad = 1.9
    rng = np.random.default_rng(99)
    sc.sphere(q + n * 0.1, rad, None, op="s", k=0.12)                                     # punched through the plate
    sc.ellipsoid(q - n * 1.1, (1.7, 1.6, 1.7), None, axes=(u, v), op="s", k=0.2)          # and into the suit
    sc.sphere(q - n * 2.1, 1.3, "#0e0f10", k=0.2, mat="matte")                           # dark at the back
    bone = "#b8ad90"
    for z_ in (0.45, -0.25):  # the dead man's ribs deep inside, rotted flesh between
        sc.chain([q - n * 1.75 + u * -0.9 + v * z_, q - n * 1.95 + v * (z_ - 0.1), q - n * 1.75 + u * 0.9 + v * z_],
                 [0.17, 0.19, 0.17], bone, k=0.05)
    sc.ellipsoid(q - n * 1.9 + v * 0.1, (0.7, 0.2, 0.35), dk, axes=(u, v), k=0.2)
    with sc.detail(0.06):
        # a cracked actuator across the upper cavity, its piston snapped
        a0, a1 = q - n * 1.0 + u * -1.05 + v * 0.55, q - n * 0.9 + u * 0.2 + v * 0.65
        sc.capsule(a0, a1, 0.32, None, pa.A["GUN_LT"], k=0.05)
        sc.capsule(a1, a1 + u * 0.55 + n * 0.25 - v * 0.15, 0.17, None, pa.A["WORN"], k=0.03)
        sc.capsule(a0 + (a1 - a0) * 0.45 + n * 0.33, a0 + (a1 - a0) * 0.55 + n * 0.3 - v * 0.2, 0.05, None,
                   "#0e0f10", k=0.01)                                                                     # the crack
        # a ruptured coolant line along the bottom, burst open at the break, stain run down the plate
        c0, c1 = q - n * 1.2 + u * 1.0 - v * 0.55, q - n * 0.35 + u * -0.1 - v * 0.6
        sc.capsule(c0, c1, 0.3, None, "#3e5c66", k=0.05)
        sc.torus(c1, unit(c1 - c0), 0.3, 0.12, colour="#3e5c66", k=0.04)
        sc.sphere(c1 + unit(c1 - c0) * 0.05, 0.2, None, op="s", k=0.04)
        # torn cables: three thin ones sagging across inside, two out over the lower lip and hanging down the plate
        ins = ("#6a1e16", "#1c1c1c", "#5a5a52")
        for i, col in enumerate(ins):
            p0 = q - n * 1.6 + u * rng.uniform(-1.0, -0.4) + v * rng.uniform(-0.3, 0.6)
            p1 = q - n * 0.8 + u * rng.uniform(0.4, 1.0) + v * rng.uniform(-0.3, 0.5)
            sag = [p0 + (p1 - p0) * t - v * 0.7 * np.sin(np.pi * t) + n * 0.25 * np.sin(np.pi * t)
                   for t in np.linspace(0, 1, 7)]
            sc.chain(sag, [0.27] * 7, col, k=0.03)
        for i, (col, ox) in enumerate((("#6a1e16", -0.45), ("#1c1c1c", 0.35))):
            p0 = q - n * 1.3 + u * ox * 0.6 + v * 0.2
            lip = q + n * 0.3 + u * ox - v * (rad - 0.05)
            sw = u * 0.18 * (2 * i - 1)
            sw = u * (2 * i - 1)
            hang = [p0, q - n * 0.5 + u * ox * 0.8 - v * 0.7, q - n * 0.1 + u * ox - v * (rad - 0.4), lip,
                    lip + n * 0.5 - v * 0.35 + sw * 0.4, lip + n * 0.45 - v * 0.85 + sw * 0.75,
                    lip + n * 0.35 - v * 1.25 + sw * 0.55, lip + n * 0.3 - v * 1.6 + sw * 0.15]  # draped in an S
            sc.chain(hang, [0.27] * 8, col, k=0.03)
            sc.capsule(hang[-1], hang[-1] - v * 0.3 + sw * 0.3, 0.27, 0.2, "#8a5a34", k=0.03)   # frayed copper end
        # live power: a faint core glow deep inside, two little arcs jumping between broken contacts
        sc.sphere(q - n * 1.55 + u * 0.3 - v * 0.15, 0.4, pa.A["CORE"], k=0.1, mat="glow")
        for (pa_, pb_, sd_) in ((a1 + u * 0.55 + n * 0.25 - v * 0.15, q - n * 0.4 + u * 0.95 + v * 0.05, 5),
                                (c1, q - n * 0.55 + u * -0.75 - v * 0.15, 6)):
            r2 = np.random.default_rng(sd_)
            m_ = unit(np.cross(pb_ - pa_, n)) if np.linalg.norm(np.cross(pb_ - pa_, n)) > 1e-3 else u
            pts = [pa_ + (pb_ - pa_) * t + m_ * (0.0 if t in (0, 1) else r2.uniform(-0.25, 0.25)) for t in
                   np.linspace(0, 1, 7)]
            sc.chain(pts, [0.27] * 7, pa.A["CELL"], k=0.04, sharp=1.0, mat="glow")
    # petals: broad flat jagged shards of the plate, burst outward and bent back like a torn tin can, uneven in
    # length, two bent right back; sharp-edged boxes 0.4 thick so they print, in the plate's own paint
    PL = pa.A["PLATE"]
    k0 = rng.uniform(0, 2 * np.pi)
    soot = []
    for i in range(9):
        a = k0 + i * 2 * np.pi / 9 + rng.uniform(-0.15, 0.15)
        rd_ = u * np.cos(a) + v * np.sin(a)
        r0 = sc.surface(q + rd_ * (rad + 0.05) + n * 1.5, -n, reach=3.0)
        if r0 is None:
            continue
        w_ = rng.uniform(0.55, 0.8)
        L1, L2 = rng.uniform(0.6, 0.95), rng.uniform(0.45, 1.05)
        back = 1.05 if i in (2, 6) else rng.uniform(0.35, 0.7)
        d1 = unit(n * 0.8 + rd_ * 0.6)
        d2 = unit(n * (0.8 - back) + rd_ * 1.0)
        t_ = unit(np.cross(rd_, n))
        pn1 = unit(np.cross(t_, d1))
        sc.box(r0 + d1 * (L1 * 0.5 - 0.15), (w_, L1 * 0.5 + 0.1, 0.2), 0.02, PL, axes=(t_, d1), k=0.03, sharp=1.0)
        e1 = r0 + d1 * (L1 - 0.15)
        tw = rng.uniform(-0.45, 0.45)  # the outer piece torn off at a slant
        t2 = unit(t_ * np.cos(tw) + d2 * np.sin(tw))
        d2_ = unit(np.cross(np.cross(t_, d2), t2))
        sc.box(e1 + d2 * L2 * 0.45 + t_ * w_ * 0.2 * np.sign(tw), (w_ * 0.62, L2 * 0.5, 0.2), 0.02, PL,
               axes=(t2, d2_), k=0.03, sharp=1.0)
        tip = e1 + d2 * L2 * 0.9 - t_ * w_ * 0.25 * np.sign(tw)
        tq = unit(t2 + d2_)
        sc.box(tip, (w_ * 0.3, w_ * 0.3, 0.19), 0.02, PL, axes=(tq, unit(np.cross(np.cross(t2, d2_), tq))), k=0.02,
               sharp=1.0)                                                                         # a sharp torn tooth
        inner = -pn1 if np.dot(pn1, rd_) > 0 else pn1  # the face toward the hole
        for s_ in np.linspace(0.1, 0.9, 6):
            for x_ in np.linspace(-0.8, 0.8, 5):
                soot.append(r0 + d1 * (L1 * s_ - 0.15) + t_ * w_ * x_ + inner * 0.21)
    with sc.detail(0.06):
        for p_ in soot:  # soot on the inner faces of the petals
            sc.point(p_, "#141414", mat="matte")
        for _ in range(500):  # and right at the edge of the hole on the plate
            a, r = rng.uniform(0, 2 * np.pi), rad + rng.uniform(-0.1, 0.45)
            c = q + (u * np.cos(a) + v * np.sin(a)) * r
            h = sc.surface(c + n * 2.0, -n, reach=3.0)
            if h is None or np.dot(h - q, n) > 0.15:
                continue
            sc.point(h + n * 0.01, "#141414" if r < rad + 0.25 else "#2a2622", mat="matte")

def pa_risen(sc):
    """The armour shambles: slumped forward and over to its left, the dead weight of the suit sunk on the bent left
    leg while the right drags behind on the toe of its sabaton. The left arm hangs dead and swinging; the right
    gauntlet holds the powered-down sword slackly by the hilt, the blade hanging, its point scraping the ground. The
    suit is dark (reactor, chevron and readouts dead), rust and grime caked up the shins. No helm: the
    bare head of the dead man inside lolls out of the collar, a rotting corpse's (see corpse_head). A shell has
    burst through the left of the breastplate (see shell_hole): petalled plate, torn cables, a few live arcs."""
    A = pa.A
    dk = dead_tone(sc, "pa", amt=0.6)
    drop = 2.1
    legs = stance(drop, 1.2, (((-2.0, 4.6, 4.7), (-0.4, -1, 0.0), (0.1, -0.45, -0.88)),
                              ((1.9, -1.2, 4.1), (0.3, -1, 0.1), (0.3, -1, 0))))
    with patched(pa, SKINS=(dk,)):
        pa.DARK[0] = True
        try:
            with pa.suit(sc, 105, legs, drop=drop, lifted=(R,), lean=0.5, twist=-0.3, head_turn=0.05,
                         head_tilt=-0.35) as f:
                loll(f, 0.28)
                # the sword hangs from a slack fist at the hip, blade down and forward, point on the ground
                g = f.J["shoulderR"] + rot(f, (-0.5, -0.9, -8.6))
                blade = unit(rot(f, (-0.05, -0.3, 0)) + np.array([0, 0, -1.0]))
                grip(f, R, g, -blade, pole=(-0.3, 1, 0.1))
                # the left arm hangs dead, a little behind the hip, the gauntlet half open
                place_hand(f, L, f.J["shoulderL"] + rot(f, (0.35, 0.6, -9.4)), rot(f, (0.05, 0.1, -1)),
                           rot(f, (-1, 0, 0)), "relaxed", pole=(0.3, 1, 0.0))
                pa.finish(sc, f, helm_kind=None, marks=0, emblem=True, pack=False, readout=None)
                dead_pack(sc, f)
                tip = dead_sword(sc, f.J["gripR"], blade, rot(f, (-1, 0, 0)), L=PA_BLADE)
                print(f"  pa sword tip z {tip[2]:.2f}")
                # no helm at all: the bare dead head of the man inside, lolling out of the suit's collar
                shell_hole(sc, f, dk)
                corpse_head(sc, f, dk, None, seed=105)
                suit_grime(sc, f)
                f.skin = A["PLATE_DK"]
        finally:
            pa.DARK[0] = False
    turned_earth(sc, 105, "#2e2c2a", n=5)
    return f


PA_BLADE = 8.4


def skull_face(sc, H, hc, dk, glow):
    """A dead face built to read at arm's length through a broken visor: plain grey-green skin, two deep dark
    sockets with a pin of the necromancer's light far back in each, the nose sunk to a dark hollow, and the jaw
    hanging open on a clear upper and lower row of teeth. Shapes, not paint smears."""
    hx = unit(H(1, 0, 0) - hc)
    fw = unit(H(0, -1, 0) - hc)
    hole = "#141012"
    with sc.dense(2.0), sc.detail(0.05):
        for sd in (-1, 1):
            sc.ellipsoid(H(sd * 0.5, -1.5, 0.0), (0.34, 0.4, 0.3), None, axes=(hx, fw), op="s", k=0.1)
            sc.ellipsoid(H(sd * 0.5, -1.36, -0.02), (0.3, 0.17, 0.26), hole, axes=(hx, fw), k=0.04, mat="matte")  # over the eyeball
            sc.sphere(H(sd * 0.5, -1.52, -0.04), 0.065, glow, k=0.01, sharp=1.0, mat="glow")
            sc.sphere(H(sd * 0.86, -1.35, -0.62), 0.26, None, op="s", k=0.2)            # cheeks fallen in
        sc.ellipsoid(H(0, -1.75, -0.42), (0.16, 0.32, 0.17), None, axes=(hx, fw), op="s", k=0.05)
        sc.ellipsoid(H(0, -1.5, -0.42), (0.13, 0.12, 0.13), hole, axes=(hx, fw), k=0.03)
        sc.ellipsoid(H(0, -1.8, -1.1), (0.46, 0.55, 0.34), None, axes=(hx, fw), op="s", k=0.06)
        sc.ellipsoid(H(0, -1.15, -1.1), (0.42, 0.3, 0.3), GUM, axes=(hx, fw), k=0.04)
        for x in np.linspace(-0.27, 0.27, 5):
            sc.box(H(x, -1.5, -0.86), (0.05, 0.07, 0.1), 0.02, TEETH, axes=(hx, fw), k=0.015, sharp=1.0)
            sc.box(H(x * 0.9, -1.45, -1.34), (0.05, 0.07, 0.09), 0.02, TEETH, axes=(hx, fw), k=0.015, sharp=1.0)
    # the face sits inside the helm's solid, so the build's buried-paint test drops its own paint: lay it by hand
    hn = unit(H(0, 0, 1) - hc)
    sock = shade(dk, 0.35)
    for x in np.arange(-1.3, 1.31, 0.06):
        for z in np.arange(-1.9, 1.01, 0.06):
            if (x / 1.3) ** 2 + ((z + 0.45) / 1.45) ** 2 > 1.0:
                continue
            o = hc + hx * x + hn * z + fw * 4.0
            q = sc.surface(o, -fw, reach=6)
            if q is None or np.dot(q - hc, fw) > 1.95:
                continue  # the helm's own rim
            col, mat = dk, "satin"
            for sd in (-1, 1):
                r2 = ((x - sd * 0.5) / 0.3) ** 2 + ((z + 0.02) / 0.26) ** 2
                if r2 < 1.0:
                    col, mat = (glow, "glow") if (glow and r2 < 0.03) else (hole, "matte")
                elif r2 < 1.8:
                    col, mat = sock, "matte"
            if (x / 0.13) ** 2 + ((z + 0.42) / 0.13) ** 2 < 1.0:
                col, mat = hole, "matte"
            if (x / 0.44) ** 2 + ((z + 1.1) / 0.32) ** 2 < 1.0:
                col, mat = GUM, "matte"
                if (-0.96 < z < -0.83 and abs(x) < 0.3) or (-1.33 < z < -1.2 and abs(x) < 0.26):
                    if (x + 0.27) % 0.135 > 0.03:
                        col, mat = TEETH, "satin"
            sc.point(q, col, mat=mat)
RUST, RUST_DK = "#4a3626", "#33291f"


def suit_grime(sc, f):
    """Restrained decay on a dead suit: a few broad rust-and-mud cakes up the shins and over the sabatons, and long
    soot runs from the edges of the breastplate and the knee plates. Paint only."""
    for sd in (R, L):
        kn, an = f.J["knee" + sd], f.J["ankle" + sd]
        ax = unit(kn - an)
        for a in np.linspace(-1.2, 1.2, 5):  # wrap the front and sides of the shin
            o = unit(rot(f, (np.sin(a), -np.cos(a), 0)))
            pts = []
            for t in np.linspace(0.0, 0.62 - 0.08 * abs(a), 6):
                c = an + (kn - an) * t
                q = sc.surface(c + o * 3.0, -o, reach=3.5)
                if q is not None:
                    pts.append(q + o * 0.3)
            if len(pts) > 2:
                sc.daub(pts, -o, (RUST, RUST_DK)[int(abs(a) > 1.0)], width=0.75, spacing=0.12, reach=1.5)
    for x, z in ((-1.4, 20.6), (0.9, 20.4), (1.9, 21.6)):  # soot runs off the breastplate's lower edge
        o = rot(f, (0, -1, 0))
        pts = []
        for dz in np.linspace(0, -2.2, 6):
            q = sc.surface(f.t(x, -5, z + dz), -o, reach=6)
            if q is not None:
                pts.append(q + o * 0.3)
        if len(pts) > 2:
            sc.daub(pts, -o, "#1c1d1c", width=0.32, spacing=0.08, reach=1.5)


# ---------------------------------------------------------------- cultists: arms out, mask hung round the neck
class _Shim:
    """Just enough of a Figure (hp and J['head']) to hang a mask somewhere other than on a face."""

    def __init__(self, c, fw, up, s=1.0):
        self.J = {"head": np.asarray(c, float)}
        self.s = s
        self.fw, self.up = unit(fw), unit(np.asarray(up, float) - unit(fw) * np.dot(up, unit(fw)))
        self.x = np.cross(self.up, self.fw)  # the mask's own left (Figure.hp: +x is the wearer's left)

    def hp(self, x, y, z):
        return self.J["head"] + (self.x * x - self.fw * y + self.up * z) * self.s


def ct_risen(sc):
    """A dead cultist creeping on bent knees, hunched right over with the head thrust forward and cocked on its
    side, peering out under the hood; both arms hang forward, the hands limp, the wavy ritual dagger
    held point-down out of the bottom of his fist. He still wears the cult's bone mask, knocked askew and cracked
    across, a chip broken out over one eye so the filmed dead eye shows through. The robe has gone to rags: the hem
    torn into tatters, holes rotted through the skirt, strips hanging from the sleeves. A dark stain over the belly
    long dried brown; a paper tag tied to one wrist."""
    C = ct.C
    dk = dead_tone(sc, "ct")
    drop = 1.9
    legs = stance(drop, 1.0, (((-1.9, -2.4, 4.1), (-0.35, -1, 0.1), (-0.15, -1, 0)),
                              ((2.0, 2.2, 4.1), (0.35, -1, 0.1), (0.5, -0.85, 0))))
    with patched(ct, SKINS=(dk,)):
        f = ct.cultist(sc, 106, legs, drop=drop, lean=0.55, twist=0.2, head_turn=-0.3, head_tilt=-0.12,
                       head_at=lambda f: f.t(0, -1.3, 26.5))  # the head pushed out low on a craning neck
    dead_skin(sc, f, dk)
    loll(f, 0.35)
    sc.ellipsoid(f.t(0, 1.15, 22.6), (2.1, 1.25, 1.9), C["ROBE"], k=0.7, sharp=0.8)  # a hump of rounded shoulders
    g = f.J["shoulderR"] + rot(f, (0.2, -4.6, -4.4))
    grip(f, R, g, rot(f, (0.05, -0.25, 1)), pole=(-1, 0.4, -0.3))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (-0.3, -4.8, -4.0)), rot(f, (0, -0.4, -1)), rot(f, (0, 1, -0.3)),
               "relaxed", pole=(1, 0.4, -0.3))
    ct.sleeves(sc, f)
    ct.kris(sc, f.J["gripR"], -unit(rot(f, (0.05, -0.25, 1))), length=3.2)
    ct.hood(sc, f)
    dead_face(sc, f, dk, GLOW["ct"], gape=0.65, seed=106, zmax=0.2)
    fw = rot(f, (0, -1, 0))
    rng = np.random.default_rng(106)
    # the mask, still on, knocked askew: rolled over and slid up and across, cracked, a chip out over the left eye
    hc = f.J["head"]
    hx, hf, hu = unit(f.hp(1, 0, 0) - hc), unit(f.hp(0, -1, 0) - hc), unit(f.hp(0, 0, 1) - hc)
    a = 0.32
    mu = unit(hu * np.cos(a) + hx * np.sin(a))
    mf = unit(hf + hx * 0.1)
    m = _Shim(hc + hx * 0.1 + hu * 0.06, mf, mu)
    ct.mask(sc, m)
    with sc.detail(0.05):
        sc.sphere(m.hp(0.62, -1.9, -0.05), 0.5, None, op="s", k=0.05)  # the chip: the dead eye shows through
        pts = []
        for x, z in ((-1.2, 1.5), (-0.75, 0.85), (-0.3, 0.55), (0.0, -0.2), (0.35, -0.75), (0.2, -1.5)):
            q = sc.surface(m.hp(x, -4, z), -mf, reach=5)  # a crack running down across the face of it
            if q is not None and np.linalg.norm(q - m.hp(x, -1.9, z)) < 0.7:
                pts.append(q)
        for p0, p1 in zip(pts, pts[1:]):
            sc.capsule(p0, p1, 0.08, None, None, op="s", k=0.01)
        if len(pts) > 1:
            sc.daub([p + mf * 0.6 for p in pts], -mf, "#2a1c18", width=0.16, spacing=0.04, reach=1.2)
    for s_ in (-1, 1):  # the mask's cord, round the back of the hood
        sc.chain([m.hp(s_ * 1.5, -1.0, 0.6), f.hp(s_ * 1.85, 0.2, 0.7), f.hp(0, 1.95, 0.6)], [0.09, 0.09, 0.09],
                 C["ROPE"], k=0.04)
    # the robe gone to rags: the skirt's hem torn into ragged notches, holes rotted through it, strips hanging
    pc = f.J["pelvis"]
    hem = 7.5 - f.drop * 0.5
    for i, ang in enumerate(np.linspace(-2.6, 2.6, 13)):  # round the sides and back (the front is split open)
        o = unit(rot(f, (np.sin(ang), np.cos(ang), 0)))
        z = hem + 0.4
        q = sc.surface(np.array([pc[0], pc[1], z]) + o * 8, -o, reach=8)
        if q is None or np.linalg.norm((q - pc)[:2]) < 2.3:
            continue
        sc.sphere(q - Z * 0.45 + Z * rng.uniform(0, 0.7), rng.uniform(0.45, 0.8), None, op="s", k=0.08)
        if i % 3 == 1:
            strip(sc, q - Z * 0.2, -Z + o * 0.15, rng.uniform(1.2, 2.0), 0.28, C["ROBE"], n=np.cross(o, Z))
    for ang, z, r_ in ((2.3, 12.5, 0.42), (-2.0, 11.0, 0.5), (3.0, 14.2, 0.36), (-2.9, 9.6, 0.4)):  # rot holes
        o = unit(rot(f, (np.sin(ang), np.cos(ang), 0)))
        q = sc.surface(np.array([pc[0], pc[1], z]) + o * 8, -o, reach=8)
        if q is not None and np.linalg.norm((q - pc)[:2]) > 2.3:
            sc.sphere(q, r_, None, op="s", k=0.06)
    for sd in (R, L):  # the sleeves' ends torn into strips
        el, wr = f.J["elbow" + sd], f.J["wrist" + sd]
        ax = unit(wr - el)
        u_, v_ = perp_frame(ax)
        for j in range(3):
            t = 2 * np.pi * j / 3 + rng.uniform(0, 0.6)
            o = u_ * np.cos(t) + v_ * np.sin(t)
            top = el + (wr - el) * 0.72 + o * 0.8
            strip(sc, top, ax * 0.5 - Z + o * 0.25, rng.uniform(1.3, 2.1), 0.3, C["ROBE"], n=np.cross(o, ax))
    for x, y, z in ((1.0, -6, 21.4), (-1.3, -6, 19.0), (-1.1, 6, 22.8), (1.4, 6, 20.2), (2.2, 6, 18.4)):
        o = unit(f.t(x, y, z) - f.t(x * 0.3, 0, z))  # rotted through the robe to the dead skin under it
        q = sc.surface(f.t(x, y, z), -o, reach=8)
        if q is not None:
            sc.sphere(q - o * 0.05, 0.42, None, op="s", k=0.06)
            _disc(sc, q - o * 0.3, o, 0.3, decay(dk)["dark"], 106, near=q - o * 0.3, lim=0.5)
    wound(sc, f.t(0.6, -1.0, 18.6), fw, rot(f, (1, 0, 0.6)), dk, length=0.7, w=0.22, seed=106, stain=1.5, drip=2.4)
    ct.purity_seal(sc, f, f.t(1.0, -5, 22.4), rot(f, (0, 1, 0)), 106)
    ct.belt_candles(sc, f, 1, 106)
    for sd, s_ in ((R, 106), (L, 107)):
        hand_mottle(sc, f, sd, dk, s_)
    wr, el = f.J["wristL"], f.J["elbowL"]
    tag(sc, wr + (el - wr) * 0.15 - Z * 0.55, (0, 0, -1), length=0.6, colour=C["PARCH"])
    turned_earth(sc, 106, "#3a2e2a")
    return f


# ---------------------------------------------------------------- misremembered: dead wood, buckled knee
DEADWOOD = dict(CEDAR="#7e6e5c", CEDAR_LT="#9a8c78", CEDAR_DK="#4e443a", PINE="#4a4a3a", PINE_DK="#36362c",
                NEEDLE="#5e4a32", LEAF="#3e3426", LEAF_LT="#4e4230", FERN="#7a6240", FERN_LT="#9a845a",
                BARK="#3e3830", BARK_LT="#5e5444", MOSS="#4e5a2c", AMBER=GLOW["fmr"])
FUNGUS, FUNGUS_LT, FUNGUS_DK, ROT = "#b8a47e", "#d2c4a0", "#6e5e44", "#1e1810"


def bracket(sc, q, n, s=1.0, colour=FUNGUS):
    """A shelf fungus jutting from bark: a flat half-disc with a paler lip and a darker underside."""
    n = unit(n)
    side = unit(np.cross(n, Z)) if abs(n[2]) < 0.9 else np.array([1.0, 0, 0])
    sc.ellipsoid(q + n * 0.35 * s, (0.75 * s, 0.55 * s, 0.16 * s), colour, axes=(side, n), k=0.08,
                 noise=(0.02, 9, 0))
    sc.ellipsoid(q + n * 0.38 * s - Z * 0.09 * s, (0.68 * s, 0.5 * s, 0.1 * s), FUNGUS_DK, axes=(side, n), k=0.05)
    sc.torus(q + n * 0.42 * s + Z * 0.03, Z, 0.45 * s, 0.07 * s, Rv=0.32 * s, u=side, colour=FUNGUS_LT, k=0.04)


def fmr_risen(sc):
    """A dead fern soldier: the living wood of her has died and rotted on her. Sunk on a buckled right knee, the
    left leg trailing straight, wrenched round at the waist, the helmed head lolled; she holds her cedar sword by
    the blade, the hilt hanging. Every leaf browned, the cedar gone grey, bracket fungus and moss on the bark, a
    split through the helm, a rotted hole in the bark vest; a faint green where the amber light in her helm was."""
    seed = 107
    drop = 3.3
    legs = stance(drop, 1.0, (((-2.2, -2.8, 4.1), (-0.7, -1, 0.5), (-0.6, -1, 0)),
                              ((2.6, 4.6, 4.1), (0.4, -1, 0.05), (0.95, -0.25, 0))), female=True)
    with patched(fae, **DEADWOOD):
        f = fae.fern_soldier(sc, seed, legs, drop=drop, lean=0.32, twist=0.3, head_turn=0.05, head_tilt=0.08)
        loll(f, -0.45)
        g = f.J["shoulderR"] + rot(f, (-1.8, -2.4, -5.6))
        d = unit(rot(f, (-0.25, -0.3, 1)))
        grip(f, R, g, d, pole=(-1, 0.3, -0.2))
        place_hand(f, L, f.J["shoulderL"] + rot(f, (1.2, 2.6, -6.0)), rot(f, (0.2, 0.4, -1)), rot(f, (1, 0, 0)),
                   "relaxed", pole=(1, 0.4, 0.2))
        fae.finish(sc, f, seed, fruit=False, fronds=False, bronze=False, wind=False)
        fae.cedar_sword(sc, g - d * 4.2, d, rot(f, (-1, 0, 0)), L=6.2)
        hp, hc = f.hp, f.J["head"]
        fw, hx = unit(hp(0, -1, 0) - hc), unit(hp(1, 0, 0) - hc)
        sc.box(hp(0.75, -1.2, 1.15), (0.08, 1.2, 0.7), 0.03, None, axes=(hx, fw), op="s", k=0.03)  # split helm
        with sc.detail(0.05):
            for t in np.linspace(-0.9, 0.9, 9):
                q = sc.surface(hp(0.75, -1.0 + t, 4.0), -unit(hp(0, 0, 1) - hc), reach=4)
                if q is not None:
                    sc.point(q, ROT, mat="matte")
        with sc.detail(0.05):  # the visor's T-slit, gone black with rot
            sc.daub([hp(x, -4.0, 0.05) for x in np.linspace(-0.85, 0.85, 8)], -fw, ROT, width=0.22, spacing=0.05, reach=5)
            sc.daub([hp(0, -4.0, z) for z in np.linspace(0.0, -0.95, 6)], -fw, ROT, width=0.16, spacing=0.05, reach=5)
        bfw = rot(f, (0, -1, 0))
        q = wound(sc, f.t(-0.9, -1.0, 20.2), bfw, Z, fae.CEDAR_DK, length=0.9, w=0.42, seed=seed, stain=0)
        rng = np.random.default_rng(seed)
        for i, (x, z, sd) in enumerate(((1.7, 21.5, 1), (-2.0, 19.0, -1), (1.2, 17.8, 1), (-0.4, 22.5, 0))):
            o = unit(rot(f, (sd * 0.8, -0.6 if sd else -1, 0)))
            p_ = sc.surface(f.t(x, 0.2, z) + o * 6.0, -o, reach=7)
            if p_ is not None:
                bracket(sc, p_, o, s=0.8 + 0.25 * (i % 2), colour=(FUNGUS, "#b09868")[i % 2])
        for i in range(10):  # moss creeping over shoulders, vest and helm
            a = rng.uniform(0, 2 * np.pi)
            o = unit(np.array([np.cos(a), np.sin(a), rng.uniform(0.3, 1.2)]))
            base_ = f.t(0, 0.2, 22.0) if i < 6 else hc
            p_ = sc.surface(base_ + o * 6.0, -o, reach=7)
            if p_ is not None:
                sc.ellipsoid(p_, (rng.uniform(0.35, 0.6), rng.uniform(0.3, 0.5), 0.14), fae.MOSS, axes=perp_frame(o),
                             k=0.12, noise=(0.05, 10, 0))
        for i, (x, y) in enumerate(((-0.6, -0.2), (0.5, 0.4), (0.1, 0.9))):  # little toadstools on the left shoulder
            sh = f.J["shoulderL"]
            p_ = sc.surface(sh + rot(f, (x + 0.4, y, 4)), -Z, reach=5)
            if p_ is not None:
                hgt = 0.5 + 0.2 * i
                sc.capsule(p_ - Z * 0.1, p_ + Z * hgt, 0.08, 0.07, FUNGUS_LT, k=0.03)
                sc.ellipsoid(p_ + Z * (hgt + 0.08), (0.26, 0.26, 0.13), "#8a6a48", k=0.03)
    turned_earth(sc, seed, "#3a3424")
    return f


# ---------------------------------------------------------------- orcs: knuckle-dragging crouch, slack cleaver
def orc_risen(sc):
    """A dead orc in a deep wide crouch, the back hunched over and the head pushed up and forward on the bull
    neck, the jaw hanging open between the tusks; the right arm swings down nearly to the ground with the cleaver
    dangling blade-down out of a slack fist, the left reaches forward, fingers clawed. A spear hole in the side,
    the breastplate strap cut and hanging."""
    G = gs.G
    dk = dead_tone(sc, "orc", amt=0.42)
    drop = 3.4
    legs = stance(drop, 1.25, (((-4.0, -1.6, 4.1), (-1, -0.6, 0.2), (-0.7, -0.8, 0)),
                               ((3.6, 2.6, 4.1), (1, -0.5, 0.1), (0.6, -0.6, 0))))
    f = gs.orc_body(sc, 108, legs, drop=drop, skin=dk, lean=0.62, twist=0.4, head_turn=-0.3, head_tilt=-0.3)
    dead_skin(sc, f, dk)
    f.roll = 0.3
    gs.orc_kit(sc, f)
    g = f.J["shoulderR"] + rot(f, (-0.8, -2.6, -6.6))
    h = unit(rot(f, (-0.1, -0.35, -1)))
    mr.grip_on(f, R, g, h, rot(f, (1, 0, 0)), pole=(-1, 0.3, 0.2))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (0.6, -5.8, -2.6)), rot(f, (0, -1, -0.3)), (0, 0, -1), "claw",
               pole=(1, 0.3, -0.6))
    gs.orc_arms(sc, f, spikes=3)
    gs.cleaver(sc, f.J["gripR"], h, rot(f, (-1, -0.4, 0)), seed=108)
    gs.orc_face(sc, f, hair="long", paint=None, mouth=None, tusk=1.0)
    dead_face(sc, f, dk, GLOW["orc"], gape=0.7, seed=108, zmax=0.2)
    for sd, s_ in ((R, 108), (L, 109)):
        forearm_mottle(sc, f, sd, dk, s_, n=6)
        mottle_limb(sc, f.J["shoulder" + sd], f.J["elbow" + sd], dk, s_ + 5, n=5)
    side = rot(f, (1, -0.2, 0))
    wound(sc, f.t(2.2, -0.2, 19.0), side, rot(f, (0, 1, 0.3)), dk, length=0.9, w=0.3, seed=108)
    turned_earth(sc, 108, "#3a3426")
    return f


# ---------------------------------------------------------------- elves: marionette step, blade dangling
def dead_blade(sc, g, h, b, L=8.2):
    """The army's curved moon-blade, its pommel stone gone dark: grip, crescent guard, curved blade."""
    E = ea.E
    h = unit(h)
    b = unit(b - h * np.dot(b, h))
    sc.capsule(g - h * 0.85, g + h * 0.55, 0.24, 0.23, E["NIGHT"], k=0.04, noise=(0.02, 10, 2))
    sc.ellipsoid(g - h * 1.0, (0.26, 0.26, 0.36), E["SILVER_DK"], axes=(b, h), k=0.04)
    gc = g + h * 0.72
    for s_ in (-1, 1):
        sc.chain([gc, gc + b * s_ * 0.8 + h * 0.05, gc + b * s_ * 1.15 + h * 0.65], [0.22, 0.17, 0.07], E["SILVER"],
                 k=0.04)
    for t in np.arange(0.75, L, 0.2):
        c = g + h * t - b * 0.02 * t * t
        tan = unit(h - b * 0.04 * t)
        bt = unit(b - tan * np.dot(b, tan))
        sc.box(c, (0.64 - 0.016 * t, 0.24, 0.08), 0.04, E["STEEL"], axes=(bt, tan), k=0.05, sharp=1.0, mat="metal")
    return g + h * L - b * 0.02 * L * L


def drowned(dk, tint="#5b8786", amt=0.58):
    """A dead skin pulled to the cold blue-green of the drowned, keeping roughly its lightness (and so its
    ethnicity), a little darker and greyer."""
    c, t = _rgb(dk), _rgb(tint)
    return _hex((c * (1 - amt) + t * (c.mean() / t.mean()) * amt) * 0.92)


RAG_GRIME, RAG_MUD, RAG_MOULD = "#26221d", "#3d362c", "#77766a"


def rag_cloak(sc, f, seed):
    """ea.short_cloak rotted to rags: ragged tears run up from the hem, holes eaten through the back, tongues and
    two long strips hanging loose below, all at least 0.6 mm thick, stained dark with grave-dirt and mould toward
    the hem. Cuts only where the cloth stands clear of the body behind it."""
    from sdf import eval_list
    ea.short_cloak(sc, f)
    C = ea.E["NIGHT"]
    rng = np.random.default_rng(seed + 50)
    top, bot = f.t(0, 0.45, 23.8), f.t(0, 1.4, 16.0)
    zb, zt = bot[2], top[2]
    bk = rot(f, (0, 1, 0))
    bk = unit(bk - Z * bk[2])
    sd = unit(np.cross(Z, bk))

    def ctr(z):
        tz = (z - zb) / (zt - zb)
        return np.array([bot[0] + (top[0] - bot[0]) * tz, bot[1] + (top[1] - bot[1]) * tz, z])

    def on(th, z):  # the cloak's outer face at angle th round the back, height z, and the outward direction
        d = bk * np.cos(th) + sd * np.sin(th)
        c = ctr(z)
        q = sc.surface(c + d * 7, -d, reach=7)
        if q is None or not 2.3 < np.linalg.norm((q - c)[:2]) < 5.8:
            return None, d
        return q, d

    def clear(q, d):  # air between the cloth's inner face and whatever is behind it, looking in along -d
        ts = np.arange(0, 3, 0.03)
        v = eval_list(sc.table, (q[None] - d[None] * ts[:, None]).astype(np.float32))
        out = np.nonzero(v > 0)[0]
        if not len(out):
            return 0.0
        back = np.nonzero(v[out[0]:] < 0)[0]
        return 3.0 if not len(back) else ts[out[0] + back[0]] - ts[out[0]]

    def cut(c, n, a, ra, rw, rn=0.55):  # a ragged cutter through the cloth: long along a, flat across n
        w = unit(np.cross(n, a))
        sc.ellipsoid(c, (rw, ra, rn), None, axes=(w, a), op="s", k=0.06, noise=(0.07, 7, 0))

    with sc.tag("short_cloak"):
        # tears: ragged V-rents run up from the hem, each two or three overlapping cuts
        tears = []
        for th in np.linspace(-1.35, 1.35, 7) + rng.uniform(-0.06, 0.06, 7):  # ~1.9 mm apart, so >=0.8 mm left
            ln = rng.uniform(2.4, 4.8)
            q0, d = on(th, zb + 0.15)
            q1, _ = on(th, zb + ln)
            if q0 is None or q1 is None or min(clear(q0, d), clear(q1, d)) < 0.45:
                continue
            a = unit(q1 - q0)
            for j in range(3):
                t = rng.uniform(0.25, 0.75)
                c = q0 + (q1 - q0) * (0.5 * j * 0.45) - d * 0.27 + unit(np.cross(d, a)) * rng.uniform(-0.12, 0.12)
                cut(c, d, unit(a + unit(np.cross(d, a)) * rng.uniform(-0.3, 0.3)), ln * (1 - 0.3 * j) * 0.6,
                    rng.uniform(0.3, 0.45) * (1 - 0.25 * j) + 0.1 * t)
            if rng.uniform() < 0.6:  # a rent branching off the tear
                b = unit(a + unit(np.cross(d, a)) * rng.choice((-1, 1)) * 0.9)
                cut(q0 + (q1 - q0) * 0.45 - d * 0.27 + b * 0.35, d, b, min(ln * 0.2, 0.7), 0.18)
            tears.append(th)
        # the hem between the tears frayed into nicks and shreds
        for th in np.arange(-1.4, 1.4, 0.3) + rng.uniform(-0.04, 0.04, 10):  # >= 0.8 mm of cloth between nicks
            q0, d = on(th, zb + 0.1)
            if q0 is not None and clear(q0, d) >= 0.45 and min([9] + [abs(th - t_) for t_ in tears]) > 0.18:
                cut(q0 - d * 0.27, d, unit(Z + unit(np.cross(Z, d)) * rng.uniform(-0.4, 0.4)), rng.uniform(0.35, 0.9),
                    rng.uniform(0.12, 0.16))
        # holes eaten through the body of the cloth
        n_holes = 0
        for i in range(24):
            if n_holes >= 9:
                break
            th, z = rng.uniform(-1.1, 1.1), rng.uniform(zb + 1.6, zb + 6.0)
            q, d = on(th, z)
            if q is None or clear(q, d) < 0.45:
                continue
            a = unit(Z + d * 0.1 + unit(np.cross(Z, d)) * rng.uniform(-0.6, 0.6))
            r = rng.uniform(0.32, 0.6)
            cut(q - d * 0.27, d, a, r * rng.uniform(1.0, 1.5), r)
            cut(q - d * 0.27 + a * r * 0.9 + unit(np.cross(d, a)) * r * 0.3, d, a, r * 0.6, r * 0.45)
            n_holes += 1
        # tongues of cloth between the tears, and two long strips trailing to the knees
        print(f"  cloak: {len(tears)} tears, {n_holes} holes")
        gaps, rags = sorted(tears), []
        mids = [(p + q_) / 2 for p, q_ in zip(gaps, gaps[1:])] + [-1.3, 1.3]
        for i, th in enumerate(mids):
            long_ = i in (1, len(mids) - 3)
            q0, d = on(th, zb + 0.9)
            q1, _ = on(th, zb + 0.2)
            if q0 is None or q1 is None:
                continue
            down = unit(q1 - q0)
            ln = rng.uniform(4.2, 5.6) if long_ else rng.uniform(1.2, 2.6)
            w = rng.uniform(0.42, 0.55) if long_ else rng.uniform(0.38, 0.6)
            p = q0 - d * 0.27
            dd = down
            for k_ in range(3):  # three segments, each narrower and swinging a little
                seg = ln / 3 + 0.25
                dd = unit(dd - Z * 0.5 + unit(np.cross(Z, d)) * rng.uniform(-0.18, 0.18) + d * rng.uniform(-0.05, 0.1))
                c = p + dd * seg / 2
                ax_ = unit(np.cross(d, dd))
                sc.box(c, (w * (1 - 0.22 * k_), seg / 2 + 0.12, 0.3), 0.12, C,
                       axes=(ax_, dd), k=0.12, noise=(0.05, 6, 1), sharp=0.9)
                rags.append((c, ax_, dd, unit(np.cross(ax_, dd)), w * (1 - 0.22 * k_), seg / 2, k_))
                p = p + dd * (seg - 0.25)
    # grave-dirt and mould soaked up the cloth from the hem, the hanging rags darkest
    with sc.detail(0.07):
        for c, u, v, n, hw, hl, k_ in rags:
            for a_ in np.arange(-hw, hw + 1e-6, 0.12):
                for b_ in np.arange(-hl, hl + 1e-6, 0.12):
                    for nn in (n, -n):
                        q = sc.surface(c + u * a_ + v * b_ + nn * 1.0, -nn, reach=1.4)
                        if q is not None and (k_ > 0 or b_ > -hl * 0.2 or rng.uniform() < 0.6):
                            sc.point(q, RAG_GRIME if rng.uniform() < 0.6 + 0.15 * k_ else RAG_MUD, mat="matte")
        for th in np.arange(-1.5, 1.5, 0.07):
            for z in np.arange(zb - 0.2, zb + 2.6, 0.12):
                q, d = on(th, z)
                if q is None:
                    continue
                h_ = z - zb + rng.uniform(-0.5, 0.5)
                if h_ < 0.4:
                    sc.point(q, RAG_GRIME if rng.uniform() < 0.7 else RAG_MUD, mat="matte")
                elif h_ < 1.6 and rng.uniform() < 0.55:
                    sc.point(q, RAG_MUD, mat="matte")
    for i in range(7):
        q, d = on(rng.uniform(-1.1, 1.1), rng.uniform(zb + 0.6, zb + 4.0))
        if q is not None:
            _disc(sc, q, d, rng.uniform(0.22, 0.4), RAG_MOULD if i % 2 else RAG_GRIME, seed + 60 + i, near=q, lim=0.5)


class _Lid:
    """A stand-in head for ea.helm, so the sallet can be drawn round a frame lying on the ground."""
    def __init__(self, c, x, y, z):
        self.c, self.ax = np.asarray(c, float), (unit(x), unit(y), unit(z))
        self.J = {"head": self.c}

    def hp(self, x, y, z):
        return self.c + self.ax[0] * x + self.ax[1] * y + self.ax[2] * z

    def head(self):
        pass

    def brows(self, *a, **k):
        pass


def fallen_helm(sc, at, crown, side_tilt=0.45, sink=0.22, seed=0):
    """The sallet knocked off and lying in the dirt: tipped on its side, the crown dipping (crown: the
    horizontal way it points), the open face turned up, sunk a little into a heap of earth."""
    crown = unit(np.array([crown[0], crown[1], 0.0]))
    zc = unit(crown * np.cos(0.35) - Z * np.sin(0.35))       # the crown dipping into the dirt
    s = unit(np.cross(Z, crown))
    xh = -Z * np.cos(side_tilt) + s * np.sin(side_tilt)        # lying on its side, rolled a little back up
    xh = unit(xh - zc * np.dot(xh, zc))
    yh = unit(np.cross(zc, xh))
    at = np.asarray(at, float)
    g = sc.surface(np.array([at[0], at[1], 8.0]), -Z, reach=7)
    gz = g[2] if g is not None else 3.0
    with sc.part("base"):
        c = np.array([at[0], at[1], gz])
        H = _Lid(c, xh, yh, zc)
        low = min([H.hp(0, 0.18, 0.45)[2] - 1.85] + [H.hp(0, y, z)[2] for y, z in ((2.6, -1.65), (3.6, -0.35),
                                                                                    (2.1, 2.4), (-1.3, 1.8))])
        c = c + Z * (gz - low - sink)
        H = _Lid(c, xh, yh, zc)
        ea.helm(sc, H, seed)
        sc.ellipsoid(H.hp(0, 0.18, 0.45), (1.42, 1.66, 1.53), None, op="s", k=0.08,  # world-aligned, as helm's
                     clip=(-zc, H.hp(0, 0, -0.75)), clipk=0.05)  # hollow it: the helm is empty
    print(f"  fallen helm at {c.round(2)}, face {(-yh).round(2)}, open {(-zc).round(2)}")
    return [np.array([*(c + crown * a + s * b)[:2], gz]) for a, b in ((1.8, 0.5), (-1.7, -0.6), (0.3, 2.1),
                                                                         (0.5, -2.0))]  # where earth heaps round it


def elf_risen(sc):
    """A dead elf of the host, hunched and twisted: bent over sagging knees, one foot set across in front of the
    other on a scissored step, the torso wrenched round on the hips and the bare head hanging forward, cranked
    round and over onto a shoulder, the hair lank and rotted off the crown; the sallet has fallen and lies tipped on
    its side in the dirt. The skin the cold blue-green of the drowned. The right arm hangs stiff out from the side
    with the moon-blade dangling point-down from a loose fist; the left hangs forward. The tabard torn and stained,
    the short cloak rotted to rags, a cut across the throat."""
    E = ea.E
    dk = drowned(dead_tone(sc, "elf"))
    drop = 1.3
    legs = stance(drop, 0.95, (((0.7, -2.6, 4.1), (-0.1, -1, 0.0), (0.2, -1, 0)),
                               ((1.8, 2.2, 4.1), (0.3, -1, 0.0), (0.3, -1, 0))))
    with patched(ea, SKINS=(dk,)):
        f = ea.elf(sc, 109, legs, drop=drop, lean=0.72, twist=-0.8, head_turn=0.85, head_tilt=0.42, build="slim",
                   hem=7.0)
    dead_skin(sc, f, dk)
    loll(f, 0.6)
    g = f.J["shoulderR"] + rot(f, (-4.6, -1.0, -5.0))
    h = unit(rot(f, (-0.15, -0.1, -1)))
    mr.grip_on(f, R, g, h, rot(f, (0, -1, 0)), pole=(-0.6, 1, -0.3))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (0.3, -2.0, -6.5)), rot(f, (0, -0.3, -1)), rot(f, (-1, 0, 0)),
               "relaxed", pole=(1, 0.4, 0.0))
    ea.finish(sc, f, 109, head=None, cloak_=False)
    rag_cloak(sc, f, 109)
    fw = rot(f, (0, -1, 0))
    nk = f.J["neck"]
    wound(sc, nk + rot(f, (0, -0.4, 0.2)), unit(fw + Z * 0.4), rot(f, (1, 0, 0)), dk, length=1.0, w=0.14, seed=109,
          stain=0.6, drip=1.2)  # before the hair, so its stain stays on the throat
    hp, hc = f.hp, f.J["head"]
    f.head()
    hair = "#2e2b27"  # the black hair gone lank and dull
    f.brows(hair, 0.5)
    f.hair("short", hair)
    with sc.detail(0.1):
        for i, (x, y) in enumerate(((-1.1, 1.0), (-0.45, 1.5), (0.35, 1.55), (0.95, 1.2), (1.25, 0.8))):
            a = hp(x, y, -0.25)
            ln = 2.2 + 0.6 * (i % 3)
            o = unit(hp(x, y, 0) - hc)
            sc.chain([a, a + o * 0.25 - Z * ln * 0.5, a + o * 0.3 - Z * ln], [0.4, 0.33, 0.3], hair, k=0.2,
                     noise=(0.05, 9, 1), sharp=0.97)  # lank locks hanging straight down
        D = decay(dk)
        for (cx, cy, cz), s_ in (((0.35, 0.3, 1.6), 0.55), ((-0.8, 0.2, 1.2), 0.32), ((0.7, 1.1, 0.9), 0.28)):
            for x in np.arange(-s_, s_ + 1e-6, 0.07):  # patches rotted bare on the scalp
                for y in np.arange(-s_, s_ + 1e-6, 0.07):
                    rr = np.hypot(x / s_, y / (s_ * 0.85)) * (1 + 0.25 * np.sin(5 * np.arctan2(y, x) + cz))
                    if rr < 1:
                        dd = unit(hp(cx + x, cy + y, cz) - hc)
                        q = sc.surface(hc + dd * 3, -dd, reach=3)
                        if q is not None:
                            sc.point(q, dk if rr < 0.7 else D["bruise"], mat="skin" if rr < 0.7 else "matte")
    tip = dead_blade(sc, f.J["gripR"], h, rot(f, (0, -1, 0.3)))
    print(f"  elf blade tip z {tip[2]:.2f}")
    dead_face(sc, f, dk, GLOW["elf"], gape=0.6, seed=109, zmax=0.25)
    with sc.part("base"):
        for p in fallen_helm(sc, (5.9, -3.9), (0.35, 1.0), seed=109):  # earth heaped round the fallen sallet
            sc.ellipsoid(p + Z * 0.02, (0.95, 0.75, 0.32), "#3e4630", k=0.3, noise=(0.05, 5, 0))
    for x in (-0.6, 0.5):  # the tabard hem in tatters
        q = sc.surface(f.t(x, -6, 9.4), -fw, reach=7)
        if q is not None:
            strip(sc, q, -Z + fw * 0.1, 1.1 + 0.4 * (x > 0), 0.3, E["IVORY"])
    q = sc.surface(f.t(-0.2, -6, 13.0), -fw, reach=7)
    if q is not None:
        _disc(sc, q, fw, 0.75, STAIN, 109, near=q, lim=1.0)
    for sd, s_ in ((R, 109), (L, 110)):
        hand_mottle(sc, f, sd, dk, s_)
    turned_earth(sc, 109, "#3e4630")
    return f


# ---------------------------------------------------------------- kobolds: round-faced, knock-kneed, crossbow cradled
def round_dead_head(sc, f, skin, glow, seed=0):
    """The round kobold face of kobold_crossbow (horde.kobold_head, soft) gone dead: the big eyes filmed over and
    half shut under drooping lids, a smouldering pin of light in each; the snout's grin slackened open on a dark
    mouth with a few fangs; the ear frills hanging. Draw inside sc.scaled(..., pivot=f.J['neck'])."""
    c = f.J["head"]
    F = Frame(f.hp(0, -0.4, -0.85), f.hp(0, -1, 0) - c, f.hp(0, 0, 1) - c, 1.0)  # low and forward, as kb.head_frame
    D = decay(skin)
    belly = shade(skin, 1.2)
    nk = f.J["neck"]
    sc.capsule(nk + rot(f, (0, 0.15, -0.6)), F(0, -0.25, -0.9), 0.95, 0.85, skin, k=0.45)          # thick neck
    with sc.dense(2.0):
        sc.sphere(F(0, -0.1, 0.25), 1.75, skin, k=0.3)
        sc.ellipsoid(F(0, 1.25, -0.35), (0.85, 0.85, 0.7), skin, axes=(F.r, F.f), k=0.4)            # short snout
        sc.ellipsoid(F(0, 1.0, -1.1), (0.9, 0.9, 0.45), belly, axes=(F.r, F.f), k=0.4, sharp=0.5)    # slack chin
        for x in (-1, 1):  # the cheeks fallen in
            sc.sphere(F(x * 1.15, 1.0, -0.45), 0.38, None, op="s", k=0.25)
        # the grin hanging open: a dark wedge, a few fangs left
        rim = []
        for th in np.linspace(-1.0, 1.0, 13):
            t = abs(th)
            d = F.d(np.sin(th), np.cos(th), 0)
            o = F(0, 0.2, -0.78 + 0.22 * t * t)
            q = sc.surface(o + d * 5, -d, reach=5)
            if q is not None:
                rim.append((th, q, d, 0.34 * (1 - t ** 1.6) + 0.06))
        for th, q, d, h in rim:
            sc.sphere(q - d * 0.3, h + 0.17, None, op="s", k=0.04)
        for th, q, d, h in rim:
            sc.sphere(q - d * (0.3 + h + 0.8), h + 0.3, GUM, k=0.05, sharp=0.97)
        for i, (th, q, d, h) in enumerate(rim):
            if i % 3 == 1 and abs(th) < 0.85:
                lip = q - d * 0.12 + F.u * (h + 0.02)
                sc.capsule(lip, lip - F.u * (0.32 + 0.1 * (i % 2)) + d * 0.03, 0.1, 0.025, TEETH, k=0.02, sharp=1.0,
                           mat="gloss")
        for x in (-1, 1):
            e = F(x * 0.76, 1.05, 0.45)
            with sc.dense(4.0):
                sc.sphere(e, 0.5, MILK, k=0.05, sharp=1.0, mat="gloss")                          # filmed eye
                look = unit(F.d(x * 0.1, 1, -0.2))
                sc.sphere(e + look * 0.36, 0.2, MILK_DK, k=0.02, sharp=1.0, mat="gloss")          # a clouded pupil
                if glow:
                    sc.sphere(e + look * 0.46, 0.1, glow, k=0.01, sharp=1.0, mat="glow")
                sc.ellipsoid(e + F.d(0, 0.1, 0.24), (0.6, 0.56, 0.36), skin, axes=(F.r, F.f), k=0.06)  # drooping lid
                sc.chain([F(x * 0.3, 1.3, 0.95), F(x * 0.8, 1.15, 1.12), F(x * 1.25, 0.9, 0.9)],
                         [0.2, 0.24, 0.16], shade(skin, 0.85), k=0.15)                              # brow ridge
            for a in np.linspace(0, 2 * np.pi, 24, endpoint=False):  # sunken shadow round the eye, near-black
                for rf in (0.45, 0.6, 0.78):
                    dd = unit(F.d(x * 0.55 + 0.62 * np.cos(a) * rf, 0.8, 0.45 + 0.6 * np.sin(a) * rf))
                    q = sc.surface(e + dd * 3, -dd, reach=3.2)
                    if q is not None and np.linalg.norm(q - e) > 0.5:
                        sc.point(q, D["deep"] if rf < 0.7 else D["bruise"], mat="matte")
            sc.chain([F(x * 0.6, -0.5, 1.5), F(x * 0.8, -1.2, 1.8), F(x * 0.85, -1.8, 1.7)], [0.3, 0.2, 0.08],
                     "#cfc2a0", k=0.1)                                                               # nubby horns
            sc.ellipsoid(F(x * 1.6, -0.35, -0.05), (0.14, 0.75, 0.5), shade(skin, 0.8),
                         axes=(F.r, unit(F.d(x * 0.3, -1, -0.8))), k=0.15)                           # ear frills, hanging
            sc.sphere(F(x * 0.24, 2.05, -0.05), 0.08, None, op="s", k=0.02)                          # nostrils
    rng = np.random.default_rng(seed + 3)
    for i in range(9):
        dd = unit(F.d(rng.uniform(-1, 1), rng.uniform(-0.2, 1.0), rng.uniform(-0.6, 0.9)))
        q = sc.surface(F(0, 0, 0) + dd * 4, -dd, reach=4)
        if q is not None and np.linalg.norm(q - F(0, 0, 0)) < 2.2:
            _disc(sc, q, dd, rng.uniform(0.25, 0.45), (D["bruise"], D["green"], D["dark"])[i % 3], seed + i, near=q,
                  lim=0.6)
    return F


def kobold_risen(sc):
    """A dead kobold of the warren, the round face of kobold_crossbow gone slack and filmed: knock-kneed and
    toes-in, hunched, the head hanging over to one side, the tail dragging; it cradles its crossbow upside down
    across its belly in both arms, the bolt gone. The miner's cap knocked askew, its candle snuffed; a tag tied to
    one ankle, a rip through the jerkin."""
    K = kb.K
    seed = 110
    dk = dead_tone(sc, "kobold", amt=0.3)
    kb.kb_base(sc, seed, timber=False)
    from variants import fl_crossbow
    from characters2 import WOOD_DK
    with sc.scaled(kb.KS):
        legs = (((-1.1, -1.6, 9.6), (-2.8, 0.4, 4.1), (0.35, -1, 0)), ((1.1, -1.9, 9.7), (2.7, -0.6, 4.1), (-0.4, -1, 0)))
        f = kb.kobold(sc, seed, legs, drop=1.2, lean=0.38, twist=0.15, turn=-0.4, tilt=0.4, build="slim", skin=dk,
                      kit=dict(pouches=2, rope=False, coil=False), tail_dir=(0.4, 0.8, -1.0))
        loll(f, 0.45)
        u = np.array([0, 0, -1.0])
        d = unit(rot(f, (1, -0.25, -0.15)))
        u = unit(u - d * np.dot(u, d))
        P0 = f.t(-0.4, -3.4, 18.0)
        ws = 1.7
        grip(f, R, P0 - d * 1.6 * ws - u * 0.3, d, pole=(-1, 0.3, -1))
        grip(f, L, P0 + d * 1.9 * ws - u * 0.25, d, flip=True, pole=(1, 0.3, -1))
        with sc.scaled(ws, pivot=P0):
            fl_crossbow(sc, P0, d, u, WOOD_DK, "#6a6058")
        kb.uniform(sc, f)
        with sc.scaled(1.5, pivot=f.J["neck"]):
            F = round_dead_head(sc, f, dk, GLOW["kobold"], seed=seed)
            # the iron miner's cap, knocked askew, its candle out
            cu = unit(F.u + F.r * 0.45 - F.f * 0.15)
            hc = F(0, -0.15, 0.35) + cu * 0.25
            cf = unit(F.f - cu * np.dot(F.f, cu))
            cr = np.cross(cf, cu)
            sc.ellipsoid(hc, (1.85, 1.95, 1.6), K["IRON"], axes=(cr, cf), shell=0.18, k=0.12, sharp=0.95,
                         clip=(-cu, hc + cu * 0.35), clipk=0.08)
            sc.ellipsoid(hc + cu * 0.25, (1.6, 1.7, 1.2), K["IRON"], axes=(cr, cf), k=0.1,
                         clip=(-cu, hc + cu * 0.45), clipk=0.08)                                   # crown fill
            sc.torus(hc + cu * 0.4, cu, 1.85, 0.15, Rv=1.95, u=cr, colour=K["LEATHER_DK"], k=0.06)
            q = hc + cu * 0.9 + cf * 1.6
            sc.box(q, (0.36, 0.12, 0.34), 0.06, K["IRON_DK"], axes=(cr, cf), k=0.04)
            cup = q + cf * 0.3 + cu * 0.1
            sc.cylinder(cup, cu, 0.3, 0.12, 0.05, K["IRON_DK"], k=0.04)
            sc.capsule(cup, cup + cu * 0.45, 0.2, 0.19, K["WAX"], k=0.05)
            sc.capsule(cup + cu * 0.45, cup + cu * 0.62, 0.04, None, K["SOOT"], k=0.01)
        fw = rot(f, (0, -1, 0))
        wound(sc, f.t(1.0, -1.0, 21.0), fw, rot(f, (1, 0, -0.5)), dk, length=0.8, w=0.25, seed=seed, stain=0.7,
              drip=0.9)
        an, kn = f.J["ankleL"], f.J["kneeL"]
        tag(sc, an + (kn - an) * 0.18 + rot(f, (0.7, -0.3, 0)), (0.1, -0.2, -1), length=0.6, colour="#c8bfa4")
        for sd, s_ in ((R, 110), (L, 111)):
            forearm_mottle(sc, f, sd, dk, s_, n=5)
    f.J["head"] = f.J["neck"] + 1.5 * (f.hp(0, -0.4, -0.85) - f.J["neck"])
    scale_joints(f, kb.KS)
    turned_earth(sc, seed, "#46392c")
    return f


# ---------------------------------------------------------------- skeleton host: a smashed skeleton, re-assembled
def skel_risen(sc):
    """A skeleton of the host that was smashed apart and has risen again, put back together wrong: pure bone, no
    flesh. A borrowed femur too long for him (browner, older) makes the left leg buckle lower than the right, and
    is splinted on with sticks and rusty wire; the left arm is a shorter one off another body, wired on at the
    shoulder; the right forearm splinted where it snapped. The skull is cracked across the crown and bound with
    wire, and the lost jaw has been tied back on with twine over the top of the head. A spare rib is jammed
    crosswise through the ribcage, a stray bone stuck out of the pelvis; grave dirt and moss in the joints.
    Pitched forward into a stumble, he holds his hatchet upside down by its head, the handle jutting forward. No
    glow: the host's only light is its necromancer's."""
    import skeletons as sk
    import skelhost as sh
    from quarterstaffs import _ik
    C = sh.C
    WIRE, TWINE, STICK, DIRT = sk.RUST_DK, "#6e5a3a", "#5a4632", "#4a3e30"
    BORROW, SHORT = "#a89470", "#ddd4bc"  # a browner, older femur; a paler, smaller arm off another body
    MOSS_ = ("#4a5e2a", "#5d7034", "#3e4e24")
    drop = 2.0
    hipR, hipL = np.array([-1.06, 0.21, 16.3 - drop]), np.array([1.06, 0.21, 16.3 - drop])
    anR, anL = np.array([-2.0, -4.6, 4.1]), np.array([2.2, 4.2, 4.4])
    knR = _ik(hipR, anR, 6.1, 6.0, (-0.3, -1, 0.3))
    knL = _ik(hipL, anL, 7.4, 6.0, (0.3, -1, -0.1))  # the borrowed femur: the knee buckles low
    pose = ((tuple(knR), tuple(anR), (-0.2, -1, 0)), (tuple(knL), tuple(anL), (0.4, -0.9, -0.3)))
    f, H = sh.dead(sc, 111, pose, stone=(-6.0, 4.6, 0.5, 4.6), rocks=[(6.2, 4.8, 1.2, 0.9, 0.5)], nbones=2,
                   roll=-0.3, drop=drop, lean=0.48, twist=-0.35, head_turn=0.35, head_tilt=0.15)
    sc.material("satin", BORROW, SHORT, TWINE, STICK)
    sc.material("metal", WIRE)
    sc.material("matte", DIRT, *MOSS_)

    def coil(a, b, r, turns=3.0, rw=0.055):
        """Wire wound tight round the segment a-b."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        u_, v_ = perp_frame(unit(b - a))
        ts = np.linspace(0, 1, int(turns * 12) + 1)
        pts = [a + (b - a) * t + (u_ * np.cos(t * turns * 2 * np.pi) + v_ * np.sin(t * turns * 2 * np.pi)) * r
               for t in ts]
        sc.chain(pts, [rw] * len(pts), WIRE, k=0.02)

    def splint(a, b, side, r=0.36):
        """A stick bound along a-b on `side`, lashed with wire at both ends and the middle."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = unit(b - a)
        s_ = unit(side - d * np.dot(side, d))
        sc.capsule(a + s_ * r, b + s_ * r, 0.13, 0.12, STICK, k=0.03, noise=(0.02, 8, 1))
        for t in (0.12, 0.5, 0.88):
            c = a + (b - a) * t
            coil(c - d * 0.25, c + d * 0.25, r * 0.95 + 0.05, turns=2.5)

    # the borrowed femur, browner and thicker, splinted on
    sc.capsule(hipL, knL, 0.34, 0.3, BORROW, k=0.06)
    sc.sphere(hipL + unit(knL - hipL) * 0.25, 0.5, BORROW, k=0.06)
    sc.sphere(knL - unit(knL - hipL) * 0.2, 0.47, BORROW, k=0.06)
    splint(hipL + (knL - hipL) * 0.12, knL - (knL - hipL) * 0.08, rot(f, (1, -0.3, 0)))
    coil(knL - unit(knL - anL) * 0.35, knL + unit(anL - knL) * 0.45, 0.42, turns=2.0)  # the knee wired together
    # the right hatchet hand (the risen series' clumsy grip: upside down by the head, the handle jutting forward)
    g = f.J["shoulderR"] + rot(f, (-1.1, -3.0, -5.4))
    h = unit(rot(f, (-0.15, -0.75, 0.6)))
    mr.grip_on(f, R, g, h, rot(f, (1, 0, 0)), pole=(-1, 0.2, -0.4))
    # the short left arm off another body, flung back, wired on at the shoulder
    shL = f.J["shoulderL"]
    wrL = shL + rot(f, (0.9, 2.5, -4.1))
    elL = _ik(shL, wrL, 2.75, 2.45, rot(f, (1, -0.4, 0.2)))
    f.arm(L, elL, wrL, "relaxed", palm=rot(f, (-1, 0, 0)), fwd=unit(wrL - elL))
    sc.capsule(shL, elL, 0.25, 0.21, SHORT, k=0.06)
    sc.sphere(elL - unit(elL - shL) * 0.15, 0.32, SHORT, k=0.06)
    coil(shL - unit(elL - shL) * 0.1, shL + unit(elL - shL) * 0.75, 0.36, turns=3.0)
    # the right forearm snapped and splinted
    elR, wrR = f.J["elbowR"], f.J["wristR"]
    splint(elR + (wrR - elR) * 0.12, wrR - (wrR - elR) * 0.15, rot(f, (0, 0, 1)), r=0.3)
    gp = f.J["gripR"]
    sc.capsule(gp - h * 0.5, gp + h * 5.2, 0.27, 0.24, C["WOOD"], k=0.04, noise=(0.02, 8, 1))        # the haft
    b = unit(rot(f, (-1, 0, 0)) - h * np.dot(rot(f, (-1, 0, 0)), h))
    hd = gp - h * 0.85
    sc.box(hd, (0.95, 0.42, 0.2), 0.08, C["IRON"], axes=(b, h), k=0.04, mat="metal")                  # the head
    sc.box(hd + b * 1.05, (0.22, 0.75, 0.12), 0.05, "#8a8478", axes=(b, h), k=0.03, mat="metal")    # bright edge
    # spare bones jammed in the wrong places: a rib through the ribcage, a stray bone out of the pelvis
    sc.chain([f.t(-2.5, -0.9, 20.4), f.t(-0.8, -0.4, 21.3), f.t(0.9, 0.1, 21.9), f.t(2.6, 0.2, 22.9)],
             [0.13, 0.15, 0.14, 0.1], sk.OLD_BONE, k=0.05)
    pv = f.J["pelvis"]
    sc.capsule(pv + rot(f, (0.7, -0.6, 0.5)), pv + rot(f, (2.1, -1.6, -0.9)), 0.17, 0.15, BORROW, k=0.06)
    sc.sphere(pv + rot(f, (2.2, -1.7, -1.0)), 0.28, BORROW, k=0.06)
    # the skull: cracked across the crown and bound round with wire; the jaw tied back on with twine
    F = H.F
    cen = F(0, -0.1, 0.05)

    def on_skull(pts, lift):
        out = []
        for p in pts:
            d = unit(p - cen)
            q = sc.surface(p + d * 2.0, -d, reach=3.0)
            out.append((q if q is not None else p) + d * lift)
        return out
    jaw = on_skull([F(0, 0.78, -1.12), F(0.45, 0.5, -1.0), F(0.68, 0.12, -0.5), F(0.82, 0.0, 0.2),
                    F(0.55, -0.1, 0.86), F(0.0, -0.12, 1.0), F(-0.55, -0.1, 0.86), F(-0.82, 0.0, 0.2),
                    F(-0.68, 0.12, -0.5), F(-0.45, 0.5, -1.0)], 0.1)
    with sc.dense(2.0):
        sc.chain(jaw + jaw[:1], [0.11] * (len(jaw) + 1), TWINE, k=0.02, sharp=0.95)
        kn_ = jaw[3]
        sc.sphere(kn_, 0.2, TWINE, k=0.02)                                                             # the knot
        sc.chain([kn_, kn_ + H.d(0.2, 0, -1) * 0.5, kn_ + H.d(0.3, -0.2, -1) * 0.9], [0.09, 0.08, 0.06], TWINE,
                 k=0.02)
        ring = on_skull([F(0.86 * np.cos(a), -0.12 + 0.98 * np.sin(a), 0.62 + 0.15 * np.sin(a))
                         for a in np.linspace(0, 2 * np.pi, 26, endpoint=False)], 0.08)
        sc.chain(ring + ring[:1], [0.075] * (len(ring) + 1), WIRE, k=0.015, sharp=0.97)  # wire bound round it
    with sc.detail(0.04):  # the crack across the crown
        crack = [F(0.62, 0.45, 0.6), F(0.4, 0.2, 0.85), F(0.18, 0.05, 0.92), F(0.02, -0.25, 0.96),
                 F(-0.2, -0.4, 0.9), F(-0.35, -0.7, 0.72)]
        sc.daub([p + H.up * 2.0 for p in crack], -H.up, "#2a2218", width=0.08, spacing=0.035, reach=3.0)
    # grave dirt in the joints, moss in the hollows
    rng = np.random.default_rng(111)
    for p, o in ((knR, rot(f, (0, -1, 0.2))), (knL, rot(f, (0, -1, 0.2))), (pv, rot(f, (0, -1, 0.3))),
                 (f.J["ankleR"], rot(f, (0, -1, 0.4)))):
        o = unit(o)
        q = sc.surface(np.asarray(p) + o * 3, -o, reach=4)
        if q is not None:
            _disc(sc, q, o, 0.45, DIRT, 111, near=q, lim=0.8)
    for i, (p, o) in enumerate(((f.t(1.5, 1.3, 23.4), rot(f, (0.3, 1, 0.6))), (pv + rot(f, (0.9, 0.3, 0.8)), Z),
                                (H.p(-0.5, 0.6, 1.0), H.d(-0.3, 0.6, 1)), (anL, rot(f, (0.2, 0.5, 1))),
                                (f.t(-1.0, 1.3, 19.5), rot(f, (-0.4, 1, 0.3))))):
        o = unit(o)
        q = sc.surface(np.asarray(p) + o * 3, -o, reach=4)
        if q is not None:
            for j in range(3):
                sc.sphere(q + o * 0.05 + rng.normal(0, 0.18, 3), rng.uniform(0.16, 0.26), MOSS_[(i + j) % 3], k=0.08,
                          noise=(0.04, 9, 1))
    return f


def _satin_after(fn):
    """Run the model, then repaint its dead skin satin: the rig marks its skin colour "skin" when the figure is made,
    after dead_tone picked it, and the gangs' and the warren's palettes recolour every "skin" paint."""
    @wraps(fn)
    def run(sc):
        out = fn(sc)
        for c in getattr(sc, "_risen_satin", ()):
            sc.material("satin", c)
        return out
    return run


rd_risen, kobold_risen = _satin_after(rd_risen), _satin_after(kobold_risen)

RISEN = {"lg_risen": lg_risen, "sq_risen": sq_risen, "rd_risen": rd_risen, "ma_risen": ma_risen,
         "pa_risen": pa_risen, "ct_risen": ct_risen, "fmr_risen": fmr_risen, "orc_risen": orc_risen,
         "elf_risen": elf_risen, "kobold_risen": kobold_risen, "skel_risen": skel_risen}
