"""The "sci-fi" category (android, pilot, businessman).

Each model has its own three schemes (MODEL_SCHEMES), named for the look: each is one of three settings (a neon
night city, an orbital station, a red-dust frontier colony: glows and ground) under the model's own paint, and the
pilot and the businessman change skin tone too. The shared SCHEMES are only a fallback for models added later.

A category layer: the schemes set the mood (glows, bases), and per-model OVERRIDES repaint each figure's own
colours. Original paint: the android in white gloss shell (#e9ecef) over dark joints (#3a3f46, #3c4048) with cyan
glows (#4fe3ff, #6cf0ff); the pilot in a sage flight suit (#5f6a55), black gear, a white helmet (#e8e8e4) and a
dark visor (#25303c) with a red patch (#b8402f); the businessman in a navy suit (#2a3242, #202632), white shirt
(#f2f0ea) and claret tie (#7a1e2a). Slate-grey bases (#24262b, #6a6f78, #5a5e66).

Patterns: the android's racing stripes and the pilot's hi-vis cuffs and hems; the businessman's loud check suit
on the frontier and a pinstripe in the night city.
"""
from schemes import Scheme, hue, hexes, mats, base, figure, lum, hsv, to, ramp, exact, keep, tag, stripes, checks, hem
from palettes.adventurers import recolour

MEMBERS = dict(categories=("sci-fi",))

glows = figure & mats("glow")
ground = base & lum(0.25, 1) & ~mats("metal", "glow")

SCHEMES = [
    # a rain-slick night city: magenta and cyan light, black gloss, a wet violet street underfoot
    Scheme("neon district",
           keep(mats("skin")),
           hsv(glows, h=312, s=0.75),
           hsv(ground, h=265, s=0.25, dv=0.7),
           ),
    # a clean orbital station: white and pale blue-grey, cobalt trim, ice-blue light, a pale deck plate
    Scheme("orbital",
           keep(mats("skin")),
           hsv(glows, h=200, s=0.45),
           ramp(ground, "#9aa2ac", "#dfe4ea", lo=0.25, hi=0.6),
           ),
    # a frontier colony on a dust world: rust-orange ground, sun-faded orange kit, amber light
    Scheme("red dust",
           keep(mats("skin")),
           hsv(glows, h=34, s=0.75),
           ramp(ground, "#7a3a22", "#c8714a", lo=0.25, hi=0.6),
           ),
]

SHELL, JOINT, JOINT2 = "#e9ecef", "#3a3f46", "#3c4048"
SUIT, HELM, VISOR, PATCH = "#5f6a55", "#e8e8e4", "#25303c", "#b8402f"
NAVY, NAVY_DK, SHIRT, TIE = "#2a3242", "#202632", "#f2f0ea", "#7a1e2a"
android_body = tag("torso", "leg", "arm", "head") & hexes(SHELL)
pilot_suit = tag("trousers", "sleeve", "shirt", "torso") & hexes(SUIT)
suit = tag("trousers", "sleeve", "shirt", "skirt", "torso") & hexes(NAVY)

# 0.45 mm bands in model x (offset so band 6 starts at x=0): twin stripes at |x| 0.45-0.9, a centre stripe |x| < 0.45
TWIN = [None] * 4 + ["#ff3ad2", None, None, "#ff3ad2"] + [None] * 4
CENTRE = [None] * 5 + ["#2a5ae8", "#2a5ae8"] + [None] * 5

_LOOKS = {  # per model and setting: the model's own paint over the setting's light and ground
    "android": {
        # black gloss shell with twin magenta racing stripes down the front, glowing joints
        "neon district": [stripes(android_body & ~tag("head"), TWIN, width=0.45, axis="x", frame="model",
                                  offset=2.7, sharp=0.97, mat="gloss"),
                          exact({SHELL: ("#16161c", "gloss"), JOINT: "#2a2032", JOINT2: ("#ff3ad2", "glow"),
                                 "#b6b8ba": "#4a4458"})],
        # station white with a cobalt stripe down the centre line, mirrored joints
        "orbital": [stripes(android_body, CENTRE, width=0.45, axis="x", frame="model", offset=2.7, sharp=0.97,
                            mat="gloss"),
                    exact({SHELL: ("#f4f6f8", "gloss"), JOINT: ("#8a9aac", "metal"),
                           JOINT2: ("#3a8aff", "glow")})],
        # a sand-scoured ceramic shell, copper joints, an orange hazard hem at the shins
        "red dust": [hem(tag("leg") & hexes(SHELL), "#d8682a", width=1.2, edge="low", per="tag", sharp=0.97),
                     exact({SHELL: ("#e8dccb", "satin"), JOINT: ("#c25a22", "metal"), JOINT2: "#4a3a30"})],
    },
    "pilot": {
        "neon district": [exact({SUIT: ("#1a1822", "satin"), HELM: ("#ff3ad2", "gloss"),
                                 VISOR: ("#3af0ff", "glow"), PATCH: ("#3af0ff", "glow"), "#4a4e55": "#2c2838"})],
        # a white flight suit with cobalt hi-vis cuffs and hems
        "orbital": [hem(tag("sleeve", "trousers") & hexes(SUIT), "#2a5ae8", width=0.9, edge="low", per="tag",
                        sharp=0.97),
                    exact({SUIT: ("#dfe3e8", "satin"), HELM: ("#f4f6f8", "gloss"),
                           VISOR: ("#5a7a9a", "gloss"), PATCH: "#2a5ae8", "#2f3236": ("#8a929a", "metal")})],
        # an orange colony suit with reflective silver bands at the cuffs and ankles
        "red dust": [hem(tag("sleeve", "trousers") & hexes(SUIT), ("#d8dce0"), width=0.7, edge="low", per="tag",
                         sharp=0.97, mat="metal"),
                     exact({SUIT: ("#d8682a", "satin"), HELM: "#f0e8d8",
                            VISOR: ("#c8902a", "gloss"), PATCH: "#2a4a6a"})],
    },
    "businessman": {
        # black gloss suit with a fine violet pinstripe, a glowing tie
        "neon district": [stripes(suit, [None, None, "#6a4a9a"], width=0.32, axis="x", frame="model", sharp=0.97),
                          exact({NAVY: ("#121216", "gloss"), NAVY_DK: "#0c0c10", SHIRT: "#2a2436",
                                 TIE: ("#ff3ad2", "glow"), "#c49a3a": ("#3af0ff", "glow")})],
        # station-issue silver-grey with an ice-blue tie
        "orbital": [exact({NAVY: ("#b8bec6", "satin"), NAVY_DK: "#9aa2ac", SHIRT: "#eef4fc",
                           TIE: ("#3a8aff", "glow")})],
        # a loud frontier check suit in tan and rust
        "red dust": [checks(suit, ["#b08a5e", "#8a5a36"], size=0.9, sharp=0.95),
                     exact({NAVY: "#b08a5e", NAVY_DK: "#8a6a46", SHIRT: "#f4ead8",
                            TIE: "#c2441e", "#2a2724": "#4a2418", "#8a8a86": "#b8643e",
                            "#6a6a66": "#8a4a2e"})],
    },
}

_SETTING = {s.name: s.rules for s in SCHEMES}
_NAMES = {
    "android": {"neon district": "black racer", "orbital": "station white", "red dust": "dust-scoured"},
    "pilot": {"neon district": "night flyer", "orbital": "orbital crew", "red dust": "colony orange"},
    "businessman": {"neon district": "night-city pinstripe", "orbital": "station grey",
                    "red dust": "frontier check"},
}
_SKIN = {
    "pilot": {"neon district": {"#e2b48d #b08c6e #614d3d": "#7a4c32"}, "red dust": {"#e2b48d #b08c6e #614d3d": "#c89a70"}},
    "businessman": {"orbital": {"#8a5a3c #6c462f #3b271a": "#e8c0a0"}, "red dust": {"#8a5a3c #6c462f #3b271a": "#b08058"}},
}
MODEL_SCHEMES = {
    m: [Scheme(new, *recolour(_SKIN.get(m, {}).get(old, {})), *_SETTING[old], *_LOOKS[m][old])
        for old, new in names.items()]
    for m, names in _NAMES.items()
}
