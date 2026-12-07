"""The "occult" category (demon, imp, eye warlock, succubi, war angel).

Each model has its own three schemes (MODEL_SCHEMES, built with own() from adventurers.py); the shared SCHEMES
below are only a fallback for models added later.

- void: things from between the stars. Deep indigo hide, black-teal cloth with a scatter of star-points across
  capes, robes and wings, gold gone to cold silver, cyan witch-light, blue-black glassy rock.
- brimstone: ash-grey hide banded with soot-black stripes, soot-and-sulphur cloth, gold kept bright,
  sulphur-yellow fire, a crust of sulphur and ash.
- pale: marble-white skin veined with grey, black cloth with silver, white witch-light, grey flagstones.
The war angel's holy glow stays gold in every scheme (the engine guards it).

A category layer over unrelated models: the rules work by material and lightness (skin, cloth on a dark-to-light
ramp so the shading survives, gold, glows, dirt base), with per-model overrides where a model needs its own story.
Original paint: red (imp), soot-black (demon), mauve/grey/violet (succubi, warlock) skins, purple and wine cloth,
gold, orange/violet/pink glows, a white-and-gold angel, dark dirt bases (#2a2724 rim).
"""
from schemes import Scheme, hue, hexes, mats, base, figure, hsv, ramp, exact, lum, tag, camo, stripes, darker
from palettes.adventurers import own

MEMBERS = dict(categories=("occult",))

RIM = "#2a2724"
EYEWHITE = ("#e6ddcd", "#e8dfc8", "#e6dcc0", "#e6ddcf", "#e2d8c8")

skin = mats("skin")
glow = mats("glow")
gold = figure & mats("metal") & hue(30, 60, smin=0.4)
steel = figure & mats("metal") & ~gold
cloth = figure & ~mats("skin", "glow", "metal", "clear") & lum(0, 0.6) & ~hexes(*EYEWHITE)
drapes = cloth & tag("cape", "robe", "*skirt", "wing", "bat_wing")      # the big dark areas that take patterns
hide = skin & ~tag("hair", "brows")
dirt = base & ~hexes(RIM) & ~glow & lum(0, 0.6)   # not the pale columns and steps

SCHEMES = [
    # void: things from between the stars, deep indigo hide, black-teal cloth, gold gone to cold silver,
    # cyan witch-light, a floor of blue-black glassy rock
    Scheme("void",
           camo(drapes, [None, "#bfe8ff"], scale=0.35, seed=12, weights=[0.95, 0.05], sharp=0.97, mat="glow"),
           ramp(skin, "#1c1e4a", "#6a78c8", lo=0.08, hi=0.85),
           ramp(cloth, "#06121a", "#1e6a74", hi=0.55),
           hsv(gold, s=0.1, dv=1.05),
           hsv(glow, h=186, s=0.7),
           hsv(dirt & hue(0, 360, smin=0.0), h=228, s=0.35, dv=0.8),
           ),
    # brimstone: ash-grey hide, soot-and-sulphur cloth, gold kept bright, sulphur-yellow fire, a crust of sulphur and ash
    Scheme("brimstone",
           stripes(hide & tag("imp/*", "demon/*"), [None, None, None, darker(0.5)], width=0.4,
                   axis=(0.35, 0, 1), frame="model", sharp=0.9),          # soot banding across the hide
           ramp(skin, "#2e2c2a", "#9c968e", lo=0.08, hi=0.85),
           ramp(cloth, "#140e08", "#9a6a14", hi=0.55),                    # soot to burnt sulphur
           hsv(glow, h=56, s=0.85),
           hsv(steel, h=30, s=0.25, dv=0.8),
           hsv(dirt & hue(0, 360, smin=0.0), h=52, s=0.45, dv=1.15),
           ),
    # pale: marble-white skin, black cloth with silver, violet ghost-light, a grey flagstone floor
    Scheme("pale",
           camo(hide & ~tag("head", "hand"), [None, "#8e8a96"], scale=0.7, seed=3, weights=[0.88, 0.12], sharp=0.85),   # marble veins
           ramp(skin, "#9e9aa4", "#f4f2f6", lo=0.08, hi=0.85),
           ramp(cloth, "#0a0a0e", "#3a3a48", hi=0.55),
           hsv(gold, s=0.08, dv=1.1),
           hsv(glow, h=205, s=0.18),                                      # white witch-light
           hsv(dirt & hue(0, 360, smin=0.0), s=0.03, dv=1.8),
           ),
]


MODEL_SCHEMES = {
    "demon": [
        own("crimson fiend", {"#33282a #161112 #281f21": "#6a1a18", "#2a1616": "#3a0a0a"}),
        own("ash fiend", {"#33282a #161112 #281f21": "#5a5654", "#2a1616": "#2a2826", "#ff6a1a": "#5ab0ff",
                          "#ffcf5a": "#d0f0ff"}),
        own("abyssal", {"#33282a #161112 #281f21": "#2e1a3a", "#2a1616": "#1e0e2a", "#ff6a1a": "#7aff5a",
                        "#ffcf5a": "#e0ffb0"}),
    ],
    "eye_warlock": [
        own("abyss green", {"#1a0f24 #2a1838": "#0f2418", "#c07aff": "#7aff9a", "#c7a38e #9b7f6f #55463d": "#6a4a3a"}),
        own("blood eye", {"#1a0f24 #2a1838": "#2a0a0e", "#c07aff": "#ff5a3a", "#b08a3a": ("#b8bcc4", "metal")}),
        own("deep sea", {"#1a0f24 #2a1838": "#0e1a2a", "#9a6a7a": "#5a8a8a", "#c07aff": "#5ae0ff",
                         "#c7a38e #9b7f6f #55463d": "#e8c8b4"}),
    ],
    "imp": [
        own("sulphur", {"#a3302a #7f2521 #461412": "#c0902a", "#6a1e1a": "#7a4a14"}),
        own("soot", {"#a3302a #7f2521 #461412": "#3e3836", "#6a1e1a": "#221e1e"}),
        own("bog", {"#a3302a #7f2521 #461412": "#5a7a3a", "#6a1e1a": "#3a4a24"}),
    ],
    "war_angel": [
        own("crimson seraph", {"#f2eee4": "#8a1e24", "#f0d6c0 #bba796 #675c53": "#6a4430", "#e8d090": "#141010"}),
        own("azure host", {"#f2eee4": "#3a5a9a", "#f6f3ec #cfc8b6": "#e8eef8", "#e8d090": "#8a3a1a",
                           "#f0d6c0 #bba796 #675c53": "#c89a70"}),
        own("dusk wings", {"#f6f3ec #cfc8b6": "#6a6a72", "#f2eee4": "#4a4a58", "#c3c7cf": ("#8a8e96", "metal"),
                           "#e8d090": "#d8dce4"}),
    ],
    "succubus_a": [
        own("rose", {"#a8a0b8 #7a5a6a #43323a": "#d89aa8", "#dcd8e2": "#1a1016", "#2a2434 #3e3448": "#4a1a2a",
                     "#22303a": "#5a1430"}),
        own("azure", {"#a8a0b8 #7a5a6a #43323a": "#7a9ac8", "#2a2434 #3e3448": "#1a2a4a", "#22303a": "#c8c4d0"}),
        own("ember", {"#a8a0b8 #7a5a6a #43323a": "#b84a3a", "#dcd8e2": "#141012", "#2a2434 #3e3448": "#2a1010",
                      "#22303a": "#1a1a1e", "#7a8aa0": "#a08a5a"}),
    ],
    "succubus_b": [
        own("ember", {"#c4929a #7a3a4a #432029": "#b0302a", "#3a1430": "#1a1418", "#3a1a2a #2e0f1c": "#3a0e0e",
                      "#1a1016": "#e0dcd8"}),
        own("amethyst", {"#c4929a #7a3a4a #432029": "#a090c8", "#3a1430": "#2a1a5a", "#3a1a2a #2e0f1c": "#1e1a3a",
                         "#8a2a4a": "#6a4aaa"}),
        own("sable", {"#c4929a #7a3a4a #432029": "#6a3a34", "#3a1430": "#1e1a1e", "#3a1a2a #2e0f1c": "#141214",
                      "#1a1016": "#8a1a24", "#8a2a4a": "#c8a040"}),
    ],
    "succubus_c": [
        own("blush", {"#a29a9c #6a4a52 #3a292d": "#e0b0a8", "#4a1220 #3f0f1b": "#1a1418", "#2a1c20 #3a2a2c": "#3a1a24"}),
        own("ivory", {"#4a1220 #3f0f1b": "#d8d0c4", "#a29a9c #6a4a52 #3a292d": "#8a5a4a", "#2a1c20 #3a2a2c": "#5a4a4a"}),
        own("teal", {"#4a1220 #3f0f1b": "#0e3a3e", "#a29a9c #6a4a52 #3a292d": "#9ab4b0", "#2a1c20 #3a2a2c": "#1a2a2e",
                     "#ffb84a": "#5affd0"}),
    ],
}
