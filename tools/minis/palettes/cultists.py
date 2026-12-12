"""The Cult of the Ninth Eye (ct_*): ashen, drowned, exalted.

Original paint: oxblood robes (ROBE #5a1a1e, ROBE_DK #3e1014) over black (UNDER #1e1719), bone-white gloss masks,
tarnished brass, cream candle wax with amber flames, red glowing sigils, rope belts, a dark floor with a chalk
circle and candle stubs.

- ashen: a penitent order. Ash-grey sackcloth over charcoal, robe hems blackened with soot, black lacquer masks,
  blackened iron for the brass, cold white sigils and candle flames, the vehicles in soot-streaked grey.
- drowned: a sea cult risen from a flooded temple. Deep kelp-teal robes banded darker at the hem, black-green under,
  pearl masks, verdigris for brass, sea-green sigils and flames, a wet slate floor.
- exalted: the inner temple in procession. Ivory vestments with a crimson hem and a gold edge over crimson, gold
  masks and polished gold, a quartered ivory and crimson banner and shield, the vehicles in ivory with crimson.
Layout branches in cultists.py mask() (every ct_ model): drowned masks carry three gill-slashes on each cheek
instead of the weeping red lines; exalted masks an ivory sunburst of rays round the third eye.
The cult's own glows are not holy magic: the holy glows (lanterns in #ffd36b) stay gold under the engine's guard.
"""
from schemes import (Scheme, hue, hexes, mats, base, figure, lum, sat, hsv, to, ramp, exact, keep, tag,
                     hem, stripes, quarters, halves, camo, darker)

MEMBERS = dict(prefixes=("ct_",))

ROBE, ROBE_DK, ROBE_DEEP, UNDER = "#5a1a1e", "#3e1014", "#2a0c10", "#1e1719"
BANNER = "#5e1b20"
MASK, MASK_DK, BRASS, BRASS_DK = "#e2d8c4", "#b8aa90", "#a8843a", "#7a5e28"
WAX, FLAME, SIGIL, ROPE, BOOT = "#efe6c8", "#ffb040", "#ff3a2a", "#8a7450", "#1a1414"
IRON, BLADE, SEAL, PARCH = "#4a4646", "#b8bcc0", "#8a1a1a", "#d8cba4"
MASK_RED, SEAL_DK = "#7a1414", "#611212"
FLOOR, FLOOR2, FLOOR3 = "#3a3230", "#4e4642", "#2a2724"
CHALK, CHALK2 = "#cfc19a", "#d8d4c8"
SKINS = ("#e0b48e", "#8a5a3c", "#c99a72", "#5a3a26", "#f0c8a8", "#a8764e")

skin = mats("skin") | hexes(*SKINS)
# the cult recruits from everywhere: each scheme moves every cultist a different number of steps along the
# light-to-dark skin scale, so the same model shows four different skin tones across original + 3 schemes
BY_TONE = ("#f0c8a8", "#e0b48e", "#c99a72", "#a8764e", "#8a5a3c", "#5a3a26")


def reskin(step):
    return exact({h: (BY_TONE[(i + step) % len(BY_TONE)], "skin") for i, h in enumerate(BY_TONE)})


running = tag("track", "tyre", "running_gear", "wheel*", "spare")
reds = figure & hue(330, 12, smin=0.35) & ~mats("glow", "skin") & ~running   # the oxblood cloth family, red trims
skirts = tag("robe_skirt") & hexes(ROBE, ROBE_DK, ROBE_DEEP)
flags = tag("cloth", "banner") & hexes(ROBE, ROBE_DK, BANNER)   # the bearer's and the vehicles' banners
shield = tag("tower_shield") & hexes(ROBE, ROBE_DK, "#120c0c")
hull = figure & tag("body_box", "slab") & hexes(ROBE, UNDER)
floor = base & hexes(FLOOR, FLOOR2)

SCHEMES = [
    Scheme("ashen",
           reskin(3),
           keep(skin | running),
           hem(skirts, darker(0.35), width=1.4, edge="low"),                       # soot-blackened hems
           camo(hull, [None, "#3a3836"], scale=1.6, seed=4, weights=[0.7, 0.3], sharp=0.9),
           exact({ROBE: "#6a6461", ROBE_DK: "#4a4542", ROBE_DEEP: "#34302e", UNDER: "#26242a", BANNER: "#e4e0d8",
                  MASK: ("#1c1a1e", "gloss"), MASK_DK: ("#121014", "gloss"), MASK_RED: "#d8d4cc",
                  BRASS: ("#5a5c62", "metal"), BRASS_DK: ("#3a3c42", "metal"),
                  SIGIL: "#e8f2ff", FLAME: "#cfe4ff",
                  SEAL: ("#2a2a2e", "gloss"), SEAL_DK: "#1c1c20", ROPE: "#5e5a54", WAX: "#d8d6d2",
                  FLOOR: "#4a4846", FLOOR2: "#5e5c58"}),
           hsv(reds, ds=0.08, dv=1.1),
           ),
    Scheme("drowned",
           reskin(2),
           keep(skin | running),
           stripes(skirts, [None, "#123a3a"], width=0.7, axis="z", count=None, offset=0.3),
           hem(skirts, "#0a2426", width=0.9, edge="low"),
           camo(hull, [None, "#3e6a5a", "#7a8a6a"], scale=1.4, seed=8, weights=[0.62, 0.26, 0.12], sharp=0.9),
           exact({ROBE: "#1e4a4c", ROBE_DK: "#143436", ROBE_DEEP: "#0c2426", UNDER: "#101c1c", BANNER: "#1e4a4c",
                  MASK: ("#dfe6e2", "gloss"), MASK_DK: ("#a8b8b4", "gloss"), MASK_RED: "#2a6a6a",
                  BRASS: ("#5a8a72", "satin"), BRASS_DK: ("#3e6656", "satin"),
                  SIGIL: "#3affc8", FLAME: "#8affd8",
                  SEAL: ("#1a5a5a", "gloss"), SEAL_DK: "#0e3a3a", WAX: "#d6dcd0", ROPE: "#4a5a48",
                  FLOOR: "#2a3436", FLOOR2: "#3a4a4a"}),
           hsv(reds, h=182, ds=0.7),
           ),
    Scheme("exalted",
           reskin(4),
           keep(skin | running),
           hem(skirts, "#8a0e1e", width=1.5, edge="low", sharp=0.95),            # a crimson hem band
           hem(skirts, "#d8b04a", width=0.4, edge="low", sharp=0.95, mat="metal"),  # edged in gold
           quarters(flags, ["#ece4cc", "#8a0e1e"], sharp=0.95),
           halves(shield, ["#ece4cc", "#8a0e1e"], axis="x", sharp=0.95),
           exact({ROBE: ("#e8dfc8", "satin"), ROBE_DK: ("#c8bc9e", "satin"), ROBE_DEEP: ("#a89c7e", "satin"),
                  UNDER: ("#7a0e1c", "satin"), BANNER: ("#e8dfc8", "satin"),
                  MASK: ("#d8b04a", "metal"), MASK_DK: ("#a8822e", "metal"), MASK_RED: "#8a0e1e",
                  BRASS: ("#e2bc4e", "metal"), BRASS_DK: ("#b08a2a", "metal"), IRON: ("#b8bcc0", "metal"),
                  SIGIL: "#ff4a6a",
                  SEAL: ("#a8122a", "gloss"), ROPE: ("#d2a84a", "satin"), BOOT: "#3a0a14",
                  FLOOR: "#5a5250", FLOOR2: "#7a706a"}),
           hsv(reds, h=44, ds=0.35, dv=2.4),
           ),
]

OVERRIDES = {}
