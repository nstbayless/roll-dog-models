"""The raiders (rd_*, their vehicles and the wasteland bus): chrome saints, ash wolves, sump rats.

Original paint: dusty leather and scrap, rust, oxblood-and-bone gang colours (CLUB #7a1e16 / #d8c890 on the
back_patch), dyed mohawks (tagged mohawk), black or red war paint (war_paint), sun-faded cloth, denim trousers,
desert-sand bases; vehicles (tagged build) in scrap grey, rust-brown and red-brown panels with bone stripes, flame
and skull decals.

Three rival gangs, each with its own pattern: race checks on the Saints' scrap plates and car fenders, scavenged
snow camo on the Wolves' trousers and whitewashed hulls, hazard stripes on the Rats' plates and vehicles.
"""
from schemes import (Scheme, Rule, hue, hexes, mats, base, figure, lum, sat, hsv, to, ramp, exact, keep, tag, camo,
                     checks, stripes, rgbhex)
import palette as pal_

MEMBERS = dict(prefixes=("rd_",), names=("wasteland_bus",), categories=("raiders (faction)",))

RUST, SCRAP, SCRAP_DK, RUBBER = "#8a5232", "#7a7068", "#4d4844", "#1d1c1c"
LEATHER, LEATHER_DK, CLOTH, DUST = "#4a3022", "#2e1e16", "#6b5a48", "#a58a64"
BRASS, WOOD, CHROME, DENIM = "#b08a3a", "#6a4a2e", "#c9ccd1", "#4a5a6a"
CLUB, CLUB_LT, INK = "#7a1e16", "#d8c890", "#151515"
GROUND, ROCK, RIM = "#9a7f5a", "#8a7a64", "#2a2420"
V_METAL = "#8e8a82"                                                     # vehicle bare metal
HULL_GREY, HULL_RUST, HULL_RED, HULL_BUS, HULL_TAN = "#56544a", "#6e4c38", "#5a2e26", "#746a52", "#7e5a40"
HULL_OXB, HULL_OLIVE, PATCH, PATCH_LT, STRIPE = "#58241e", "#56603a", "#8e3e1e", "#9a5a26", "#bfb28c"
HULL_TEAL = "#2e3a34"
HULLS = (HULL_GREY, HULL_RUST, HULL_RED, HULL_BUS, HULL_TAN, HULL_OXB, HULL_OLIVE, HULL_TEAL, "#8a8068")

skin = mats("skin") | hexes("#c08a62", "#9a6a4a", "#9a6648", "#d0a080", "#7a4e32", "#b37650", "#c89a74", "#5a3a2a")
# the gangs recruit from everywhere: each gang moves every raider a different number of steps along a light-to-dark
# skin scale, so the same model shows four different skin tones across original + 3 schemes. A paint keeps its
# offset from its nearest tone, so cheeks, lips and shading survive.
TONES = ("#f2d0b4", "#dcb08a", "#c08a62", "#9a6a48", "#704630", "#4a2e20")
_TL = [pal_.lin(pal_.hex01(t)) for t in TONES]


def reskin(step):
    def ch(p):
        c = pal_.lin(pal_.hex01(p.orig))
        i = min(range(len(TONES)), key=lambda j: abs(float(c.mean()) - float(_TL[j].mean())))
        p.hex = rgbhex(pal_.srgb(c / _TL[i] * _TL[(i + step) % len(TONES)]))
        p.frozen = True
    return Rule(skin & figure, ch)


people = skin | tag("beard", "brows", "hair", "chest_hair") & ~tag("mohawk")
glow = mats("glow")
veh = tag("build")
hull = veh & hexes(*HULLS, PATCH, PATCH_LT) & ~tag("tyre", "running_gear", "spare", "decal", "jerrycan", "lamp",
                                                     "stack", "skull3d")
mohawk = tag("mohawk") & ~mats("skin")
paint = tag("war_paint") & ~mats("skin")
plates = figure & ~veh & tag("scrap_plate", "hubcap_pauldron", "sign_pauldron", "welding_bib") & ~tag("rivets")
browns = figure & hue(5, 62, smin=0.18) & ~mats("skin", "glow", "metal")   # leather, cloth, rags, wood, paint

SCHEMES = [
    # a glam road-war gang: polished chrome scrap, candy-red enamel, black patent leather, platinum mohawks, red
    # war paint, black-and-white race checks on their plates and fenders
    Scheme("chrome saints",
           reskin(3),
           keep(people | glow),
           checks(plates & ~hexes(CHROME), ["#f2f1ee", "#141214"], size=0.55, sharp=0.97, mat="gloss"),
           checks(veh & tag("fender") & ~hexes(RUBBER), ["#f2f1ee", "#141214"], size=0.9, sharp=0.97, mat="gloss"),
           ramp(mohawk, "#b8b0a0", "#f4f0e6", lo=0.1, hi=0.7), keep(mohawk),
           to(paint, "#b0101e"), keep(paint),
           exact({SCRAP: ("#b9bfc7", "metal"), SCRAP_DK: ("#7d848d", "metal"), V_METAL: ("#d2d6dc", "metal"),
                  RUST: ("#a8142a", "gloss"), CLUB: ("#c41030", "gloss"), CLUB_LT: ("#f2f1ee", "gloss"),
                  LEATHER_DK: ("#141214", "gloss"), LEATHER: ("#231c1e", "gloss"), BRASS: ("#e6c45a", "metal"),
                  CLOTH: "#2b2b31", DUST: "#4c4c58", DENIM: ("#18181c", "gloss"),
                  HULL_GREY: ("#a8142a", "gloss"), HULL_RUST: ("#a8142a", "gloss"), HULL_RED: ("#a8142a", "gloss"),
                  HULL_BUS: ("#a8142a", "gloss"), HULL_TAN: ("#c41030", "gloss"), HULL_OXB: ("#7c0c1e", "gloss"),
                  HULL_OLIVE: ("#141214", "gloss"), HULL_TEAL: ("#141214", "gloss"), "#8a8068": ("#c41030", "gloss"),
                  PATCH: ("#f2f1ee", "gloss"), PATCH_LT: ("#f2f1ee", "gloss"), STRIPE: ("#f2f1ee", "gloss")}),
           ramp(browns, "#121014", "#55515c", mat="satin", lo=0.1, hi=0.8),
           ),
    # the frozen north after the bombs: bleached rags, scavenged snow-camo trousers, frost-grey scrap, navy-and-white
    # gang colours, ice-blue mohawks, blue woad, whitewashed hulls scraped to grey, ash-snow bases
    Scheme("ash wolves",
           reskin(2),
           keep(people | glow),
           camo(figure & tag("trousers") & ~mats("skin"), ["#d8dcdf", "#9aa0a6", "#5e646a"], scale=1.5, seed=17,
                weights=(0.45, 0.33, 0.22), sharp=0.9),
           camo(hull, [None, "#7e868e", "#3e444a"], scale=3.4, seed=2, weights=(0.55, 0.28, 0.17), sharp=0.9),
           ramp(mohawk, "#6a9ab8", "#d6ecf6", lo=0.1, hi=0.7), keep(mohawk),
           to(paint, "#2a4a8a"), keep(paint),
           exact({GROUND: "#d4d8dc", ROCK: "#8c9298", CLUB: "#e8eaee", CLUB_LT: "#2a3a56", RUST: "#6e6260",
                  CLOTH: "#8e9296", DUST: "#c4c8cc", WOOD: "#5e5a58", DENIM: "#3e4650",
                  LEATHER: "#4e4844", LEATHER_DK: "#34302e",
                  HULL_GREY: "#d0d4d8", HULL_RUST: "#c9cdd1", HULL_RED: "#c4c8cc", HULL_BUS: "#d0d4d8",
                  HULL_TAN: "#b4b9be", HULL_OXB: "#2a3a56", HULL_OLIVE: "#8c9298", HULL_TEAL: "#2a3a56",
                  "#8a8068": "#c4c8cc", PATCH: "#6e6260", PATCH_LT: "#7a6e6a", STRIPE: "#2a3a56"}),
           hsv(browns, ds=0.3, dv=0.95),
           hsv(base & ~hexes(RIM), ds=0.1, dv=1.3),
           ),
    # a chem-waste gang: hazard stripes on their plates and hulls, olive drab, green corrosion for rust, acid-green
    # mohawks and war paint, sludge-green ground; leather stays brown
    Scheme("sump rats",
           reskin(4),
           keep(people | glow),
           stripes(plates & ~hexes(CHROME), ["#e0b81c", "#1c1c1c"], width=0.5, axis=(1, 0.3, 1), frame="model",
                   sharp=0.97),
           stripes(veh & (tag("fender", "slab", "cowcatcher") | hexes(STRIPE)) & ~hexes(RUBBER),
                   ["#e0b81c", "#1c1c1c"], width=0.9, axis=(1, 1, 1), frame="model", sharp=0.97),
           ramp(mohawk, "#3a8a1a", "#b6ff5a", lo=0.1, hi=0.7), keep(mohawk),
           to(paint, "#6ae02a"), keep(paint),
           exact({CLUB: ("#e0b81c", "gloss"), CLUB_LT: "#1c1c1c", INK: "#1c1c1c", RUST: "#5e6a26", GROUND: "#6e7448",
                  ROCK: "#525640", CLOTH: "#4e5638", DUST: "#8a8c5a", DENIM: "#45502c",
                  HULL_GREY: "#4e5a2e", HULL_RUST: "#5e6a26", HULL_RED: "#4a5426", HULL_BUS: "#56603a",
                  HULL_TAN: "#6a7032", HULL_OXB: "#3a4220", HULL_OLIVE: "#3e4a22", HULL_TEAL: "#2e3a22",
                  "#8a8068": "#6a7032", PATCH: ("#d8ac18", "gloss"), PATCH_LT: ("#e0b81c", "gloss"),
                  STRIPE: "#1c1c1c"}),
           hsv(browns & ~mats("leather") & ~hexes(LEATHER, LEATHER_DK), h=74, ds=0.8),
           hsv(base & ~hexes(RIM) & sat(0.1, 1), h=72, ds=0.9),
           ),
]

HORSE = "#a08060"
OVERRIDES = {  # per model, appended to that scheme's rules (so they win)
    "rd_cavalry": {"sump rats": [exact({HORSE: "#7e5c40"})],   # a bay horse, not a green one
                   "ash wolves": [exact({HORSE: "#d8d2c4"})]},  # a pale grey
    # the jet pack's two fire-extinguisher canisters (red in the original) in each gang's own colour
    "rd_flyer": {"chrome saints": [exact({"#a8241c": ("#d2d6dc", "metal")})],    # polished chrome
                 "ash wolves": [exact({"#a8241c": ("#2a3a56", "gloss")})],       # navy enamel
                 "sump rats": [exact({"#a8241c": ("#e0b81c", "gloss")})]},       # hazard yellow
}
