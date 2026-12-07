"""The marines (marines.py, mr_): sand viper, tiger line, harbour night.

Original paint: woodland camo (olive #56633a fatigues with hand-placed blotches of brown #6a5236, black #22231f and
tan #7f8c52, tagged camo / paint_blotches), black-green armour (satin #2b2e2a, #3c403a), grey-green rear plates
(#626a5c, metal #a3aa98), khaki webbing (#6f6a48), black boots, dark gun metal (#262826, #4a4d48), red lenses
(#ff3a2a), amber lamps (#ffb040), brass (#c49a3a); bases of olive earth (#5a543a), rock (#6a6656) and grass
(#4f6a2e). Vehicles are tagged build.

Every scheme lays a NEW camouflage over the fatigues, helmet covers and vehicle hulls (patterns, not hue shifts):
three-tone desert blotches, jungle tiger stripes, small-cell urban blotches.
"""
from schemes import (Scheme, hue, hexes, mats, base, figure, lum, hsv, to, ramp, exact, keep, tag, camo, stripes)

MEMBERS = dict(prefixes=("mr_",))

OLIVE, BROWN, BLACK, TAN = "#56633a", "#6a5236", "#22231f", "#7f8c52"
ARMOR, ARMOR_LT, POLY = "#2b2e2a", "#3c403a", "#3a3c34"
WEB = "#6f6a48"
LENS, GLOW = "#ff3a2a", "#ffb040"
GROUND, ROCK, GRASS, RIM = "#5a543a", "#6a6656", "#4f6a2e", "#2a2724"
SKINS = ("#8a5a3c", "#e0b48e", "#5a3a26", "#c99a72", "#f0c8a8", "#a8764e", "#604d3d", "#af8c6f")
HAIRS = ("#1a1512", "#3a2a1a", "#6a4a2a", "#a8783a")

people = mats("skin") | hexes(*SKINS, *HAIRS) | tag("hair", "brows", "face_paint")
veh = tag("build")
# the fatigues and helmet covers (olive cloth plus the woodland blotches) and the hulls (olive plus their blotches)
fatigue = figure & ~veh & (hexes(OLIVE) | tag("camo") & hexes(BROWN, BLACK, TAN)) & ~tag("hand")
hull = veh & (hexes(OLIVE) | tag("paint_blotches", "mr_camo")) & ~tag("track", "tyre", "running_gear")
# the rest of the kit and ghillie: olive-to-khaki shades on the figure (not vivid leaves and moss)
drab = figure & hue(35, 110, smin=0.12, smax=0.52) & ~mats("glow", "skin", "metal", "clear") & lum(0.12, 0.7)
dirt = base & ~hexes(RIM) & ~mats("metal", "glow", "gloss")
leaf_t = figure & tag("leaf", "frond", "leaf_tufts", "leaf_cluster", "vine", "moss")
leaves = leaf_t & hue(70, 140, smin=0.2)


def ground(earth, rock, grass):
    """The base's earth, rock and grass (their hexes also paint things on the figure, which keep their own rules)."""
    gnd = base & hexes(GROUND, ROCK, GRASS)
    return [to(base & hexes(GROUND), earth), to(base & hexes(ROCK), rock), to(base & hexes(GRASS), grass), keep(gnd)]


SCHEMES = [
    # desert regiment: three-tone sand, coyote and earth blotches, dark coyote composite pads, amber lenses,
    # a dune base
    Scheme("sand viper",
           keep(people),
           camo(fatigue, ["#cbb48a", "#9a7a52", "#6a5034"], scale=1.7, seed=21, weights=(0.5, 0.3, 0.2),
                sharp=0.9),
           camo(hull, ["#c4aa7e", "#8e7048", "#5e4a30"], scale=4.2, seed=8, weights=(0.5, 0.3, 0.2), sharp=0.92),
           exact({OLIVE: "#cbb48a", BROWN: "#7a5638", BLACK: "#4a3a2c", TAN: "#d8c49a",
                  ARMOR: ("#4a3e30", "satin"), ARMOR_LT: ("#64563f", "satin"), POLY: "#3e3428", WEB: "#8a7454",
                  LENS: "#ffb040"}),
           *ground("#c2a06a", "#a8906c", "#9a8a4a"),
           ramp(leaves, "#6a5a30", "#b09a62", lo=0.15, hi=0.55), keep(leaf_t),   # sun-dried scrub
           ramp(drab, "#5a4632", "#d8c49a", lo=0.12, hi=0.6),
           ramp(dirt, "#8a6e48", "#dcc08a", lo=0.15, hi=0.5),
           ),
    # river jungle: green, black and brown tiger stripes slanting across the fatigues and hulls, black pads,
    # green lenses, a dark wet base
    Scheme("tiger line",
           keep(people),
           stripes(fatigue, ["#5e7034", "#1c1e16", "#5e7034", "#6a5232", "#5e7034", "#1c1e16", "#3e4e24"],
                   width=0.42, axis=(0.35, 0.15, 1.0), frame="model", sharp=0.92),
           stripes(hull, ["#566a30", "#1c1e16", "#566a30", "#5e4a2e", "#3a4a22", "#1c1e16"], width=1.1,
                   axis=(0.45, 0.6, 1.0), frame="model", sharp=0.94),
           exact({OLIVE: "#5e7034", ARMOR: ("#1a1c18", "satin"), ARMOR_LT: ("#30352a", "satin"), POLY: "#22241e",
                  WEB: "#4a4a2c", LENS: "#5aff6a"}),
           *ground("#3a3424", "#4e4c40", "#3e6a24"),
           ramp(drab, "#262a1a", "#6a7a40", lo=0.12, hi=0.6),
           ramp(dirt, "#2a2618", "#5a5438", lo=0.15, hi=0.5),
           ),
    # night harbour raid: small-cell slate, charcoal and blue-grey urban blotches, satin-black pads,
    # green night-vision lenses, wet asphalt and concrete underfoot
    Scheme("harbour night",
           keep(people),
           camo(fatigue, ["#5a6472", "#2e343e", "#8a929c", "#1c2028"], scale=0.9, seed=13,
                weights=(0.35, 0.3, 0.15, 0.2), sharp=0.95),
           camo(hull, ["#4a525e", "#2a2e36", "#7a828c"], scale=2.6, seed=5, weights=(0.45, 0.35, 0.2), sharp=0.95),
           exact({OLIVE: "#4a525e", BROWN: "#2e343e", BLACK: "#16181c", TAN: "#8a929c",
                  ARMOR: ("#16181c", "satin"), ARMOR_LT: ("#2c3038", "satin"), POLY: "#1c1f24", WEB: "#2a303a",
                  LENS: "#4dff7a"}),
           *ground("#2a2c30", "#55585e", "#3a3e44"),
           ramp(leaves, "#262c28", "#4e5a50", lo=0.15, hi=0.55), keep(leaf_t),   # rubble weeds
           ramp(tag("sandbag", "sandbag_row", "sandbag_wall", "hesco_wall"), "#3e3e3a", "#76746c", lo=0.2, hi=0.6),
           keep(tag("sandbag", "sandbag_row", "sandbag_wall", "hesco_wall")),
           ramp(drab, "#141820", "#4e5e74", lo=0.12, hi=0.6),
           ramp(dirt, "#1e2024", "#5a5e66", lo=0.15, hi=0.5),
           ),
]

OVERRIDES = {}
