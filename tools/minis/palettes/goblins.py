"""Goblins (goblin, goblin_archer, goblin_sneak and the goblin weapon variants from variants.py): rival tribes
toadstool, moonsnatch, mirefoot.

Original paint: yellow-green skins (skin #8b9a3c, #7d8f3a, #6a7a2e, #8a9a4a and matte lip/ear shades), drab
khaki-brown rags (#6b5a3e and darker #4a4034, #3a3a2c, #4a3a28, #5a3e24, #5a4630), brown leathers, a little grey
iron, yellow eyes (#e8c22a); dark dirt bases with grass tufts.

Parts split by tag: shirts, sleeves, hoods and skirts carry the tribe's dye apart from the trousers; the sneak's
round shield its own device.
"""
from schemes import (Scheme, hue, hexes, mats, base, figure, lum, hsv, to, ramp, exact, keep, tag,
                     camo, hem, halves, quarters, stripes, darker)

MEMBERS = dict(prefixes=("goblin_",), names=("goblin",))

EYE = "#e8c22a"
RIM = "#2a2724"

skin = mats("skin") | (figure & hue(60, 95, smin=0.4) & ~mats("glow", "metal", "gloss"))
rags = figure & hue(20, 70, smin=0.12, smax=0.62) & mats("matte") & lum(0.15, 0.5) & ~skin
tops = tag("shirt", "sleeve", "hood_up", "skirt") & rags
legs = tag("trousers") & rags
shield = tag("round_shield") & ~mats("metal")
leather = figure & (mats("leather") | (mats("satin") & hue(15, 45))) & ~skin
dirt = base & lum(0.2, 1) & ~mats("glow", "metal")

SCHEMES = [
    # the Toadstool tribe: hoods and shirts dyed toadstool red with white spots, ochre breeches, a quartered red
    # and white shield, a mossy wood floor
    Scheme("toadstool",
           keep(skin | hexes(EYE, RIM) | mats("glow")),
           camo(tops, [None, "#efe6d2"], scale=0.45, seed=9, weights=(0.8, 0.2), sharp=0.95),
           quarters(shield, ["#b8201a", "#efe6d2"], sharp=0.95),
           ramp(tops, "#4a0c08", "#c02a1c"),
           ramp(legs | rags, "#4a3412", "#b08a3a"),
           ramp(dirt, "#2e3a1c", "#6a7a3a"),
           ),
    # the Moonsnatch night-raiders from under the hills: pale grey-blue skin, black rags with grey-blue cuffs and
    # hems, eyes glowing, a black-and-silver shield per pale, a cold cave floor
    Scheme("moonsnatch",
           keep(hexes(RIM)),
           hem(tops, "#8a9ab4", width=0.6, sharp=0.95),
           halves(shield, ["#141218", "#b8c0cc"], axis="x", sharp=0.95),
           ramp(skin, "#34444a", "#8aa2a8", mat="skin", lo=0.2, hi=0.6),
           exact({EYE: ("#f2e04a", "glow")}),
           ramp(rags, "#121116", "#34303c"),
           ramp(leather, "#18161c", "#3a3640"),
           ramp(dirt, "#24262e", "#5a5e6a"),
           ),
    # the Mirefoot of the fens: deep bog-green skin mottled darker, straw-yellow tunics over mud-brown breeches,
    # mud-dark hems, reed-brown leathers, a bog underfoot
    Scheme("mirefoot",
           keep(hexes(RIM)),
           camo(skin & ~tag("head", "hand"), [None, darker(0.6)], scale=0.5, seed=4, weights=(0.65, 0.35),
                sharp=0.9),
           hem(legs | tops, "#2a2214", width=0.9, sharp=0.9),
           ramp(skin, "#163a30", "#5a9a80", mat="skin", lo=0.2, hi=0.6),
           exact({EYE: "#ff8a2a"}),
           ramp(tops, "#6a5a1a", "#d8c060"),
           ramp(legs | rags, "#241a10", "#5a4630"),
           ramp(shield, "#2a2414", "#6a5a32"),
           ramp(leather, "#2a2416", "#5a4a2a"),
           ramp(dirt, "#1e2616", "#4a5a2a"),
           ),
]

OVERRIDES = {}
