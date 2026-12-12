"""The Legion (legion.py and every lg_ model, vehicles included): bluecoat, sirocco, jubilee.

Original paint: brown wool (WOOL #6b4a2b, WOOL_DK #523720) over darker, greyer wool breeches (TROUSERS #564432), khaki puttees and webbing (#7a6244), brick-red
leather pads (PAD #9a3f2a, PAD_DK #62251a), dark leather and boots, brass, gunmetal steel, olive-drab helmets
(#5a5040), teal arcane glow; vehicles in olive-brown satin (#5e5238 / #3e3626); dark rubble bases.

The three schemes are three regiments of the same army:
- bluecoat: the line regiments in horizon-blue greatcoats and steel helmets, tricolour colours, vehicles in a
  blue-grey and slate disruptive camouflage, a wet grey mud field;
- sirocco: the desert column in sun-bleached drill, ochre pads, sun-faded sand helmets, vehicles in a three-tone
  sand, earth and sage camouflage, dune sand underfoot;
- jubilee: the household guard on parade: scarlet tunics over dark blue-grey trousers, pipeclayed webbing, navy
  pads, black lacquer and polished brass, quartered colours with a gold hem, coach-green lacquered vehicles with a gold line, swept flagstones.
The colour-bearer's banner is tagged "banner" (legion.py lg_bearer); the officer gets a gold sash on parade
(lg_officer's layout branch).
"""
from schemes import (Scheme, hexes, mats, base, figure, tag, hsv, to, ramp, exact, keep,
                     stripes, halves, checks, camo, hem, chevron)

MEMBERS = dict(prefixes=("lg_",))

SKINS = ("#b98a60", "#e0b48e", "#7a5034", "#d9a679", "#9a6a46", "#d9a882")
HAIR = "#1a1512"
WOOL, WOOL_DK, KHAKI = "#6b4a2b", "#523720", "#7a6244"
TROUSERS = "#564432"  # breeches and trousers: each scheme gives them their own shade of the tunic's wool
LEATHER, BOOT, BRASS, STEEL, WOOD = "#4e2f1a", "#2a1c14", "#c49a3a", "#5c6066", "#6e4524"
RED, PAD, PAD_DK, HELM, WHITE = "#8c2a22", "#9a3f2a", "#62251a", "#5a5040", "#e8e4d8"
OLIVE, OLIVE2, JERRY = "#5d6650", "#4f5440", "#4f5a46"  # packs, sandbag sacking, jerrycans
ARCANE = "#3fc6b4"
VBODY, VDARK, VTRACK, VSAND, VTANK = "#5e5238", "#3e3626", "#4a3a26", "#8a7a5a", "#8a7a52"
CAR, CAR_DK = "#2e3a4e", "#1a1a1e"
HORSE = "#6a3e22"
GROUND, ROCK, FLAG = "#55524d", "#7a756d", "#6a665f"

people = mats("skin") | hexes(*SKINS, HAIR)
banner = tag("banner")
hull = figure & hexes(VBODY, VDARK, CAR, CAR_DK, VTANK) & ~tag("rivet*", "slit", "lamp", "rust*")
running = tag("track", "tyre", "running_gear", "wheel*", "spare")  # tracks, tyres, wheels stay dark iron and rubber
ground = base & hexes(GROUND, ROCK, FLAG)
horse = tag("horse_body") & hexes(HORSE)

SCHEMES = [
    Scheme("bluecoat",
           keep(people | running),
           # the tricolour: navy, white, madder in pales
           stripes(banner, ["#1f2c5a", "#e8e6de", "#9a1e22"], count=3, axis="x", sharp=0.95),
           hem(banner, "#c49a3a", width=0.35, sharp=0.95, mat="metal"),
           camo(hull, [None, "#2e3a4a", "#9aa6b4"], scale=4.5, seed=3, weights=[0.5, 0.3, 0.2], sharp=0.97),
           exact({WOOL: "#5f7896", WOOL_DK: "#455a74", TROUSERS: "#384256", KHAKI: "#8b8f8c",
                  HELM: ("#6e767e", "metal"), PAD: "#8e2126", PAD_DK: "#5c1418", RED: "#8e2126",
                  LEATHER: "#2e2620", OLIVE: "#5a6470", OLIVE2: "#6e6e66", JERRY: "#4a5664",
                  ARCANE: "#7cc4ff", HORSE: "#8c8a88",
                  VBODY: "#5d6e84", VDARK: "#46546a", VTRACK: "#3a3e44", VSAND: "#7a808a", VTANK: "#5d6e84",
                  CAR: "#5d6e84", CAR_DK: "#2c3440",
                  GROUND: "#4a4844", ROCK: "#6a6862", FLAG: "#5a5650"}),
           ),
    Scheme("sirocco",
           keep(people | running),
           # a sand field with an ochre chevron
           halves(banner, ["#b86a28", "#e0d0a0"], axis="x", at=0.5, sharp=0.97),   # ochre and sand per pale
           camo(hull, [None, "#8a6440", "#7a7e5c"], scale=3.2, seed=11, weights=[0.5, 0.28, 0.22], sharp=0.97),
           exact({WOOL: "#b39a6a", WOOL_DK: "#8e7a52", TROUSERS: "#7e6e54", KHAKI: "#d6c8a2",
                  HELM: "#c4b08a", PAD: "#b0703c", PAD_DK: "#7a4a28", RED: "#b8682a",
                  LEATHER: "#7a5232", BOOT: "#4a3020", OLIVE: "#a8956a", OLIVE2: "#b8a478", JERRY: "#8a7a52",
                  ARCANE: "#ff9a4a", HORSE: "#b08848",
                  VBODY: "#c2a874", VDARK: "#9a8458", VTRACK: "#5a4a34", VSAND: "#c8b488", VTANK: "#c2a874",
                  CAR: "#c2a874", CAR_DK: "#8a7656",
                  GROUND: "#c8ae7c", ROCK: "#a88e64", FLAG: "#b89e70"}),
           ramp(base & ~hexes("#2a2724") & ~mats("glow") & ~ground, "#6a5636", "#d6c094"),
           ),
    Scheme("jubilee",
           keep(people | running),
           checks(banner, ["#1c2650", "#ece6d6"], size=1.9, sharp=0.97),            # chequy navy and white
           chevron(hull & hexes(VBODY, CAR, VTANK), "#c8a040", width=0.35, at=0.62, slope=0.0, sharp=0.95,
                   mat="metal", per="tag"),                  # a gold coachline round the body
           exact({WOOL: "#a51d1d", WOOL_DK: "#741319", TROUSERS: "#2e3444",
                  HELM: ("#16161a", "gloss"), PAD: "#1f2a52", PAD_DK: "#141c38", RED: "#1f2a52",
                  LEATHER: ("#18151a", "gloss"), BOOT: ("#101012", "gloss"),
                  BRASS: ("#e6bd4c", "metal"), STEEL: ("#b8bdc4", "metal"),
                  OLIVE: "#e4ded0", OLIVE2: "#8a7a58", JERRY: "#1f4030",
                  ARCANE: "#d070ff", HORSE: "#1c1614",
                  VBODY: ("#1f4030", "gloss"), VDARK: ("#12281d", "gloss"), VTRACK: "#1e1e1e",
                  VSAND: "#2a2a2a", VTANK: ("#1f4030", "gloss"),
                  CAR: ("#7a1018", "gloss"), CAR_DK: ("#101012", "gloss"),
                  GROUND: "#8a857c", ROCK: "#a8a296", FLAG: "#b4aea2"}),
           to(hexes(KHAKI), "#ece8dc"),                       # not exact(), so a model's override can still win
           ),
]

OVERRIDES = {
    # the emplacement's sandbags share the khaki: keep them sacking, not pipeclayed white, on parade
    "lg_emplacement": {"jubilee": [exact({KHAKI: "#8a7a58"})]},
}
