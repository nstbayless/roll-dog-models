"""Line troops: three more ordinary riflemen for each of seven armies, so a unit reads as a group of individuals
rather than clones, and three more fantasy-weapon troopers for the elves. Built only from each army's own body,
kit, face and weapon helpers (like quarterstaffs.py), each in a stance its army doesn't already use.
  lg_rifleman_b/c/d       port-arms charge yelling / working the bolt at the shoulder / squatting in a shell hole
                          hugging his grounded rifle, gas mask on
  rd_rifleman_b/c/d       hip-firing on the move / bawling the gang on, rifle slung up in one fist / thumbing a
                          cartridge into the breech
  ct_rifleman_b/c/d       advancing at the port / working the bolt / brandishing the rifle overhead
  orc_rifleman_b/c/d      standing braced, shouldered / bayonet lunge / roaring and pointing, rifle on the shoulder
  kobold_rifleman_b/c/d   braced aim / ramming a charge down the musket / hip-firing at a scurry
  ma_rifleman_b/c/d, fmr_rifleman_b/c/d (see their docstrings)
  elf_glaive, elf_shield, elf_javelin
Shared pieces: Gun (a weapon's unscaled draw function, heroic scale about its grip and key offsets), gpt (where a
gun point lands after scaling), p0_grip / p0_butt (place a gun by its grip or its butt), two_hands, left_hand,
bolt_hand."""
import numpy as np

from body import R, L, sgn
from scene import unit, perp_frame
from squad import hold, place_hand, KNEEL, KNEEL_DROP
from quarterstaffs import stance, take
from characters2 import mantle
from marines import rot, hip_ready, muzzle_flash, STRIDE, BRACED, LUNGE, CROUCH
from squad import WIDE, AIM, STAND
import raiders as rd
import legion as lg
import cultists as ct
import greenskins as gs
import kobolds as kb
import elfarmy as ea
import marines as mr
import fae
from marines import grip_on as mr_grip_on

Z = np.array([0, 0, 1.0])


# ---------------------------------------------------------------- gun placement
def gframe(d, u):
    d = unit(d)
    u = unit(np.asarray(u, float) - d * np.dot(u, d))
    return d, u, np.cross(d, u)


def grip_of(P0, d, u):
    d, u, _ = gframe(d, u)
    return np.asarray(P0, float) - unit(u - d * 0.25) * 0.85


def p0_grip(G, d, u):
    """P0 (the bore point above the grip) for a gun whose grip is at G."""
    d, u, _ = gframe(d, u)
    return np.asarray(G, float) + unit(u - d * 0.25) * 0.85


def gpt(P0, d, u, off, s):
    """Where the unscaled offset off = (along d, along u, along v) from P0 lands on a gun drawn s-scaled about its
    grip."""
    d, u, v = gframe(d, u)
    G = grip_of(P0, d, u)
    p = np.asarray(P0, float) + d * off[0] + u * off[1] + v * (off[2] if len(off) > 2 else 0.0)
    return G + (p - G) * s


def p0_butt(B, d, u, butt, s):
    """P0 such that the butt (unscaled offset (along d, along u) from P0) of a gun drawn s-scaled lands on B."""
    d, u, _ = gframe(d, u)
    go = -unit(u - d * 0.25) * 0.85
    bo = d * butt[0] + u * butt[1]
    G = np.asarray(B, float) - s * (bo - go)
    return G - go


class Gun:
    """A weapon drawn by draw(sc, P0, d, u, **kw) unscaled; drawn here s-scaled about the grip. butt, fore (the
    handguard point for the support hand), bolt (the bolt or cocking knob) and muzzle are unscaled offsets from
    P0 as (along d, along u[, along v])."""

    def __init__(self, draw, s, butt, fore, bolt, muzzle, girth=0.2):
        self.draw, self.s, self.butt, self.fore, self.bolt, self.muzzle, self.girth = draw, s, butt, fore, bolt, \
            muzzle, girth

    def __call__(self, sc, P0, d, u, **kw):
        d, u, _ = gframe(d, u)
        with sc.scaled(self.s, pivot=grip_of(P0, d, u)):
            self.draw(sc, P0, d, u, **kw)

    def pt(self, P0, d, u, off):
        return gpt(P0, d, u, off, self.s)

    def tip(self, P0, d, u):
        return self.pt(P0, d, u, self.muzzle)

    def shoulder(self, f, d, pocket=None, up=None):
        """P0, d, u with the butt in the right shoulder pocket and the bore along d."""
        d = unit(d)
        u = unit(Z - d * d[2]) if up is None else up
        B = f.J["shoulderR"] + rot(f, (0.45, -0.75, -0.45)) if pocket is None else pocket
        return p0_butt(B, d, u, self.butt, self.s), d, u


def two_hands(f, gun, P0, d, u, poleR=None, poleL=None, fore=None):
    hold(f, P0, d, u, fore=gun.fore if fore is None else fore, scale=gun.s, girth=gun.girth, poleR=poleR,
         poleL=poleL)


def left_hand(f, gun, P0, d, u, pole=(1, 0.2, -1), fore=None, style="grip"):
    """Support hand only, palm up under the handguard."""
    d, u, _ = gframe(d, u)
    p = gun.pt(P0, d, u, (gun.fore if fore is None else fore, 0.0)) - u * gun.girth
    place_hand(f, L, p, np.cross(d, u), u, style, pole=pole)


def bolt_hand(f, gun, P0, d, u, pole=(-1, 0.3, -0.6), hint=None):
    """Right fist closed round the bolt (or cocking) knob, pulling it back."""
    d, u, v = gframe(d, u)
    k = gun.pt(P0, d, u, gun.bolt)
    rd.hold_shaft(f, R, k, v, d if hint is None else hint, pole=pole)
    return k


def legs_of(drop, w, spec, female=False):
    return stance(drop, w, spec, female=female)


# ---------------------------------------------------------------- legion
LG_RIFLE = Gun(lambda sc, P0, d, u, **kw: lg.rifle(sc, P0, d, u, T=lg.RIFLE_T, **kw), 1.0, (-4.1, -0.9), 2.6,
               (0.15, 0.0, 0.82 * lg.RIFLE_T), (8.6, 0.0))


def lg_rifleman_b(sc):
    """Going over the top at a trot: rifle carried at the port across his chest, bayonet fixed, mouth wide in a
    yell; helmet on, canteen and satchel bouncing."""
    f = lg.soldier(sc, 81, legs=STRIDE, drop=1.2, lean=0.24, twist=0.25, head_turn=-0.2, head_tilt=-0.1, skin=2)
    lg.dress_body(sc, f, cross_strap=False)
    G = f.t(-1.1, -3.1, 18.6)
    d = unit(rot(f, (0.62, -0.12, 0.78)))
    u = rot(f, (0, -1, 0))
    P0 = p0_grip(G, d, u)
    two_hands(f, LG_RIFLE, P0, d, u, poleR=(-1, 0.4, -0.6), poleL=(1, -0.2, -1), fore=2.8)
    lg.dress_arms(sc, f)
    LG_RIFLE(sc, P0, d, u, bayonet=True)
    lg.helmet(sc, f)
    ea.mouth_open(sc, f, w=0.42, h=0.34)
    lg.canteen(sc, f)
    lg.satchel(sc, f)
    return f


def lg_rifleman_c(sc):
    """Between shots: stood square and braced, the rifle still in the shoulder but his cheek lifted off it, right
    hand snapping the bolt back, eyes on the target; peaked cap, a heavy moustache."""
    f = lg.soldier(sc, 82, legs=BRACED, drop=0.8, lean=0.06, twist=-0.6, head_turn=0.05, head_tilt=0.12, skin=4)
    lg.dress_body(sc, f, breeches=0.6)
    P0, d, u = LG_RIFLE.shoulder(f, rot(f, (0.05, -1, -0.08)))
    left_hand(f, LG_RIFLE, P0, d, u, pole=(0.6, -0.2, -1), fore=2.2)
    bolt_hand(f, LG_RIFLE, P0, d, u, pole=(-1, 0.6, -0.5))
    lg.dress_arms(sc, f)
    LG_RIFLE(sc, P0, d, u)
    lg.cap(sc, f, hair_style=None)
    f.beard("moustache", lg.C["HAIR"])
    lg.holster(sc, f)
    return f


def lg_rifleman_d(sc):
    """Squatting low in a shell hole while the gas rolls over: rifle butt grounded between his boots and leant out
    ahead of him, muzzle away from his face, both fists hugging the handguard, gas mask on, the helmet turned up
    toward the shelling."""
    drop = 6.2
    legs = legs_of(drop, 1.0, (((-2.3, -1.6, 4.1), (-1, -1, 0.3), (-0.4, -1, 0)),
                               ((2.4, -1.0, 4.1), (1, -1, 0.3), (0.45, -1, 0))))
    f = lg.soldier(sc, 83, legs=legs, drop=drop, lean=0.3, twist=0.0, head_turn=0.35, head_tilt=-0.25, skin=1)
    lg.dress_body(sc, f, cross_strap=True)
    d = unit((0.18, -0.26, 1.0))   # leant forward and out to his left, the muzzle well clear of the mask
    u = unit(np.cross(d, (1.0, 0, 0)))
    u = u if u[1] > 0 else -u     # the rifle's top faces him
    B = np.array([-1.3, -4.4, 3.25])
    P0 = p0_butt(B, d, u, LG_RIFLE.butt, LG_RIFLE.s)
    g1 = LG_RIFLE.pt(P0, d, u, (4.8, -0.25))
    g2 = LG_RIFLE.pt(P0, d, u, (6.1, -0.1))
    print(f"  lg_d grips z {g1[2]:.1f} {g2[2]:.1f}, shoulders z {f.J['shoulderR'][2]:.1f}")
    take(f, g1, g2, poleR=(-1, -0.3, -0.6), poleL=(1, -0.3, -0.6), flipR=False, flipL=False)
    lg.dress_arms(sc, f)
    LG_RIFLE(sc, P0, d, u)
    lg.helmet(sc, f)
    f.hair("short", lg.C["HAIR"])
    lg.gas_mask(sc, f)
    return f


# ---------------------------------------------------------------- raiders
RD_RIFLE = Gun(lambda sc, P0, d, u, **kw: rd.long_rifle(sc, P0, d, u, length=7.6, stock=3.1, scope=kw.pop("scope", False),
                                                        **kw),
               1.3, (-3.12, -0.32), 2.8, (0.05, -0.15, 0.8), (8.2, 0.0))


def rd_rifleman_b(sc):
    """Charging through the dust firing from the hip, the scrap rifle bucking and flashing, teeth bared; red
    mohawk, war paint, a spiked tyre pauldron and a studded cut over a bare chest."""
    from fillers import _raider_legs
    K = rd.K
    f = rd.raider(sc, 84, "#c48a62", legs=STRIDE, build="muscular", drop=1.3, lean=0.3, twist=0.4, head_turn=-0.2,
                  head_tilt=0.05)
    _raider_legs(sc, f, K["CLOTH"])
    f.torso(chest=False)
    rd.bare_chest(sc, f)
    rd.biker_cut(sc, f, K["LEATHER"], open_=1.3)
    f.belt(17.4, K["LEATHER_DK"], K["CHROME"], thick=0.38)
    P0, d, u = hip_ready(f, pitch=0.1)
    P0 = P0 + np.array([0, 0, 0.8])
    two_hands(f, RD_RIFLE, P0, d, u, poleR=(-1, 0.3, -0.8), poleL=(1, 0.2, -1))
    rd.tyre_pauldron(sc, f, L, spikes=True)
    rd.spiked_band(sc, f, R, at=0.3, n=5)
    for sd in (R, L):
        f.wraps(sd, K["CLOTH"], 0.5)
    RD_RIFLE(sc, P0, d, u)
    muzzle_flash(sc, RD_RIFLE.tip(P0, d, u), d, 84)
    f.head()
    rd.knit_brows(sc, f, "#3a1a10", 1.0)
    rd.war_paint(sc, f, "#8a1a14")
    rd.bared_teeth(sc, f, gape=0.35)
    rd.mohawk(sc, f, "#9a2a1a", 1.2)
    return f


def rd_rifleman_c(sc):
    """Bawling the gang on: wide-legged, the rifle hoisted high in one fist by its fore-end, the other arm flung
    out ahead; bald, a full black beard, goggles up on the brow, a road-sign pauldron and a cartridge bandolier."""
    from fillers import _raider_legs
    K = rd.K
    f = rd.raider(sc, 85, "#6e4a32", legs=WIDE, build="heavy", drop=0.6, lean=-0.1, twist=0.3, head_turn=-0.15,
                  head_tilt=-0.15)
    _raider_legs(sc, f, "#4a4438")
    f.torso(chest=False)
    f.shirt("#5a4e40", thick=0.2, noise=(0.06, 4, 0))
    rd.biker_cut(sc, f, K["LEATHER_DK"], open_=1.0, lapel=rd.CLUB)
    rd.bandolier(sc, f, side=1)
    f.belt(17.4, K["LEATHER_DK"], K["SCRAP"], thick=0.4)
    d = unit(rot(f, (-0.18, 0.12, 1.0)))
    u = rot(f, (0.2, -1, 0))
    k = f.J["shoulderR"] + rot(f, (-1.5, -1.6, 4.4))
    rd.hold_shaft(f, R, k, d, rot(f, (1, 0, 0)), pole=(-1, 0.3, -0.4))
    fore = (RD_RIFLE.fore + 0.2, -0.22)
    P0 = k - (gpt(np.zeros(3), d, u, fore, RD_RIFLE.s))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (0.6, -6.1, 1.4)), rot(f, (0.1, -1, 0.2)), rot(f, (-1, 0, 0.1)),
               "open", pole=(1, 0.2, -1))
    for sd in (R, L):
        f.sleeve(sd, "#5a4e40", thick=0.2, to=0.55, noise=(0.06, 4, 0))
    rd.spiked_band(sc, f, R, at=0.35, n=5)
    rd.wraps(sc, f, L, K["LEATHER"])
    RD_RIFLE(sc, P0, d, u)
    f.head()
    f.brows("#1a1210", 1.3)
    f.beard("full", "#1a1210")
    ea.mouth_open(sc, f, w=0.4, h=0.32)
    rd.goggles(sc, f, on_eyes=False)
    return f


def rd_rifleman_d(sc):
    """Reloading on her feet: weight on one hip, the rifle tucked under her right arm, muzzle up, thumbing a fresh
    round into the open breech and watching it go in; a long dust coat, a bandana over her hair, goggles down."""
    from fillers import _raider_legs
    K = rd.K
    f = rd.raider(sc, 86, "#d8a888", legs=AIM, build="slim", female=True, drop=0.5, lean=0.1, twist=0.15,
                  head_turn=0.25, head_tilt=0.45, roll=0.05)
    _raider_legs(sc, f, "#5a5040")
    f.torso(chest=False)
    f.shirt("#7a6a52", thick=0.2, noise=(0.06, 4, 0))
    rd.duster(sc, f, "#8a7656", hem=7.5)
    mantle(sc, f, "#8a7656", thick=0.24)
    f.belt(17.4, K["LEATHER_DK"], K["SCRAP"], thick=0.32)
    d = unit(rot(f, (0.45, -1, 0.55)))
    u = unit(rot(f, (-0.3, 0.2, 1)))
    B = f.t(-2.6, 0.9, 18.6)
    P0 = p0_butt(B, d, u, RD_RIFLE.butt, RD_RIFLE.s)
    left_hand(f, RD_RIFLE, P0, d, u, pole=(1, 0.2, -1), fore=2.6)
    _, u_, v_ = gframe(d, u)
    port = RD_RIFLE.pt(P0, d, u, (0.7, 0.45, 0.0))
    place_hand(f, R, port + u_ * 0.25, -u_ + d * 0.3, -v_, "grip", pole=(-1, 0.5, -0.4))
    g = f.J["gripR"]
    sc.capsule(g + f.J["gripaxisR"] * 0.25, port + u_ * 0.05, 0.16, 0.14, K["BRASS"], k=0.03, mat="metal")  # the round
    for sd in (R, L):
        f.sleeve(sd, "#8a7656", thick=0.22, to=0.8, noise=(0.05, 4, 0))
    rd.hubcap_pauldron(sc, f, L, spike=False)
    rd.bandolier(sc, f, side=-1, w=0.8)
    RD_RIFLE(sc, P0, d, u)
    f.head()
    f.brows("#2a1a12", 0.8)
    f.hair("braid", "#2a1a12")
    rd.bandana(sc, f, "#3a5a6a")
    rd.goggles(sc, f, on_eyes=True)
    return f


# ---------------------------------------------------------------- cultists
CT_RIFLE = Gun(lg.rifle, ct.WS, (-4.1, -0.9), 2.7, (0.15, 0.0, 0.82), (8.6, 0.0), girth=0.25)


def ct_rifleman_b(sc):
    """Pacing forward in step with the chant, rifle carried at the port across the chest, bayonet fixed, the
    masked face turned to the next rank."""
    drop = 1.0
    legs = legs_of(drop, 1.0, (((-2.0, 2.9, 4.1), (-0.3, -1, 0.1), (-0.25, -1, 0)),
                               ((2.0, -2.9, 4.1), (0.3, -1, 0.2), (0.2, -1, 0))))
    f = ct.cultist(sc, 87, legs, drop=drop, lean=0.12, twist=0.2, head_turn=-0.45, head_tilt=0.05)
    G = f.t(-1.2, -3.2, 18.4)
    d = unit(rot(f, (0.62, -0.12, 0.78)))
    u = rot(f, (0, -1, 0))
    P0 = p0_grip(G, d, u)
    two_hands(f, CT_RIFLE, P0, d, u, poleR=(-1, 0.4, -0.6), poleL=(1, -0.2, -1))
    CT_RIFLE(sc, P0, d, u, bayonet=True)
    ct.finish(sc, f)
    return f


def ct_rifleman_c(sc):
    """Rocked back on planted feet, firing almost straight up at something circling overhead, the brass face
    plate tipped to the sky and the muzzle flashing."""
    drop = 0.9
    legs = legs_of(drop, 1.0, (((-2.6, 1.6, 4.1), (-0.6, -1, 0.1), (-0.4, -1, 0)),
                               ((2.4, -2.2, 4.1), (0.4, -1, 0.2), (0.3, -1, 0))))
    f = ct.cultist(sc, 88, legs, drop=drop, lean=-0.22, twist=-0.35, head_turn=0.0, head_tilt=-0.35,
                   build="heavy")
    P0, d, u = CT_RIFLE.shoulder(f, unit(rot(f, (0.05, -0.75, 0.95))))
    two_hands(f, CT_RIFLE, P0, d, u, poleR=(-1, 0.3, -0.6), poleL=(0.6, -0.4, -1))
    CT_RIFLE(sc, P0, d, u)
    muzzle_flash(sc, CT_RIFLE.tip(P0, d, u), d, 88)
    ct.finish(sc, f, kind="brass")
    return f


def ct_rifleman_d(sc):
    """Zealot on planted feet holding her rifle out before her in both hands, muzzle raised high toward the enemy
    like a relic shown to the faithful, the masked face lifted a little as she chants the next verse."""
    drop = 0.8
    legs = legs_of(drop, 1.0, (((-2.3, 0.9, 4.1), (-0.5, -1, 0.1), (-0.4, -1, 0)),
                               ((2.2, -1.1, 4.1), (0.4, -1, 0.1), (0.3, -1, 0))))
    f = ct.cultist(sc, 89, legs, drop=drop, lean=-0.04, twist=0.15, head_turn=0.1, head_tilt=-0.12,
                   female=True, build="avg")
    G = f.t(-1.3, -3.0, 18.6)  # right fist before the belly
    d = unit(rot(f, (0.35, -0.7, 0.62)))  # muzzle up and well forward, clear of her mask
    u = rot(f, (0, -1, 0))
    u = unit(u - d * np.dot(u, d))
    P0 = p0_grip(G, d, u)
    two_hands(f, CT_RIFLE, P0, d, u, poleR=(-1, 0.4, -0.6), poleL=(1, -0.2, -1))
    CT_RIFLE(sc, P0, d, u)
    ct.finish(sc, f)
    return f


# ---------------------------------------------------------------- orcs
ORC_RIFLE = Gun(gs._war_rifle, gs.WS, (-3.15, -0.28), 2.6, (0.5, -0.15, 0.85), (5.75, 0.0), girth=0.45)


def orc_rifleman_b(sc):
    """Stood tall and square to the target, war rifle with a lashed-on brass scope tucked hard into the shoulder,
    squinting down it; mohawk, eye-band paint, a snarl."""
    drop = 0.7
    legs = legs_of(drop, 1.14, (((-2.6, 1.0, 4.1), (-0.5, -1, 0.1), (-0.45, -1, 0)),
                                ((2.4, -1.6, 4.1), (0.4, -1, 0.1), (0.25, -1, 0))))
    f = gs.orc_body(sc, 90, legs, drop=drop, lean=0.02, twist=-0.4, head_turn=0.0, head_tilt=0.18)
    gs.orc_kit(sc, f)
    P0, d, u = ORC_RIFLE.shoulder(f, unit(rot(f, (0.0, -1, 0.02))))
    two_hands(f, ORC_RIFLE, P0, d, u, poleR=(-1, 0.5, -0.4), poleL=(0.6, -0.2, -1))
    ORC_RIFLE(sc, P0, d, u, scope=True)
    gs.orc_arms(sc, f)
    gs.orc_face(sc, f, hair="mohawk", paint="eyes", mouth="snarl")
    return f


def orc_rifleman_c(sc):
    """Bayonet charge: lunging in low, the war rifle rammed forward from the hip to drive the sawtooth bayonet
    home, horned iron helm, mouth wide in a roar."""
    f = gs.orc_body(sc, 91, LUNGE, drop=2.0, lean=0.36, twist=0.2, head_turn=-0.1, head_tilt=-0.1, build="heavy")
    gs.orc_kit(sc, f, flap=True)
    G = f.J["shoulderR"] + rot(f, (1.1, -3.4, -3.6))
    d = unit(rot(f, (0.12, -1, 0.1)))
    u = Z
    P0 = p0_grip(G, d, u)
    two_hands(f, ORC_RIFLE, P0, d, u, poleR=(-1, 0.5, -0.6), poleL=(1, 0.2, -1))
    ORC_RIFLE(sc, P0, d, u)
    gs.orc_arms(sc, f)
    gs.orc_face(sc, f, hair=None, helm="horned", paint="claw", mouth="roar", tusk=1.2)
    return f


def orc_rifleman_d(sc):
    """Roaring the mob on: the war rifle carried up on his right shoulder by its grip, the left arm thrown out
    ahead with a clawed finger pointing; topknot, a braided beard, a trophy skull at the belt."""
    drop = 0.6
    legs = legs_of(drop, 1.14, (((-2.8, 1.8, 4.1), (-0.6, -1, 0.1), (-0.5, -1, 0)),
                                ((2.6, -2.4, 4.1), (0.5, -1, 0.2), (0.35, -1, 0))))
    f = gs.orc_body(sc, 92, legs, drop=drop, lean=0.12, twist=0.3, head_turn=-0.3, head_tilt=-0.1)
    gs.orc_kit(sc, f, plate=False)
    d = unit(rot(f, (-0.4, 0.3, 1.0)))
    u = unit(rot(f, (0, 1.0, -0.3)))
    u = unit(u - d * np.dot(u, d))
    G = f.J["shoulderR"] + rot(f, (-0.9, -1.5, -0.6))
    P0 = p0_grip(G, d, -u)
    hold(f, P0, d, -u, left=False, poleR=(-1, 0.2, -1))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (0.3, -6.2, 1.6)), rot(f, (0.05, -1, 0.25)), rot(f, (0, 0, -1)),
               "open", pole=(1, 0.2, -1))
    ORC_RIFLE(sc, P0, d, -u)
    gs.orc_arms(sc, f)
    gs.trophy_skulls(sc, f, n=1, side=R)
    gs.orc_face(sc, f, hair="topknot", paint="claw", mouth="roar", beard="braided")
    return f


# ---------------------------------------------------------------- kobolds
KB_MUSKET = Gun(kb._musket, kb.WS, (-3.6, -0.85), 2.6, (0.0, 0.6, 0.32), (6.4, 0.0), girth=0.24)


def kobold_rifleman_b(sc):
    """Stood up straight on his toes to see over the others, musket shouldered and laid on target, tail stuck
    out stiff behind for balance; lamp cap."""
    seed = 93
    kb.kb_base(sc, seed)
    with sc.scaled(kb.KS):
        legs = legs_of(0.4, 1.0, (((-2.2, 0.9, 4.1), (-0.5, -1, 0.1), (-0.4, -1, 0)),
                                  ((2.0, -1.4, 4.1), (0.4, -1, 0.1), (0.25, -1, 0))))
        f = kb.kobold(sc, seed, legs, drop=0.4, lean=0.05, twist=-0.5, turn=0.0, tilt=0.18, build="avg",
                      kit=dict(pouches=3, coil=False))
        P0, d, u = KB_MUSKET.shoulder(f, kb.aim(f, 0.0, 0.03), pocket=f.J["shoulderR"] + rot(f, (0.5, -0.8, -0.35)))
        two_hands(f, KB_MUSKET, P0, d, u, poleR=(-1, 0.5, -0.4), poleL=(0.6, -0.2, -1))
        KB_MUSKET(sc, P0, d, u)
        kb.uniform(sc, f)
        kb.cap(sc, f, "lamp", seed=seed)
    return kb.finish(sc, f)


def kobold_rifleman_c(sc):
    """Reloading the long way: musket stood upright with its butt on the floor, one claw steadying the barrel and
    the other ramming the charge down the dragon-snout muzzle, peering in to watch it go; candle cap."""
    seed = 94
    kb.kb_base(sc, seed)
    with sc.scaled(kb.KS):
        f = kb.kobold(sc, seed, kb.IDLE, drop=0.6, lean=0.1, twist=0.25, turn=0.15, tilt=0.45, build="avg",
                      female=True, kit=dict(pouches=4))
        d = unit(rot(f, (-0.15, -0.2, 1.0)))  # leant out forward and to its right: the muzzle clears the head
        u = unit(rot(f, (0, 1, 0)))
        u = unit(u - d * np.dot(u, d))
        B = rot(f, (1.4, -4.4, 0)) + np.array([0, 0, 3.4])
        P0 = p0_butt(B, d, u, KB_MUSKET.butt, KB_MUSKET.s)
        mz = KB_MUSKET.tip(P0, d, u)
        gL = KB_MUSKET.pt(P0, d, u, (6.2, 0.0))
        print(f"  kb_c muzzle z {mz[2]:.1f}, left grip z {gL[2]:.1f}")
        from pikemen import grip
        grip(f, L, gL, d, flip=False, pole=(1, -0.2, -0.8))
        top = mz + d * 4.2
        grip(f, R, top, d, flip=True, pole=(-1, 0.2, -0.6))
        sc.capsule(mz - d * 1.5, top + d * 0.9, 0.2, None, kb.K["IRON_LT"], k=0.03, mat="metal")  # ramrod
        sc.sphere(top + d * 1.0, 0.3, kb.K["IRON_LT"], k=0.04, mat="metal")
        KB_MUSKET(sc, P0, d, u)
        kb.uniform(sc, f)
        kb.cap(sc, f, "candle", seed=seed)
    return kb.finish(sc, f)


def kobold_rifleman_d(sc):
    """Hunkered behind a boulder, the musket laid across the top of it and shouldered, only the cap, the eyes and
    the muzzle showing over the rock; a lit candle cap and a satchel."""
    seed = 95
    kb.kb_base(sc, seed)
    with sc.scaled(kb.KS):
        f = kb.kobold(sc, seed, kb.CROUCH, drop=4.6, lean=0.42, twist=0.3, turn=-0.05, tilt=0.15, build="muscular",
                      kit=dict(pouches=2, satchel=True))
        P0, d, u = KB_MUSKET.shoulder(f, kb.aim(f, 0.0, -0.06), pocket=f.J["shoulderR"] + rot(f, (0.5, -0.8, -0.35)))
        two_hands(f, KB_MUSKET, P0, d, u, poleR=(-1, 0.5, -0.4), poleL=(0.6, -0.2, -1))
        KB_MUSKET(sc, P0, d, u)
        rest = KB_MUSKET.pt(P0, d, u, (KB_MUSKET.fore + 1.2, -0.3))
        top = rest[2] - 0.35
        rz = (top - 3.0) / 2 + 0.6
        c = np.array([rest[0], rest[1], top - rz])
        X = unit(rot(f, (1, 0, 0)))
        yaw = float(np.arctan2(X[1], X[0]))
        # the boulder (figure part: it shapes the silhouette): an angular, split slab of rock with a flat top for the
        # musket, a fallen chunk against its flank and a wedge of scree at its foot
        kb.rock_block(sc, c, (4.4, 2.6, rz), seed=1, yaw=yaw, chips=5, flat=True)
        kb.rock_block(sc, c + rot(f, (3.9, 0.9, -rz * 0.45)), (2.1, 1.7, rz * 0.55), seed=2, yaw=yaw + 0.5)
        kb.rock_block(sc, c + rot(f, (-3.6, -0.6, -rz * 0.7)), (1.5, 1.2, rz * 0.3), seed=3, yaw=yaw - 0.7)
        kb.uniform(sc, f)
        kb.cap(sc, f, "candle", seed=seed, mouth="snarl")
    with sc.part("base"):  # loose rock and scree strewn about the tunnel floor
        for i, (x, y, hx, hy, hz, a) in enumerate(((6.8, 3.6, 1.3, 1.0, 0.8, 0.4), (-7.0, 2.8, 1.1, 0.9, 0.7, 1.3),
                                                    (3.0, 7.6, 0.9, 0.7, 0.55, 2.2), (-3.6, 7.2, 0.7, 0.6, 0.45, 0.2),
                                                    (8.2, -1.8, 0.7, 0.55, 0.45, 2.8), (-8.0, -3.4, 0.8, 0.6, 0.5, 1.9),
                                                    (5.2, 6.4, 0.45, 0.4, 0.3, 0.9), (-5.6, 5.6, 0.4, 0.35, 0.28, 2.5))):
            kb.rock_block(sc, (x, y, 3.0 + hz * 0.6), (hx, hy * 0.8, hz * 1.1), seed=10 + i, yaw=a, chips=4)
    return kb.finish(sc, f)


# ---------------------------------------------------------------- elves: three more fantasy-weapon troopers
def glaive(sc, a, b, edge, L=6.4):
    """Elven glaive: a pale shaft with silver rings from a to b, a silver socket, and a long curved single-edged
    blade beyond b, its back (and a short back-spike) facing -edge."""
    E = ea.E
    d = unit(b - a)
    e = unit(edge - d * np.dot(edge, d))
    Ls = np.linalg.norm(b - a)
    sc.capsule(a, b, 0.34, 0.36, E["WOOD"], k=0.03, noise=(0.01, 9, 1))
    for t in (0.04, 0.3, 0.33, 0.62, 0.65):
        sc.torus(a + (b - a) * t, d, 0.37, 0.09, colour=E["SILVER"], k=0.02, mat="metal")
    sc.capsule(a - d * 0.6, a + d * 0.2, 0.3, 0.38, E["SILVER"], k=0.04, mat="metal")        # butt spike
    sc.capsule(b - d * 0.8, b + d * 0.8, 0.44, 0.4, E["SILVER"], k=0.04, mat="metal")         # socket
    for s_ in (-1, 1):  # crescent langets
        sc.chain([b + d * 0.6, b + d * 0.7 + e * s_ * 0.8, b + d * 1.3 + e * s_ * 1.1], [0.2, 0.15, 0.06],
                 E["SILVER"], k=0.04)
    for t in np.arange(0.9, L, 0.2):  # the blade, curving toward the edge side
        c = b + d * t + e * 0.025 * t * t
        tan = unit(d + e * 0.05 * t)
        bt = unit(e - tan * np.dot(e, tan))
        w = 0.72 - 0.05 * t
        sc.box(c + bt * 0.2, (w, 0.24, 0.08), 0.04, E["STEEL"], axes=(bt, tan), k=0.05, sharp=1.0, mat="metal")
    tip = b + d * L + e * 0.025 * L * L
    sc.capsule(b + d * (L - 0.3) + e * 0.025 * (L - 0.3) ** 2, tip + unit(d + e * 0.4) * 0.9, 0.12, 0.02, E["STEEL"],
               k=0.04, mat="metal")
    sc.capsule(b + d * 1.2 - e * 0.3, b + d * 1.6 - e * 1.3, 0.2, 0.04, E["SILVER"], k=0.04, mat="metal")  # back spike
    spine = [b + d * t + e * 0.025 * t * t - unit(e - unit(d + e * 0.05 * t) * 0.05 * t) * 0.05 for t in
             np.arange(1.0, L - 0.6, 0.8)]
    sc.chain(spine, [0.06] * len(spine), E["SILVER_DK"], k=0.02)


def elf_glaive(sc):
    """Glaive-dancer stepping through a low sweep: the long curved blade swung round at knee height on her left,
    the short butt riding up in front of the right shoulder, weight sinking onto the front foot; plumed helm."""
    seed = 96
    drop = 2.2
    legs = legs_of(drop, 0.88, (((-3.4, 3.2, 4.1), (-0.8, -1, 0.1), (-0.6, -0.8, 0)),
                                ((3.0, -3.4, 4.1), (0.6, -1, 0.3), (0.55, -0.85, 0))), female=True)
    f = ea.elf(sc, seed, legs, drop=drop, lean=0.22, twist=0.55, head_turn=-0.35, head_tilt=0.12, female=True,
               build="slim", hem=7.5)
    h = unit(rot(f, (0.55, -0.62, -0.55)))
    gR = f.J["shoulderR"] + rot(f, (1.4, -3.6, -2.4))    # far enough forward that the butt clears the shoulder
    gL = gR + h * 4.4
    take(f, gR, gL, poleR=(-1, 0.4, -0.6), poleL=(1, -0.1, -1), flipR=False, flipL=False)
    a, b = gR - h * 3.0, gL + h * 4.2
    print(f"  elf glaive butt clearance from shoulder {np.linalg.norm(a - f.J['shoulderR']):.1f}")
    ea.finish(sc, f, seed, plume=ea.E["IVORY"], cloak_="short")
    glaive(sc, a, b, rot(f, (0, -0.4, -1)), L=6.4)
    print(f"  elf glaive tip z {(b + h * 6.4)[2]:.1f}")
    return f


def leaf_shield(sc, c, n, up, w=2.5, h=4.6):
    """Tall leaf-shaped shield: an ivory face drawn to a point at the bottom, silver rim and midrib, the crescent
    on it; facing n."""
    E = ea.E
    n = unit(n)
    up = unit(np.asarray(up, float) - n * np.dot(up, n))
    x = np.cross(up, n)
    rim = []
    for t in np.linspace(0, 2 * np.pi, 33):
        yv = np.cos(t)
        width = w * np.sin(t) * (0.55 + 0.45 * np.sqrt(max(0.0, (1 + yv) / 2)))
        rim.append(c + up * h * yv + x * width - n * 0.25 * (1 - abs(np.sin(t))))
    sc.ellipsoid(c + up * 0.4, (w * 0.95, 0.2, h * 0.92), E["IVORY"], axes=(x, n), k=0.05)
    sc.ellipsoid(c - up * h * 0.45, (w * 0.62, 0.2, h * 0.58), E["IVORY"], axes=(x, n), k=0.3)
    sc.chain(rim, [0.18] * len(rim), E["SILVER"], k=0.04, mat="metal")
    sc.capsule(c + up * (h - 0.3) + n * 0.15, c - up * (h - 0.4) + n * 0.15, 0.12, None, E["SILVER_DK"], k=0.03)
    ea.crescent(sc, c + up * 1.0 + n * 0.3, n, up=up, size=0.9, colour=E["NIGHT"])
    return x


def elf_shield(sc):
    """Shield-bearer of the line: advancing behind a tall leaf-shaped shield on the left forearm, the moon-blade
    drawn back high over the shield's rim for a downward thrust; closed-cheek helm and full cloak."""
    seed = 97
    drop = 1.3
    legs = legs_of(drop, 1.0, (((-2.6, 2.2, 4.1), (-0.5, -1, 0.1), (-0.4, -1, 0)),
                               ((2.5, -3.2, 4.1), (0.4, -1, 0.3), (0.3, -1, 0))))
    f = ea.elf(sc, seed, legs, drop=drop, lean=0.12, twist=-0.3, head_turn=0.25, head_tilt=0.05, build="avg")
    sh = f.J["shoulderL"]
    el = sh + rot(f, (0.6, -1.7, -3.2))
    wr = el + rot(f, (-2.6, -1.4, 0.7))
    f.arm(L, el, wr, "fist", palm=rot(f, (0, 1, 0)), fwd=unit(wr - el))
    n = unit(rot(f, (0.2, -1, 0.05)))
    h = unit(rot(f, (0.15, -1, -0.35)))
    gR = f.J["shoulderR"] + rot(f, (-0.6, 0.9, 3.9))
    mr_grip_on(f, R, gR, h, rot(f, (1, 0.2, 0)), pole=rot(f, (-1, 0.4, -0.2)))
    ea.finish(sc, f, seed, cloak_=True)
    c = el + (wr - el) * 0.5 + n * 0.85 + np.array([0, 0, -0.4])
    leaf_shield(sc, c, n, (0, 0, 1), w=2.5, h=4.7)
    for t in (0.25, 0.75):  # arm straps
        p = el + (wr - el) * t
        sc.capsule(p, p + n * 0.8, 0.22, None, ea.E["LEATHER"], k=0.06)
    ea.moon_blade(sc, f.J["gripR"], h, rot(f, (0, 0, -1)), L=8.0)
    return f


def javelin(sc, a, b, E):
    """Ash javelin: slim shaft from a to b with a leaf-shaped steel head at b, a leather grip binding."""
    d = unit(b - a)
    u, _ = perp_frame(d)
    sc.capsule(a, b, 0.24, 0.22, E["WOOD"], k=0.03)
    sc.ellipsoid(b + d * 1.1, (0.55, 1.5, 0.12), E["STEEL"], axes=(u, d), k=0.04, sharp=1.0, mat="metal")
    sc.capsule(b - d * 0.3, b + d * 0.5, 0.28, 0.22, E["SILVER"], k=0.03, mat="metal")
    sc.capsule(a - d * 0.2, a + d * 0.3, 0.2, 0.26, E["SILVER"], k=0.03)


def elf_javelin(sc):
    """Skirmisher at full stretch for a throw: javelin drawn back high over the right shoulder, the left arm
    reaching out ahead to sight along, weight on the back foot; three more javelins in a case on her back,
    bare-headed with a circlet and a short cloak."""
    seed = 98
    E = ea.E
    drop = 1.1
    legs = legs_of(drop, 0.88, (((-2.8, 2.4, 4.1), (-0.7, -1, 0.1), (-0.7, -0.7, 0)),
                                ((2.4, -3.6, 4.1), (0.5, -1, 0.3), (0.2, -1, 0))), female=True)
    f = ea.elf(sc, seed, legs, drop=drop, lean=-0.1, twist=-0.6, head_turn=0.5, head_tilt=-0.05, female=True,
               build="slim", hem=8.0)
    h = unit(rot(f, (0.05, -1, 0.28)))
    gR = f.J["shoulderR"] + rot(f, (-0.9, 2.0, 1.6))
    mr_grip_on(f, R, gR, h, rot(f, (0, 0, -1)), pole=rot(f, (-0.6, 0.6, -1)))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (-0.2, -6.0, 1.3)), rot(f, (0, -1, 0.15)), rot(f, (-1, 0, 0)), "open",
               pole=(1, 0.2, -1))
    ea.finish(sc, f, seed, head="bare", cloak_="short", tab=True)
    javelin(sc, gR - h * 5.0, gR + h * 7.5, E)
    # javelin case on the back, slung over the cloak with its mouth at the left shoulder, clear of the throwing
    # hand drawn back past the right one: each end sits on the cloak's surface, probed from behind
    bk = rot(f, (0, 1, 0))
    ends = []
    for x, z, r_ in ((-1.5, 16.9, 0.79), (1.5, 22.4, 0.78)):  # (the lower end above the cloak's flared hem; the
        q = sc.surface(f.t(x, 9.0, z), -bk, reach=9)          # upper one bedded a touch into the cloth it lies on)
        ends.append((q if q is not None else f.t(x, 3.0, z)) + bk * r_)
    q0, q1 = ends
    sc.capsule(q0, q1, 0.75, 0.85, E["LEATHER"], k=0.05)
    sc.torus(q1, unit(q1 - q0), 0.85, 0.12, colour=E["SILVER"], k=0.03)
    dq = unit(q1 - q0)
    for i, off in enumerate((rot(f, (0.35, 0, 0)), rot(f, (-0.3, 0.2, 0)), rot(f, (0, -0.3, 0)))):
        b0 = q1 - dq * 4.0 + off
        javelin(sc, b0, q1 + dq * (3.2 + 0.4 * i) + off, E)
    strap_a, strap_b = f.t(2.2, -1.0, 23.4), f.t(-2.0, -1.4, 17.0)
    sc.capsule(strap_a, strap_b, 0.18, None, E["LEATHER"], k=0.06)
    return f


# ---------------------------------------------------------------- marines
MA_RIFLE = Gun(mr._mr_rifle, mr.WS, (-3.15, -0.25), 2.6, (0.7, 0.55, 0.0), (5.2, 0.0), girth=0.2)


def ma_rifleman_b(sc):
    """Mid-reload in the open: rifle swung up across the chest by its pistol grip, eyes down on it, the support
    palm slapping a fresh magazine home from below; helmet with the HUD monocle, rolled sleeves."""
    drop = 0.8
    legs = legs_of(drop, 1.14, (((-2.4, 1.2, 4.1), (-0.5, -1, 0.1), (-0.45, -1, 0)),
                                ((2.3, -1.8, 4.1), (0.4, -1, 0.15), (0.3, -1, 0))))
    f = mr.marine(sc, 99, legs, drop=drop, lean=0.12, twist=0.2, head_turn=0.25, head_tilt=0.5)
    G = f.J["shoulderR"] + rot(f, (1.5, -3.0, -2.6))
    d = unit(rot(f, (0.45, -0.7, 0.55)))
    u = unit(rot(f, (-0.4, 0.0, 1.0)))
    d, u, v = gframe(d, u)
    P0 = p0_grip(G, d, u)
    hold(f, P0, d, u, left=False, poleR=(-1, 0.3, -0.8))
    mag = MA_RIFLE.pt(P0, d, u, (0.95, -1.75))
    place_hand(f, L, mag - u * 0.35, unit(np.cross(d, u) * -1 + d * 0.2), u, "open", pole=(1, 0.2, -1))
    MA_RIFLE(sc, P0, d, u)
    mr.finish(sc, f, 99, rolled=True, web_kw=dict(pouches=4, grenades=1))
    return f


def ma_rifleman_c(sc):
    """Waving the fire team forward: left arm flung up high, open hand chopping toward the objective, yelling
    over his shoulder, rifle hanging muzzle-down from his right fist; patrol cap and cam paint."""
    drop = 0.7
    legs = legs_of(drop, 1.14, (((-2.6, 1.8, 4.1), (-0.6, -1, 0.1), (-0.5, -1, 0)),
                                ((2.5, -2.6, 4.1), (0.5, -1, 0.3), (0.35, -1, 0))))
    f = mr.marine(sc, 100, legs, drop=drop, lean=0.1, twist=0.35, head_turn=0.55, head_tilt=-0.05, build="avg")
    G = f.J["shoulderR"] + rot(f, (0.0, -1.6, -6.0))
    d = unit(rot(f, (0.1, -0.75, -0.65)))
    u = unit(rot(f, (0, 0.65, -0.75)))
    d, u, _ = gframe(d, u)
    P0 = p0_grip(G, d, u)
    hold(f, P0, d, u, left=False, poleR=(-1, 0.5, -0.4))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (0.3, -2.6, 5.8)), rot(f, (0, -0.7, 0.7)), rot(f, (0, -0.6, -0.8)),
               "open", pole=(1, 0.3, -0.4))
    MA_RIFLE(sc, P0, d, u)
    mr.finish(sc, f, 100, cap="patrol", paint=True, web_kw=dict(pouches=3, canteen=True))
    ea.mouth_open(sc, f, w=0.4, h=0.32)
    return f


def ma_rifleman_d(sc):
    """Sprinting between cover: rear boot kicked up off the ground, pumping the free fist, rifle carried low
    and level in the right hand by its handguard; rucksack bouncing, helmet down."""
    legs = (((-2.0, 1.8, 9.3), (-2.3, 6.2, 7.2), (-0.2, -0.4, -1)), ((2.0, -3.4, 10.0), (2.3, -2.8, 4.1), (0.25, -1, 0)))
    f = mr.marine(sc, 101, legs, drop=1.2, lean=0.38, twist=0.25, head_turn=-0.15, head_tilt=-0.15, lifted=R,
                  female=True, build="avg")
    d = unit(rot(f, (0.05, -1, -0.12)))
    u = Z
    k = f.J["shoulderR"] + rot(f, (-0.5, -1.6, -6.2))
    P0 = k - gpt(np.zeros(3), d, u, (MA_RIFLE.fore, -0.15), MA_RIFLE.s)
    rd.hold_shaft(f, R, k, d, rot(f, (1, 0, 0)), pole=(-1, 0.4, -0.2))
    place_hand(f, L, f.J["shoulderL"] + rot(f, (-0.2, -3.0, -3.2)), rot(f, (-0.3, -0.5, 0.8)), rot(f, (-1, 0, 0)),
               "fist", pole=(1, 0.6, -0.6))
    MA_RIFLE(sc, P0, d, u)
    mr.finish(sc, f, 101, web_kw=dict(pouches=2, pack=True))
    return f


# ---------------------------------------------------------------- misremembered fern soldiers
FMR_RIFLE = Gun(fae.wood_rifle, 1.7, (-4.0, -0.25), 2.4, (0.3, 0.3, 0.35), (6.0, 0.0), girth=0.3)


def fmr_rifleman_b(sc):
    """Fern soldier advancing at the port in a slow, solemn step, the carved rifle held slantwise across the bark
    vest as if on parade in a war she half remembers."""
    drop = 0.9
    legs = legs_of(drop, 0.88, (((-1.9, 2.7, 4.1), (-0.3, -1, 0.1), (-0.25, -1, 0)),
                                ((1.9, -2.9, 4.1), (0.3, -1, 0.2), (0.15, -1, 0))), female=True)
    f = fae.fern_soldier(sc, 102, legs, drop=drop, lean=0.05, twist=0.15, head_turn=-0.1, head_tilt=-0.05)
    G = f.t(-1.2, -3.2, 18.6)
    d = unit(rot(f, (0.62, -0.15, 0.78)))
    u = rot(f, (0, -1, 0))
    P0 = p0_grip(G, d, u)
    two_hands(f, FMR_RIFLE, P0, d, u, poleR=(-1, 0.4, -0.6), poleL=(1, -0.2, -1))
    FMR_RIFLE(sc, P0, d, u)
    fae.finish(sc, f, 102, tines=4)
    return f


def fmr_rifleman_c(sc):
    """Reloading as she remembers it: the rifle held up across her body by the grip, muzzle high, the old pinecone
    pulled and a fresh one pressed up into the magazine well with the other hand, helm bent to watch."""
    drop = 0.6
    legs = legs_of(drop, 0.88, (((-2.3, 0.6, 4.1), (-0.5, -1, 0.1), (-0.5, -1, 0)),
                                ((2.0, -1.6, 4.1), (0.4, -1, 0.1), (0.3, -1, 0))), female=True)
    f = fae.fern_soldier(sc, 103, legs, drop=drop, lean=0.1, twist=0.25, head_turn=0.2, head_tilt=0.45)
    G = f.J["shoulderR"] + rot(f, (1.6, -3.0, -3.0))
    d = unit(rot(f, (0.5, -0.65, 0.55)))
    u = unit(rot(f, (-0.4, 0.0, 1.0)))
    d, u, _ = gframe(d, u)
    P0 = p0_grip(G, d, u)
    hold(f, P0, d, u, left=False, poleR=(-1, 0.3, -0.8))
    pc = FMR_RIFLE.pt(P0, d, u, (0.5, -1.25))
    cd = unit(-u + d * 0.25)
    place_hand(f, L, pc + cd * 0.55, np.cross(d, cd) * -1, -cd, "grip", pole=(1, 0.2, -1))
    FMR_RIFLE(sc, P0, d, u, mag=False)
    fae.pinecone(sc, pc, cd, 0.6 * FMR_RIFLE.s * 0.85)
    fae.finish(sc, f, 103, tines=2, fruit=False)
    return f


def fmr_rifleman_d(sc):
    """Stalking low through the undergrowth, knees deep and one foot feeling forward, the rifle at the low ready
    and the antlered helm turned to listen."""
    drop = 3.4
    legs = legs_of(drop, 0.9, (((-2.6, 1.8, 4.1), (-0.8, -1, 0.2), (-0.4, -1, 0)),
                               ((2.4, -3.6, 4.1), (0.6, -1, 0.5), (0.25, -1, 0))), female=True)
    f = fae.fern_soldier(sc, 104, legs, drop=drop, lean=0.35, twist=0.2, head_turn=-0.6, head_tilt=-0.05, build="avg")
    G = f.J["shoulderR"] + rot(f, (1.6, -3.2, -3.4))
    d = unit(rot(f, (0.15, -1, -0.25)))
    u = Z
    P0 = p0_grip(G, d, u)
    two_hands(f, FMR_RIFLE, P0, d, u, poleR=(-1, 0.4, -0.8), poleL=(1, 0.2, -1))
    FMR_RIFLE(sc, P0, d, u)
    fae.finish(sc, f, 104, tines=3, fruit=False)
    return f


LINETROOPS = {"lg_rifleman_b": lg_rifleman_b, "lg_rifleman_c": lg_rifleman_c, "lg_rifleman_d": lg_rifleman_d,
              "rd_rifleman_b": rd_rifleman_b, "rd_rifleman_c": rd_rifleman_c, "rd_rifleman_d": rd_rifleman_d,
              "ct_rifleman_b": ct_rifleman_b, "ct_rifleman_c": ct_rifleman_c, "ct_rifleman_d": ct_rifleman_d,
              "orc_rifleman_b": orc_rifleman_b, "orc_rifleman_c": orc_rifleman_c, "orc_rifleman_d": orc_rifleman_d,
              "kobold_rifleman_b": kobold_rifleman_b, "kobold_rifleman_c": kobold_rifleman_c,
              "kobold_rifleman_d": kobold_rifleman_d,
              "ma_rifleman_b": ma_rifleman_b, "ma_rifleman_c": ma_rifleman_c, "ma_rifleman_d": ma_rifleman_d,
              "fmr_rifleman_b": fmr_rifleman_b, "fmr_rifleman_c": fmr_rifleman_c, "fmr_rifleman_d": fmr_rifleman_d,
              "elf_glaive": elf_glaive, "elf_shield": elf_shield, "elf_javelin": elf_javelin}
