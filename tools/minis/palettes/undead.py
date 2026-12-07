"""The "undead" category (ghost, lich, plague ogre, vampires, zombies): frost, plague, blood moon.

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

OVERRIDES = {
    # already the plague one: plague turns him a bruised, livid grey-violet so the bile boils stand out
    "plague_ogre": {"plague": [exact({"#8a9468": "#8c7c8a", "#5e6a44": "#5e4e5e", "#6c7351": "#6a5a68"})]},
    # already in the blood-moon colours: swap them, a black gown with crimson thorns and parasol
    "vampire_lady": {"blood moon": [exact({"#5a0f22": "#1c161c", "#3a0814": "#121014",
                                           "#16121a": "#8a0e20", "#0a080c": ("#5a0a16", "gloss")})]},
}
