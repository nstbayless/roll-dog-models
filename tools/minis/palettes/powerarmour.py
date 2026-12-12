"""The power armour army (powerarmour.py, pa_): glacier, oathsworn, blight.

Original paint: gunmetal plate (PLATE #4c535a, PLATE_DK #2a2f34, weathered shades of the plate between, tagged
weather), olive trim plates (#5d6444, #41452f), an orange key sigil (#c8521e) and glowing orange chest chevron
(#ff6a24), red visors (#ff4a30), cyan power cores (#7ff4ff, cells #e8ffff), near-black undersuit (#141618),
olive-drab tabard and cape cloth (#3a3c30, #4e5040), dark gun metal (#24272a, #454a50), dirt bases. The medic wears
ivory plate (#d4d2ca) with red trim (#9a2a22); the cavalry horse is a dark grey (#2e2e30) with a black mane;
vehicles are tagged build.

Weapons keep a gun-metal finish in every scheme (their casings share the plate hex). The pilot's rank chevrons on
the curved pauldrons never read, so the pauldrons now carry company colours (glacier: a slate rim; oathsworn: one
ivory pauldron), and the chest chevron glow follows each scheme's light.
"""
from schemes import (Scheme, hue, hexes, mats, base, figure, lum, hsv, to, ramp, exact, keep, tag, camo, halves,
                     quarters, hem, stripes)

MEMBERS = dict(prefixes=("pa_",))

PLATE, PLATE_DK = "#4c535a", "#2a2f34"
OLIVE, OLIVE_DK = "#5d6444", "#41452f"
ACC, CHEV, VISOR = "#c8521e", "#ff6a24", "#ff4a30"
CORE, CELL = "#7ff4ff", "#e8ffff"
UNDER, CLOTH, CLOTH_LT = "#141618", "#3a3c30", "#4e5040"
GUN, GUN_LT, BLADE = "#24272a", "#454a50", "#b8c0c6"
GRIME, VERD, WORN, BAND = "#1c1e1f", "#2e2c26", "#646b72", "#0e1216"
RIM = "#2a2724"
SKINS = ("#8a5a3c", "#5a3a26")
MEDIC_W, MEDIC_R = "#d4d2ca", "#9a2a22"
HORSE, MANE = "#2e2e30", "#121212"
STRIPS = ("#6a6658", "#58554a", "#7a7462", "#4a4a40", "#62604e")  # the ghillie's rag strips

people = mats("skin") | hexes(*SKINS) | tag("hair", "brows", "beard")
veh = tag("build")
# the gunmetal plate and every weathered shade of it (cool grey, matte), but not the undersuit or gun metal
plate = figure & mats("matte") & hue(195, 230, smin=0.04, smax=0.32) & lum(0.17, 0.5) & ~hexes(UNDER)
olive = figure & hue(55, 85, smin=0.15, smax=0.45) & lum(0.2, 0.45) & ~mats("glow", "skin") & ~hexes(*STRIPS)
dirt = base & ~hexes(RIM) & ~mats("metal", "glow", "gloss")
weapon = tag("carbine", "rifle", "pistol", "shotgun", "launcher", "cannon", "twin_gun", "flamer_gun", "power_sword",
             "power_axe", "energy_blade", "power_wrench", "key_staff", "war_guitar", "grenade") & ~mats("glow")
pauldron = tag("pauldron") & ~tag("key_sigil", "cplate") & hexes(PLATE, PLATE_DK)
cloth = tag("ribbon", "cape", "mantle") & hexes(CLOTH, CLOTH_LT)


def gunmetal(body, trim):
    """Weapon casings (they share the plate and trim hexes) in a gun finish, frozen against the plate rules."""
    return [to(weapon & hexes(PLATE, PLATE_DK, GUN_LT), body, mat="metal"),
            to(weapon & hexes(OLIVE, OLIVE_DK), trim, mat="metal"), keep(weapon)]


SCHEMES = [
    # a winter chapter: snow-white plate shaded in cold grey, slate-blue trim and pauldron rims, crimson keys,
    # ice-blue visors and chevron, grey cloth with a crimson hem, a snowfield underfoot
    Scheme("glacier",
           keep(people),
           *gunmetal("#3a4048", "#2a3a50"),
           hem(pauldron, "#3e526e", width=0.55, edge="low", per="side", sharp=0.97),
           hem(cloth, "#b0201c", width=0.7, edge="low", per="tag", sharp=0.97),
           camo(veh & hexes(PLATE, PLATE_DK), [None, "#8e98a4", "#4a5462"], scale=3.6, seed=4,
                weights=(0.55, 0.28, 0.17), sharp=0.92),
           exact({UNDER: "#56606c", CLOTH: "#5c636c", CLOTH_LT: "#7a828c",
                  OLIVE: "#3e526e", OLIVE_DK: "#2b3a50",
                  ACC: "#b0201c", CHEV: "#8fe6ff", VISOR: "#7fe4ff", CORE: "#aef2ff",
                  GRIME: "#9aa4ae", VERD: "#8a949e", WORN: "#f2f4f6",
                  MEDIC_W: "#f2f4f6", MEDIC_R: "#b0201c"}),
           ramp(plate, "#a8b2bc", "#f2f4f7", lo=0.17, hi=0.45),
           ramp(olive, "#2b3a50", "#4e6482"),
           ramp(dirt, "#8a96a2", "#eef2f6", lo=0.15, hi=0.5),
           ramp(hexes(*STRIPS), "#b8bec4", "#eef0f2"),
           ),
    # parade dress: oxblood-lacquered plate with one ivory pauldron, gilded trim, a quartered black-and-ivory
    # tabard, gold chevrons and visors, black gun casings
    Scheme("oathsworn",
           keep(people | base),
           *gunmetal("#1c1a1e", "#c9a24a"),
           halves(pauldron, ["#e6dcc0", None], axis="x", at=0.5, sharp=0.98),
           quarters(tag("ribbon") & hexes(CLOTH, CLOTH_LT), ["#16141a", "#e6dcc0"], per="tag", sharp=0.98),
           hem(tag("cape", "mantle") & hexes(CLOTH, CLOTH_LT), "#c9a24a", width=0.8, sharp=0.97, mat="metal"),
           exact({UNDER: "#120e10", CLOTH: ("#1c1a20", "satin"), CLOTH_LT: ("#2c2a32", "satin"),
                  OLIVE: ("#c9a24a", "metal"), OLIVE_DK: ("#8a6a2c", "metal"),
                  ACC: "#ece4cc", CHEV: "#ffc94a", VISOR: "#fff0b0", CORE: "#ffd98a", CELL: "#fff6e0",
                  GRIME: "#4a1014", VERD: "#5a1a1e", WORN: "#c8605a",
                  MEDIC_W: "#f0eadc", MEDIC_R: ("#c9a24a", "metal")}),
           ramp(plate, "#4a0c10", "#b0302c", mat="satin", lo=0.17, hi=0.45),
           ramp(olive, "#8a6a2c", "#e0c06a", mat="metal"),
           ramp(hexes(*STRIPS), "#2a0c10", "#5a1a1e"),
           ),
    # fallen to the warp: bruise-violet plate mottled with rot, bone trim, sickly green keys, glows and visors,
    # a flayed-red tabard with bone bands, a scorched purple-grey ground
    Scheme("blight",
           keep(people),
           *gunmetal("#3a3026", "#857a5c"),
           camo((plate | veh & hexes(PLATE, PLATE_DK)) & ~tag("helm", "weather"), [None, "#3e4a1e", "#5a3a5e"],
                scale=1.6, seed=9, weights=(0.62, 0.2, 0.18), sharp=0.85),
           stripes(tag("ribbon") & hexes(CLOTH, CLOTH_LT), [None, "#bfb08a"], width=0.55, count=None, per="tag",
                   sharp=0.97),
           exact({UNDER: "#1a0e18", CLOTH: "#4a1e1c", CLOTH_LT: "#5e2a24",
                  OLIVE: "#bfb08a", OLIVE_DK: "#857a5c",
                  ACC: "#7aa22e", CHEV: "#a6ff3a", VISOR: "#c8ff3a", CORE: "#b6ff5a", CELL: "#f0ffd0",
                  GRIME: "#2a1a24", VERD: "#3a4a1a", WORN: "#8a6a90",
                  MEDIC_W: "#c8bf9e", MEDIC_R: "#5e8a24"}),
           ramp(plate, "#2a1832", "#6e4a7a", lo=0.17, hi=0.45),
           ramp(olive, "#857a5c", "#d8ccaa"),
           hsv(figure & mats("glow") & hue(170, 200), h=95),
           ramp(dirt, "#2a2028", "#6a5a62", lo=0.15, hi=0.5),
           ramp(hexes(*STRIPS), "#3a2a2e", "#6a4a48"),
           ),
]

OVERRIDES = {  # per model, appended to that scheme's rules (so they win)
    "pa_cavalry": {"glacier": [exact({HORSE: "#e8e6e2", MANE: "#8a8e94"})],          # a white charger
                   "oathsworn": [exact({HORSE: "#5a3420", MANE: "#1a1210"})],        # a polished bay
                   "blight": [exact({HORSE: "#8e8f7e", MANE: "#3a3a30"})]},          # a pale horse
    "pa_necromancer": {"glacier": [exact({"#7dff8a": "#9ae4ff"})],
                       "oathsworn": [exact({"#7dff8a": "#ffd27a"})],
                       "blight": [exact({"#7dff8a": "#e04ad8"})]},                    # warp-pink soul light
}
