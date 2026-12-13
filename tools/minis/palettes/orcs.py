"""The Greenskins (greenskins.py, plus every other orc_ model): rival clans redsun, checkmaw, rimefang.

Original paint: green skins (material skin), blackened iron (metal/satin #3a3835, lighter #5d5953, vehicle shadow
#24221f) with rust (#764328), drab cloth (#40372a, #5a4a33, rag #6a5a3e, #4e4636), brown leathers, dark fur,
bone and tusk ivory, a bone clan glyph on black (#d4c8a4 on #1d1b19) on every scrap plate and hull, red-ochre war
paint, fire glows; dark dirt bases.

Parts split by tag: the armour (scrap_plate, pauldron, iron_helm, the vehicles' body_box, plate, slab) takes the
clan colour while weapons stay iron; loin flaps and capes carry the clan pattern; the glyph its own colours.
"""
from schemes import (Scheme, hue, hexes, mats, base, figure, lum, sat, hsv, to, ramp, exact, keep, tag,
                     halves, checks, camo, hem, stripes, chevron, darker)

MEMBERS = dict(prefixes=("orc_",), names=("orc",), categories=("orcs (faction)",))

IRON, IRON_LT, STEEL, VDARK = "#3a3835", "#5d5953", "#8a8c88", "#24221f"
RUST = "#764328"
GLYPH, GLYPH_BG = "#d4c8a4", "#1d1b19"
OCHRE, PAINT = "#8a2a18", "#5e2618"
RIM = "#26211c"

skin = mats("skin") | (figure & hue(70, 112, smin=0.25) & ~mats("glow", "metal", "gloss", "clear"))
armour = (tag("scrap_plate", "pauldron", "iron_helm", "body_box", "plate", "slab", "fender", "stack")
          & mats("metal", "satin", "matte") & sat(0, 0.2) & lum(0.12, 0.4) & ~tag("glyph", "emblem", "skull"))
glyph = tag("glyph") & hexes(GLYPH)
glyph_bg = tag("glyph") & hexes(GLYPH_BG)
flaps = tag("loin_flap", "leaned_cape", "skirt", "leaned_robe")
warpaint = tag("war_paint") | hexes(OCHRE, PAINT)
cloth = (figure & mats("matte") & hue(18, 58, smin=0.15) & lum(0.14, 0.45) & ~skin
         & ~tag("glyph", "skull", "jaw", "war_boar", "horse_body", "track", "rust_patches"))
vehicle = tag("orc_*_v")
hull = vehicle & armour
glows = mats("glow")
dirt = base & ~hexes(RIM, "#2a2724") & lum(0.2, 1) & ~mats("glow", "metal")

SCHEMES = [
    # the Redsun clan: plates and hulls lacquered blood-red, black cloth, flaps per pale red and black, the glyph
    # in sun-yellow, white war paint, hulls with a yellow skirt, red desert dust underfoot
    Scheme("redsun",
           keep(skin | glows | hexes(RIM)),
           halves(flaps & cloth, ["#9a1c14", "#1a1614"], axis="x", sharp=0.95),
           hem(hull, "#e0b028", width=1.4, sharp=0.95),
           ramp(armour, "#3a0806", "#c02a1a", mat="satin", lo=0.12, hi=0.4),
           to(glyph, "#f0c432"),
           to(warpaint, "#e8e0cc"),
           ramp(cloth, "#141110", "#3e3430", lo=0.14, hi=0.45),
           ramp(dirt, "#4a2216", "#a8603a"),
           ),
    # the Checkmaw mob in its war-parade best: yellow plates with chequered pauldrons, black-and-white chequered
    # flaps, black war paint, a red glyph, yellow hulls with chequered plating, grey ash underfoot
    Scheme("checkmaw",
           keep(skin | glows | hexes(RIM)),
           checks(flaps & cloth, ["#ece6d6", "#141210"], size=1.0, sharp=0.95),
           checks(tag("pauldron") & armour, ["#ece6d6", "#141210"], size=0.8, per="side", sharp=0.95),
           checks(vehicle & tag("plate", "slab", "stack") & armour, ["#ece6d6", "#141210"], size=1.4, sharp=0.95),
           ramp(armour, "#7a5408", "#f0c628", mat="satin", lo=0.12, hi=0.4),
           to(glyph, "#c41e14"),
           to(glyph_bg, "#f0c628"),
           to(warpaint, "#141210"),
           ramp(cloth, "#161412", "#3a3634", lo=0.14, hi=0.45),
           ramp(dirt, "#3e3c3a", "#8a8682"),
           ),
    # the Rimefang clan of the ice wastes: grey-blue hides, frost-white steel, snow-camouflaged rags and hulls,
    # blue woad, an ice-blue glyph, fires burning cold, a snowfield
    Scheme("rimefang",
           keep(hexes(RIM)),
           camo((cloth & ~flaps) | hull, ["#e6eaee", "#9aa6b2", "#56626e"], scale=1.6, seed=4,
                weights=(0.5, 0.3, 0.2), sharp=0.9),
           ramp(skin, "#2e3a44", "#9aaebc", mat="skin", lo=0.1, hi=0.5),
           ramp(armour, "#5a6672", "#c4ced8", mat="metal", lo=0.12, hi=0.4),
           to(flaps & cloth, "#e8ecf0"),
           to(glyph, "#9ad4ff"),
           to(warpaint, "#2a4c9a"),
           hsv(glows & hue(15, 60), h=195, s=0.55),
           ramp(cloth, "#3a4450", "#9aa6b2", lo=0.14, hi=0.45),
           ramp(dirt, "#a8b4c0", "#f2f6fa", mat="matte"),
           ),
]

KILT = hexes("#5a4a38")
GHILLIE = figure & ~skin & ~mats("metal", "glow") & ~tag("rifle", "head", "hand", "orc_face")
BOAR = hexes("#3e3328", "#1e1915", "#2a2420", "#5a463a")  # the war boar's hide, bristles, hooves and snout
OVERRIDES = {
    # the war boar keeps its own hide; the Rimefang ride grizzled grey boars, the Redsun a red-bristled breed
    "orc_cavalry": {"redsun": [ramp(BOAR, "#1e0e0a", "#7a3a22")],
                    "checkmaw": [exact({"#3e3328": "#3e3328", "#1e1915": "#1e1915", "#2a2420": "#2a2420",
                                        "#5a463a": "#5a463a"})],
                    "rimefang": [ramp(BOAR, "#2a2828", "#8a8480")]},
    # the berserker's clan war paint is laid on in orc_berserker()'s layout branch; his fur kilt takes the clan cloth
    "orc_berserker": {"redsun": [to(tag("warpaint"), "#c41e14"), to(KILT, "#7a1410")],
                      "checkmaw": [exact({"#ece6d6": "#ece6d6", "#141210": "#141210"}),
                                   checks(KILT, ["#ece6d6", "#141210"], size=1.0, sharp=0.95)],
                      "rimefang": [to(tag("warpaint"), "#2a4c9a"), ramp(KILT, "#a8b0b8", "#eef2f6")]},
    # the ghillie's rag strips: red desert scrub for the Redsun, ash and cinder for the Checkmaw
    "orc_ghillie": {"redsun": [camo(GHILLIE, ["#6a2a18", "#a8603a", "#3a2018"], scale=1.2, seed=3)],
                    "checkmaw": [camo(GHILLIE, ["#2a2826", "#5a5652", "#8a8682"], scale=1.2, seed=3)]},
    # the old orc in leathers: a red-lacquered harness, a chequered mantle, a white fur mantle
    "orc": {"redsun": [ramp(hexes("#6b4426"), "#3a0806", "#9a1c14", mat="satin")],
            "checkmaw": [checks(hexes("#6b4426"), ["#ece6d6", "#141210"], size=1.0, sharp=0.95)],
            "rimefang": [to(hexes("#6b4426"), "#e6eaee", mat="matte")]},
    # the cleaver-pike's haft is wood and leather, not snow-camouflaged cloth
    "orc_pike": {"rimefang": [camo(tag("cleaver_pike") & hexes("#3e2a1a", "#4e3522", "#6a5a3e"),
                                   ["#4a4038", "#4a4038", "#5a5048"], scale=1.6, seed=4)]},
}
