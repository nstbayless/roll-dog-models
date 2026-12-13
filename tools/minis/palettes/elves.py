"""The Elven host (elfarmy.py, plus the elf weapon variants, specialists and the longbow archer): starwatch,
underdark, harvest court.

Original paint: forest-green cloth (#2f4a2c satin and its shades), silver plate (satin #c4cad1/#8d959e, metal
#c4cad1/#c3c7cf/#9aa3ad), ivory tabard ribbons and cloak linings (#e6e0cf, #bfb7a1), a green crescent on the
tabard, pale gold trim (#c8a44c), pale wood stocks (#d0b588), pale-green moon glow (#d2f5c4); sage turf bases.

Parts split by tag: cloaks (cape, short_cloak, draped_cloak, mantle, hood) take their own colour apart from the
surcoat, sleeves and trousers; the tabard ribbon carries each house's heraldry (a pattern); hair is kept except
for the drow.
"""
from schemes import (Scheme, hue, hexes, mats, base, figure, lum, sat, hsv, to, ramp, exact, keep, tag,
                     halves, chevron, hem, stripes, camo, darker)

MEMBERS = dict(prefixes=("elf_",), names=(), categories=("elves (faction)",))

SKINS = ("#f0d2bc", "#e0b898", "#b9875f", "#8a5b3d", "#f5dccb", "#6f4732", "#e8c4a6", "#b88a64", "#e9c9ad")
EYES = ("#4a7a4a", "#4a6a3a", "#6a5a3a", "#3a5a4a", "#5a4a2a", "#5a7a3a", "#3d7a5a", "#4a6a3a")
IVORY, IVORY_DK = "#e6e0cf", "#bfb7a1"
GOLD = "#c8a44c"
MOON, MOON_LT = "#d2f5c4", "#f3ffee"
TURF, GRASS, ROCK, SLAB = "#48513f", "#5d7048", "#b4b0a4", "#aaa597"
RIM = "#2a2724"

skin = mats("skin") | hexes(*SKINS)
hair = tag("hair", "brows")
eyes = hexes(*EYES)
glows = mats("glow")
greens = figure & hue(70, 175, smin=0.12) & ~mats("glow", "skin", "clear") & ~eyes
cloaks = tag("cape", "short_cloak", "draped_cloak", "mantle", "hood", "banner_cloth")
ribbon = tag("ribbon") & hexes(IVORY, IVORY_DK)
emblem = tag("crescent")
dropped = tag("fallen_helm")  # elf_risen's sallet lying on the base: painted as plate, never as ground
# the silver plate (satin or metal, cool and pale-mid grey), never the hair, the ivory or the stag
silver = ((figure | dropped) & mats("satin", "metal") & sat(0, 0.16) & lum(0.45, 0.84) & ~hue(20, 60, smin=0.08)
          & ~hair & ~tag("horse", "antlers"))
golds = (figure | dropped) & hue(28, 58, smin=0.4) & lum(0.45, 1) & mats("metal", "satin") & ~hair & ~skin
woods = figure & hue(12, 50, smin=0.3) & ~mats("skin", "glow", "metal") & ~hair & ~skin & lum(0.3, 0.8)
leathers = figure & (mats("leather") | (hue(10, 60, smin=0.15) & lum(0, 0.3))) & ~skin & ~hair & ~mats("glow")
weapons = tag("blade", "sword", "rifle", "repeater", "gun", "bow", "axe", "spear", "lance", "launcher", "pistol")
vehicle = tag("elf_*_b")
hull = vehicle & hexes(IVORY, IVORY_DK)  # the ivory hulls; the silver is running gear, the green the fenders
ground = base & ~hexes(RIM) & ~mats("glow") & ~dropped
leaves = base & hue(20, 175, smin=0.12) & ~dropped

SCHEMES = [
    # the Starwatch, the host that keeps the night roads: midnight-blue cloth, near-black cloaks hemmed in silver,
    # tabards per pale white and midnight, moon-silver for gold, star-white light, a moonlit blue-grey turf
    Scheme("starwatch",
           keep(skin | hair | hexes(RIM)),
           halves(ribbon, ["#eef0f4", "#1a2446"], axis="x", sharp=0.95),
           hem(cloaks & greens & ~tag("banner_cloth"), "#c9d2de", width=0.55, mat="metal", sharp=0.95),
           to(cloaks & greens, "#121626"),
           ramp(vehicle & greens, "#8e98aa", "#dfe6f0", mat="metal"),
           ramp(greens, "#0e1428", "#4a5e9a", lo=0.1, hi=0.5),
           ramp(hull, "#141a30", "#3e4e7e"),
           keep(hull),
           exact({MOON: "#e4f0ff", MOON_LT: "#ffffff"}),
           hsv(eyes, h=212, s=0.5),
           to(golds, "#d6dce6", mat="metal"),
           exact({IVORY: "#e8ecf2", IVORY_DK: "#aeb8c8"}),
           ramp(silver, "#7a8496", "#e8ecf4"),
           to(emblem & ~ribbon, "#d6dce6", mat="metal"),
           hsv(glows & hue(70, 175), h=210, s=0.18),
           ramp(woods, "#3a3e4a", "#9aa2b2"),
           ramp(ground & lum(0.2, 1), "#262c3a", "#8e98ae"),
           ),
    # a drow house of the underdark: obsidian skin and white hair, black-violet cloth, black cloaks hemmed in
    # house crimson, crimson tabards with a black hem, blackened mithril, lilac-silver trim, ebony and black
    # leather, red eyes, violet faerie-fire, a fungus-lit cavern floor
    Scheme("underdark",
           keep(hexes(RIM)),
           hem(ribbon, "#16121c", width=1.2, sharp=0.95),
           to(ribbon, "#8a1428"),
           hem(cloaks & greens & ~tag("banner_cloth"), "#8a1428", width=0.5, sharp=0.95),
           ramp(skin & ~hair, "#241e2e", "#6a5e84", mat="skin", lo=0.3, hi=0.92),
           ramp(hair, "#cac6d8", "#f6f4fc", mat="satin"),
           to(eyes, "#ff3a2a", mat="glow"),
           to(cloaks & greens, "#0e0c12"),
           ramp(greens, "#100a18", "#432a5e", lo=0.1, hi=0.5),
           exact({MOON: "#c89cff", MOON_LT: "#f0e4ff"}),
           to(golds, "#b9a6d8", mat="metal"),
           ramp(silver, "#1c1a22", "#5a5866", mat="metal"),
           ramp(woods, "#1a1418", "#4a3a44", mat="satin"),
           ramp(leathers, "#0e0c10", "#2e2832"),
           ramp(figure & hexes(IVORY, IVORY_DK), "#3a0a14", "#7a1022"),
           hsv(glows & hue(70, 175), h=275, s=0.45),
           ramp(ground & ~leaves & lum(0.2, 1), "#1e1c24", "#5c5868"),
           hsv(leaves, h=285, ds=0.9, dv=0.9),
           ),
    # the Harvest Court in its autumn progress: russet and amber cloth, wine-dark cloaks hemmed in gold leaf,
    # cream tabards with a russet chevron, gilt-bronze plate, leaf-camouflaged hulls, amber light, an ochre turf
    # strewn with red leaves
    Scheme("harvest court",
           keep(skin | hair | hexes(RIM)),
           chevron(ribbon, ("#f0e2c0", "#7a2410"), width=1.1, at=0.3, slope=0.7, point="down", count=1, sharp=0.95),
           hem(cloaks & greens & ~tag("banner_cloth"), "#d6aa48", width=0.55, mat="metal", sharp=0.95),
           to(cloaks & greens, "#8a3a14"),
           ramp(greens, "#2a0c10", "#7a2430", lo=0.1, hi=0.5),
           camo(hull, ["#d8c088", "#9a4a1c", "#5a3a1c"], scale=3.0, seed=7, weights=(0.45, 0.35, 0.2)),
           exact({MOON: "#ffd48a", MOON_LT: "#fff1d0", IVORY: "#efe0bc", IVORY_DK: "#c9ae7e"}),
           hsv(eyes, h=30, s=0.65),
           ramp(silver & ~weapons, "#6e5e3a", "#f2e6bc", mat="metal"),
           to(golds, "#a8562a", mat="metal"),            # copper trim against the gilt
           hsv(glows & hue(70, 175), h=36, s=0.5),
           ramp(ground & ~leaves & lum(0.2, 1), "#4a3a22", "#b89a62"),
           hsv(leaves, h=16, ds=1.3, dv=1.15),
           ),
]

# the stag's coat: #d8d4ca and #eeeae2 the hide, #e2dccb the antlers, #b8b2a6 the shading, #4a4440 the hooves
STAG = hexes("#d8d4ca", "#eeeae2", "#b8b2a6", "#f0f0f0")
ROBE, MANTLE = hexes("#4a3558"), hexes("#27324a")  # elf_wizard's own violet robe and navy cape
GHILLIE = figure & ~mats("skin", "metal", "glow") & ~tag("long_rifle", "head", "hand")
DEER = {"#9a6c44": "#9a6c44", "#e8d4bc": "#e8d4bc", "#3a2a1e": "#3a2a1e"}  # elf_druid's stag ears keep their coat
OVERRIDES = {
    "elf_druid": {"starwatch": [exact(DEER)], "harvest court": [exact(DEER)],
                  "underdark": [exact({"#9a6c44": "#3a3040", "#e8d4bc": "#8a7e9a", "#3a2a1e": "#141018"})]},
    "elf_wizard": {"starwatch": [ramp(ROBE, "#0e1428", "#3a4e8a"), to(MANTLE, "#101420")],
                   "underdark": [ramp(ROBE, "#100a18", "#432a5e"), to(MANTLE, "#0e0c12")],
                   "harvest court": [ramp(ROBE, "#2a0c10", "#7a2430"), to(MANTLE, "#8a3a14")]},
    # the ghillie's rags: night-blue and slate for the Starwatch, fallen leaves for the Harvest Court
    "elf_ghillie": {"starwatch": [camo(GHILLIE, ["#1a2238", "#3a4660", "#5a6478"], scale=1.2, seed=2)],
                    "underdark": [camo(GHILLIE, ["#120e18", "#2a2236", "#3e2a4a"], scale=1.2, seed=2)],
                    "harvest court": [camo(GHILLIE, ["#7a3414", "#b0702a", "#5a3a1c", "#8a7a3a"], scale=1.2,
                                           seed=2)]},
    "elf_cavalry": {"starwatch": [ramp(STAG, "#5a6270", "#c4ccd8")],                       # a silver-grey stag
                    "underdark": [ramp(STAG, "#141218", "#3a3444"), exact({"#e2dccb": "#d8d0e8"})],  # a black stag
                    "harvest court": [ramp(STAG, "#5a2a12", "#b8703a")]},                  # a red deer
}
