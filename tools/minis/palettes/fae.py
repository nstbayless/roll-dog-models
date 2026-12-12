"""The misremembered army (the deep-wood fae, anything named fmr_): maytide, gloaming, deadfall.

No skin may show on a fern soldier in any scheme: gloves and wraps stay leather, gauze or bark colours, and
nothing here is mapped to a flesh tone.

Original paint: leaf-green leggings and sleeves (satin #24421d, #2a4a22), pine and needle greens (#3e5c32, #2c4a26),
cedar vests and helms (satin #9a5a36, #c4845a, #6a3a22), bark (#4a3424, #6e5238), grey nightgown gauze (#9c9a96,
#8c8a86, #7e7c78, #bcbab4), moss and fern (#5a7a2e, #5a8a32, #8ab04a), lichen (#a8b890), antler (#d8c8a4), bronze
helms (#84703f, taking pewter, dusk silver or verdigris), bramble (#4a2a30), amber light (#f0a020), berries
(#9a1830); turf bases with pinecones.

Parts split by tag: the leaf-scale armour (leaf_scales) takes its own colour apart from the leaf-green leggings
and sleeves; the gauze nightgown, the kit fronds and the cedar vests each take theirs; the log hulls' cut faces
(log_face) show the scheme's heartwood.
"""
from schemes import (Scheme, hue, hexes, mats, base, figure, lum, hsv, to, ramp, exact, keep, tag,
                     camo, hem, stripes, darker)

MEMBERS = dict(prefixes=("fmr_",), names=("fae_bean_sidhe", "fae_elk_knight", "fae_knight", "fae_owl_wizard",
                                         "fae_grenade_fairy"))  # fae-category models painted as the army

LEAF, LEAF_LT, PINE, PINE_DK, NEEDLE = "#24421d", "#2a4a22", "#3e5c32", "#2a4224", "#2c4a26"
CEDAR, CEDAR_LT, CEDAR_DK = "#9a5a36", "#c4845a", "#6a3a22"
BARK, BARK_LT = "#4a3424", "#6e5238"
GAUZE, GAUZE_DK, GAUZE_MD, GAUZE_TIP, GAUZE2 = "#9c9a96", "#8c8a86", "#aaa9a4", "#bcbab4", "#7e7c78"
MOSS, FERN, FERN_LT, LICHEN = "#5a7a2e", "#5a8a32", "#8ab04a", "#a8b890"
ANTLER, AMBER, BERRY, CONE = "#d8c8a4", "#f0a020", "#9a1830", "#7a4a2a"
BRAMBLE, THORN = "#4a2a30", "#c8b898"
BRONZE, BRONZE_DK, VERDI, DUST = "#84703f", "#6e5c38", "#66704c", "#968660"
TURF, GRASS, ROCK = "#4a5634", "#4a7a2a", "#6a6a58"
RIM = "#2a2724"
WICKER = "#a8844e"

greens = figure & hue(70, 150, smin=0.2) & ~mats("glow", "skin")
gauze = figure & hexes(GAUZE, GAUZE_DK, GAUZE_MD, GAUZE_TIP, GAUZE2)
cedar = figure & hexes(CEDAR, CEDAR_LT, CEDAR_DK)
glows = mats("glow")
scales = tag("leaf_scales") & greens
fronds = tag("frond") & greens
logface = tag("log_face") & cedar
helms = figure & hexes(BRONZE, BRONZE_DK, VERDI, DUST)
ground = base & ~hexes(RIM) & ~mats("glow")
turf = ground & hue(60, 150, smin=0.15)

SCHEMES = [
    # Maytide, the spring court: fresh-green leaf armour over moss leggings, blossom-pink fronds, white petal gauze
    # with a pink hem, silver-birch bark for cedar (white, flecked black), blossom-pink light, a flowering meadow
    Scheme("maytide",
           camo(cedar & ~logface, [None, "#2a2622"], scale=0.35, seed=3, weights=(0.85, 0.15), sharp=0.95),
           hem(gauze, "#e89ab4", width=0.6, sharp=0.95),
           ramp(scales, "#2a6a1a", "#9ae05a"),
           ramp(fronds, "#a0406a", "#f4b4cc"),
           ramp(greens, "#1e3a16", "#5a8a3a"),
           ramp(gauze, "#d8d4d0", "#fbf8f6"),
           ramp(cedar, "#b0a898", "#efebe2"),
           exact({AMBER: ("#ff9ac4", "glow"), BERRY: "#e05a8a", BRAMBLE: "#3a4a2a", LICHEN: "#d8e8b0"}),
           ramp(helms, "#8a9080", "#e4e8d8", mat="metal"),
           ramp(turf, "#3a6a24", "#8ac050"),
           ),
    # the Gloaming, the court of dusk: blue-violet leaf armour hemmed in silver, midnight leggings, teal fronds,
    # indigo gauze, black-walnut wood, moth-blue light, a dusk-blue moss floor
    Scheme("gloaming",
           hem(scales, "#c8d0e0", width=0.35, mat="metal", sharp=0.95),
           ramp(scales, "#1a1a4a", "#6a5ac0"),
           ramp(fronds, "#0e3a3e", "#3aa0a0"),
           ramp(greens, "#0e1226", "#2a3a6a"),
           ramp(gauze, "#1a1a3a", "#4a4a7a"),
           ramp(cedar, "#1a120e", "#5a4232"),
           ramp(figure & hexes(BARK, BARK_LT), "#120e0c", "#3a2e28"),
           exact({AMBER: ("#7ab8ff", "glow"), BERRY: "#4a2a8a", LICHEN: "#8a9ab8", ANTLER: "#c8ccd8"}),
           ramp(helms, "#2e3250", "#9aa0c8", mat="metal"),
           ramp(turf, "#1a2a3a", "#3a5a6a"),
           ),
    # Deadfall, the rot come into the wood: leaf armour gone to dead-brown, blotched black with rot, bone-white
    # dead bracken, mould-grey gauze, charred grey wood, a sick yellow light, a floor of dead leaf litter
    Scheme("deadfall",
           camo(scales, [None, "#1a1410"], scale=0.4, seed=8, weights=(0.7, 0.3), sharp=0.9),
           ramp(scales, "#3a2410", "#9a7040"),
           ramp(fronds, "#8a8270", "#e0d8c0"),
           ramp(greens, "#1e1a14", "#4a4232"),
           ramp(gauze, "#4a5a40", "#a8b490"),
           ramp(helms, "#1e3a30", "#6a9a80", mat="satin"),
           ramp(cedar, "#1e1c1c", "#6a6662"),
           exact({AMBER: ("#e0e040", "glow"), BERRY: "#2a2a1a", LICHEN: "#8a8a6a", BRAMBLE: "#2a2024"}),
           ramp(turf, "#3a2a18", "#7a5a30"),
           ),
]

# the owl wizards: #7a6248 the feather robe, #b89a72 its pale barring, #8a7a5a the facial disc and talons,
# #e8dcc4 the breast down, #c8ffb0 the spell light; each scheme makes them a different owl
_OWL = {
    "maytide": [exact({"#7a6248": ("#c89a52", "satin"), "#b89a72": ("#f4ead6", "satin"),     # a barn owl
                       "#8a7a5a": ("#f8f2e8", "satin"), "#e8dcc4": "#fbf6ee",
                       "#c8ffb0": ("#ffb0d0", "glow"), "#c8862a": "#2a1a10"})],
    "gloaming": [exact({"#7a6248": ("#3a4260", "satin"), "#b89a72": ("#8a96b8", "satin"),    # a dusk owl
                        "#8a7a5a": ("#5a6488", "satin"), "#e8dcc4": "#b8c0d8",
                        "#c8ffb0": ("#8ac4ff", "glow"), "#c8862a": "#e8e0a0"})],
    "deadfall": [exact({"#7a6248": ("#3a2a3c", "satin"), "#b89a72": ("#7a6080", "satin"),    # a carrion owl
                        "#8a7a5a": ("#4a3a48", "satin"), "#e8dcc4": "#a898a0",
                        "#c8ffb0": ("#e0e040", "glow"), "#c8862a": "#9ab040"})],
}
# the bean sidhe: #8a949c and #b8c4cc the shroud, #f0f2f0 its torn hems, #d8e0e4 the pale face, #c8ccd0 the
# hair, #b8c8d0 the keening breath
_BEAN = {
    "maytide": [exact({"#8a949c": "#c8a0b0", "#b8c4cc": "#f0d4de", "#f0f2f0": "#fff4f8",       # a blossom wraith
                       "#d8e0e4": ("#f0e6ea", "satin"), "#c8ccd0": "#f4e0e8", "#b8c8d0": ("#ffb0d0", "glow")})],
    "gloaming": [exact({"#8a949c": "#2a2a5a", "#b8c4cc": "#5a5a9a", "#f0f2f0": "#a8b0e0",       # a dusk wraith
                        "#d8e0e4": ("#b8c0e0", "satin"), "#c8ccd0": "#d8dcf0", "#b8c8d0": ("#7ab8ff", "glow")})],
    "deadfall": [exact({"#8a949c": "#463e52", "#b8c4cc": "#6e6484", "#f0f2f0": "#b4aab4",       # a plague wraith
                        "#d8e0e4": ("#9c94a0", "satin"), "#c8ccd0": "#8a8a70", "#b8c8d0": ("#e0e040", "glow")})],
}
# the elk knight's elk: #7a5a3a the coat, #3e2c1c and #2a2018 its mane and hooves, #c8b088 the rump and belly
ELK_COAT = hexes("#7a5a3a")
_ELK = {
    "maytide": [exact({"#7a5a3a": "#a8602a", "#3e2c1c": "#4a2414", "#c8b088": "#f0e2c8"}),   # a dappled fallow deer
                camo(ELK_COAT, [None, "#f4ead8"], scale=0.35, seed=4, weights=(0.82, 0.18), sharp=0.95)],
    "gloaming": [exact({"#7a5a3a": "#4a5068", "#3e2c1c": "#1e2030", "#c8b088": "#9aa4c0"})],  # a dusk-grey elk
    "deadfall": [exact({"#7a5a3a": "#3e3038", "#3e2c1c": "#1e161c", "#c8b088": "#8a8070"})],  # a starveling
}

OVERRIDES = {"fae_owl_wizard": _OWL, "fae_bean_sidhe": _BEAN, "fae_elk_knight": _ELK}
