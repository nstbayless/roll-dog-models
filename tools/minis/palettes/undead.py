"""The undead category (ghost, lich, plague ogre, vampires, zombies; the skeletons are skeletons.py's).

Each model has its own three schemes (MODEL_SCHEMES, built with own() from adventurers.py); the shared SCHEMES
below are only a fallback for models added later.

- frost: wights out of the ice. Blue-grey dead skin, rime-pale cloth over slate, capes and robes rimed white at the
  hem, silvered gold, ice-blue glows, frozen black blood, a snowfield.
- plague: jaundiced green flesh mottled with livid bruising, cloth rotted to mould-olive and stained with filth,
  tarnished gold, bile for blood, acid-yellow glows, a bog underfoot.
- blood moon: the vampire court's colours over everything: black and deep crimson cloth with capes and robes
  dipped in blood at the hem, ash-white flesh, red-gold, red glows, wine-dark earth.

A category layer over unrelated models, so the rules work by material and lightness: skin, cloth (recoloured along
a dark-to-light ramp so folds and shading survive), metal, glows and the dirt bases. The two skeletons of the
category get the Hollow Regiment's schemes instead (palettes/skeletons.py).
Original paint: grey-green or pallid skin, bone (#d9cfb4), dark purple/black/grey cloth, gold, green or pale glows,
red blood, dark dirt bases (#2a2724 rim).
"""
from schemes import Scheme, hue, hexes, mats, base, figure, hsv, ramp, exact, lum, tag, camo, hem, darker
from palettes.adventurers import own

MEMBERS = dict(categories=("undead",), exclude=("skeleton", "skeleton_blunderbuss"))

RIM = "#2a2724"
EYEWHITE = ("#e6ddcd", "#e8dfc8", "#e6e8c0", "#ece4cf", "#f0ece4", "#e8e8e0")
BLOOD = ("#9a3a2a", "#b02a22", "#8a2a2e", "#d01020", "#4c1719", "#9a0a18", "#6a0a18", "#3a060d", "#d01828")

skin = mats("skin")
glow = mats("glow")
gold = figure & mats("metal") & hue(30, 60, smin=0.4)
blood = hexes(*BLOOD)
cloth = figure & ~mats("skin", "glow", "metal", "clear") & lum(0, 0.62) & ~blood & ~hexes(*EYEWHITE)
dark = cloth & lum(0, 0.3)     # cloaks, coats, trousers: the main colour
light = cloth & lum(0.3, 1)    # shirts, linings, rags: the second colour, so a model doesn't go one flat hue
dirt = base & ~hexes(RIM) & ~glow
drapes = figure & tag("cape", "robe", "*skirt", "leaned_*") & ~skin & ~blood
flesh = skin & ~tag("hair", "brows") & ~tag("vampire*")

SCHEMES = [
    # barrow-frost: wights out of the ice, blue-grey dead skin, rime-pale cloth over slate, silvered gold,
    # ice-blue glows, frozen black blood, a snowfield
    Scheme("frost",
           hem(drapes, "#dce8f0", width=1.0, per="tag"),
           exact({b: "#2a3448" for b in BLOOD}),
           ramp(skin, "#5c7084", "#d4e2ee", lo=0.15, hi=0.9),
           ramp(light, "#8a98a8", "#e4ecf2", lo=0.3, hi=0.6),   # light first: its results can't fall into dark
           ramp(dark, "#0e121c", "#3e5270", hi=0.3),
           hsv(gold, s=0.12, dv=1.1),
           hsv(glow, h=200, s=0.45),
           hsv(dirt, s=0.06, dv=2.6),
           ),
    # plague: jaundiced green flesh, cloth rotted to mould-olive and filth, tarnished gold, bile for blood,
    # acid-yellow glows, a bog underfoot
    Scheme("plague",
           camo(flesh, [None, "#6a5a6e", "#8a8a3a"], scale=0.9, seed=6, weights=[0.7, 0.18, 0.12], sharp=0.85),
           camo(drapes | tag("shirt", "sleeve", "trousers"), [None, darker(0.6)], scale=1.3, seed=14,
                weights=[0.72, 0.28]),                                     # filth stains
           exact({b: "#7a8a1a" for b in BLOOD}),
           ramp(skin, "#4a5a22", "#c8cc7a", lo=0.15, hi=0.9),
           ramp(light, "#7a6a42", "#c4b480", lo=0.3, hi=0.6),
           ramp(dark, "#12140a", "#4a4a1e", hi=0.3),
           hsv(gold, h=62, ds=0.6, dv=0.7),
           hsv(glow, h=72),
           hsv(dirt & hue(0, 360, smin=0.0), h=70, s=0.42, dv=1.1),
           ),
    # blood moon: the vampire court's colours over everything, black and deep crimson cloth, ash-white flesh,
    # red-gold, red glows, wine-dark earth
    Scheme("blood moon",
           hem(drapes, "#7a0a16", width=1.2, per="tag"),
           ramp(skin, "#8a7e84", "#f2eaee", lo=0.15, hi=0.9),
           ramp(light, "#6a6266", "#d6cccc", lo=0.3, hi=0.6),
           ramp(dark, "#0c0608", "#6a0e1c", hi=0.3),
           hsv(gold, h=20, ds=1.1),
           hsv(glow, h=356, s=0.8),
           hsv(dirt & hue(0, 360, smin=0.0), h=352, s=0.4, dv=0.9),
           ),
]


GHOST = figure & ~mats("clear")

MODEL_SCHEMES = {
    "ghost": [
        Scheme("grave-green", hsv(GHOST, h=140, ds=1.4)),
        Scheme("violet wraith", hsv(GHOST, h=272, ds=1.5)),
        Scheme("sepia phantom", hsv(GHOST, h=38, ds=1.6)),
    ],
    "lich": [
        own("crimson lich", {"#140e1e #2a1e3a": "#2a0a0e", "#7affd8": "#ff5a3a", "#e8fff8": "#ffe8e0"}),
        own("frost lich", {"#140e1e #2a1e3a": "#0e1a2a", "#7affd8": "#8ad8ff", "#e8fff8": "#eaf6ff",
                           "#b8962a #d4a72c": ("#c0c6d0", "metal")}),
        own("tomb lord", {"#140e1e #2a1e3a": "#0e2418", "#7affd8": "#b0ff5a", "#e8fff8": "#f4ffe0"}),
    ],
    "plague_ogre": [
        own("grey rot", {"#8a9468 #6c7351 #3b3f2d": "#8e8c88", "#4a3e2a": "#2e2c2a"}),
        own("bruise-purple", {"#8a9468 #6c7351 #3b3f2d": "#8a6a88", "#4a3e2a": "#3a3a2a"}),
        own("jaundiced", {"#8a9468 #6c7351 #3b3f2d": "#b0a058", "#4a3e2a": "#3a3a3e", "#5e6a44": "#6a5a2a"}),
    ],
    "vampire": [
        own("midnight", {"#3a1420": "#1a2a5a", "#141216": "#10141e"}),
        own("old count", {"#141216": "#2a1214", "#e9ddd6 #8a2a2e #4c1719": "#cac2be", "#0f0d10": "#d8d4cc"}),
        own("gilded", {"#3a1420": ("#a08030", "satin"), "#e9ddd6 #8a2a2e #4c1719": "#6a443c"}),
    ],
    "vampire_lady": [
        own("white widow", {"#16121a #141016": "#d8d0d4"}),
        own("violet", {"#5a0f22 #3a0814": "#4a1a6a", "#120c10": "#d8d4dc"}),
        own("emerald", {"#5a0f22 #3a0814": "#0e4a2e", "#16121a #141016": "#0e1610", "#ece2e6 #6a0a18 #3a060d": "#7a5050"}),
    ],
    "zombie": [
        own("drowned", {"#8e9a80 #6f7864 #3d4237": "#8aa0a8", "#8a8170": "#4a5a5a", "#3d4048": "#2a3438"}),
        own("farmhand", {"#8e9a80 #6f7864 #3d4237": "#9a8a7a", "#8a8170": "#8a3a2a", "#3d4048": "#3a4a6a"}),
        own("bruised", {"#8e9a80 #6f7864 #3d4237": "#9a8a9a", "#8a8170": "#d8d0c0", "#3d4048": "#1e1e22",
                        "#3a3228": "#8a7a5a"}),
    ],
    "zombie_gunner": [
        own("field grey", {"#6a6458": "#5a5e5a", "#3d4048": "#4a4e4a", "#8e9a80 #6f7864 #3d4237": "#9aa0a8"}),
        own("khaki", {"#6a6458": "#8a7a4a", "#3d4048": "#6a5a3a", "#8e9a80 #6f7864 #3d4237": "#8a7a5a"}),
        own("navy", {"#6a6458": "#2a3448", "#3d4048": "#1e2430", "#8e9a80 #6f7864 #3d4237": "#a89aa8"}),
    ],
}
