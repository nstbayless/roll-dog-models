"""The Squad (squad.py and every sq_ model, vehicles included): whiteout watch, ember guard, veldt rangers.

Original paint: navy armour (ARMOR #22315a, ARMOR_DK #151d36), a near-black undersuit (UNDER #1a1d24, also their
gloved hands), pale-blue crest and plate stripes (#a9bedf), white livery markings (#eef0f2, tagged livery /
helmet_livery / sq_livery), gunmetal (#2a2d32 / #474c54), dark visors, cyan lamps and lenses, olive pouches;
vehicles (tagged build) add near-black rubber; dark rubble bases.

Layout branch: squad.py livery() lays the markings out per scheme (ember guard: a gilt baldric and full
rank marks; veldt rangers: subdued field marks only).
"""
from schemes import (Scheme, hue, hexes, mats, base, figure, lum, hsv, to, ramp, exact, keep, tag, camo, checks,
                     halves)

MEMBERS = dict(prefixes=("sq_",))

UNDER, ARMOR, ARMOR_DK, STRIPE = "#1a1d24", "#22315a", "#151d36", "#a9bedf"
GUN, GUN_LT, VISOR, BERET, WHITE = "#2a2d32", "#474c54", "#0f151d", "#16203d", "#eef0f2"
LAMP, LENS = "#7fdcff", "#56d8ff"
POUCH, POUCH2 = "#3e4a3a", "#3b4234"
GROUND, ROCK, DEBRIS, RIM = "#4f4d48", "#6f6a62", "#5a5650", "#2a2724"
SKINS = ("#c8977a", "#7a4e34", "#d9b08c", "#a8764e", "#c99a7a", "#5c3a28", "#281911", "#482d1f")

people = mats("skin") & ~hexes(UNDER) | hexes(*SKINS) | tag("hair", "brows")
veh = tag("build")                                                     # the vehicles
livery = tag("livery", "helmet_livery", "sq_livery") & hexes(WHITE)
hull = figure & hexes(ARMOR, ARMOR_DK) & ~tag("tyre", "track", "running_gear")
blues = figure & hue(205, 240, smin=0.25) & ~mats("glow", "clear", "gloss")   # armour shades not named above
cyans = mats("glow") & hue(180, 215)
suit = figure & hexes(UNDER) & ~tag("hand") & ~veh
ground = base & hexes(GROUND, ROCK, DEBRIS)

SCHEMES = [
    # the polar garrison: snow-white plate, a grey splinter-camo undersuit, signal-red markings, a snowfield
    Scheme("whiteout watch",
           keep(people),
           camo(suit, ["#d6dbe1", "#8a95a2", "#4a525e"], scale=2.0, seed=5, weights=(0.45, 0.3, 0.25), sharp=0.9),
           camo(veh & hull, [None, "#7e8996", "#3e4650"], scale=3.6, seed=11, weights=(0.5, 0.3, 0.2),
                sharp=0.92),
           exact({ARMOR: "#dce1e7", ARMOR_DK: "#a6b0bd", UNDER: "#4a525e", STRIPE: "#24324a", WHITE: "#24324a",
                  BERET: "#24324a",  # navy, not red (red reads as medic) GUN_LT: "#6a707a", POUCH: "#8a95a2", POUCH2: "#a6b0bd",
                  GROUND: "#eef2f6", ROCK: "#9aa6b4", DEBRIS: "#7a8694"}),
           ramp(blues, "#8a94a2", "#e2e6ec"),
           ),
    # the parade regiment: crimson lacquer, black undersuit, gilt markings, a gold-and-black chequered helmet band,
    # amber optics
    Scheme("ember guard",
           keep(people | base),
           checks(tag("helmet_livery") & hexes(WHITE), ["#d8ae4a", "#141013"], size=0.42, sharp=0.97, mat="metal"),
           halves(veh & hull, ["#141013", None], axis="z", at=0.2, sharp=0.97),         # black skirts
           exact({ARMOR: ("#8c1820", "gloss"), ARMOR_DK: ("#4e0d12", "gloss"), UNDER: "#141013",
                  STRIPE: ("#d8ae4a", "metal"), WHITE: ("#d8ae4a", "metal"),
                  BERET: "#6a1218", VISOR: ("#2a0e0a", "gloss"), POUCH: "#2a1a1c", POUCH2: "#3a2224"}),
           hsv(blues, h=356, ds=0.9),
           hsv(cyans, h=36, ds=1.1),
           ),
    # savanna rangers: sand plate broken up by brown and olive blotches, an olive undersuit, black field marks,
    # amber-green optics, a dry-grass base
    Scheme("veldt rangers",
           keep(people),
           camo(figure & hexes(ARMOR, ARMOR_DK) & ~veh, [None, "#7a5e3c", "#4e5a34"], scale=1.8, seed=3,
                weights=(0.55, 0.25, 0.2), sharp=0.9),
           camo(veh & hull, [None, "#6e5434", "#46522e"], scale=4.0, seed=7, weights=(0.5, 0.28, 0.22),
                sharp=0.92),
           exact({ARMOR: "#c0a676", ARMOR_DK: "#8e7a52", UNDER: "#4a4a32", STRIPE: "#2a2418", WHITE: "#1e1c18",
                  BERET: "#4e5a34", VISOR: ("#1c1a10", "gloss"), POUCH: "#6e5434", POUCH2: "#5e4a30",
                  GROUND: "#a88e5a", ROCK: "#8a7a5e", DEBRIS: "#6e5e42"}),
           hsv(blues, h=38, s=0.35, dv=1.6),
           hsv(cyans, h=70, ds=1.0),
           ),
]

OVERRIDES = {
    # a parade-red ghillie is absurd: the guard's sniper wears a dead-bracken suit
    "sq_ghillie": {"ember guard": [ramp(tag("ghillie_suit") & ~mats("skin", "glow", "metal"), "#2a1e14", "#7a5a38",
                                       lo=0.05, hi=0.6)]},
    # the old trooper sculpt: its markings are the pale-blue stripe paint
    "sq_trooper": {"whiteout watch": [camo(figure & hexes(UNDER, ARMOR, ARMOR_DK) & ~tag("hand"),
                                           ["#e4e8ec", "#8c96a2", "#4a525e"], scale=2.2, seed=5,
                                           weights=(0.5, 0.3, 0.2), sharp=0.9)]},
}
