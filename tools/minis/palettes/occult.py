"""The "occult" category (demon, imp, eye warlock, succubi, war angel): void, brimstone, pale.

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

ANGEL_WHITE = ("#f2eee4", "#f6f3ec", "#cfc8b6")
OVERRIDES = {
    # the war angel is the white one already: void makes her a night-sky herald in midnight blue and silver,
    # brimstone a fallen angel in black with ember gold, pale goes gilded (gold plate, cream robes)
    "war_angel": {
        "void": [exact({ANGEL_WHITE[0]: "#1c2a4e", ANGEL_WHITE[1]: "#2a3c66", ANGEL_WHITE[2]: "#18213a",
                        "#c3c7cf": ("#d6dce8", "metal"), "#e8d090": "#8ea8e0"})],
        "brimstone": [exact({ANGEL_WHITE[0]: "#1e1c1c", ANGEL_WHITE[1]: "#2a2828", ANGEL_WHITE[2]: "#141212",
                             "#c3c7cf": ("#3a3434", "metal"), "#e8d090": "#c8402a"})],  # (her holy glow stays gold)
        "pale": [exact({"#c3c7cf": ("#d4a72c", "metal"), "#e8d090": "#f6f0dc", ANGEL_WHITE[2]: "#e8d6a6",
                        "#d4a72c": ("#f0d070", "metal")})],
    },
}
