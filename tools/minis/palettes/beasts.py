"""Beasts (category layer): rime, cinder, sunstripe.

The same animal in three coats: a white rime morph dappled with grey-blue rosettes on snow; a cinder beast, coal
black and cracked with glowing ember veins, on ash; and a sunstripe morph, tawny gold banded in dark brown, on dry
grass. The coat is every sizeable hide/fur/scale/shell paint (kept apart from small eyes, teeth, claws, glows and
glass); lightness is preserved through a ramp so bellies and shading still read, and each coat's markings are a
pattern laid over it in model space (bands run across the body). Pale animals (unicorn, fluffball, koi) and a few
with their own markings get their coats below.
"""
from schemes import (Scheme, Match, hue, hexes, mats, base, figure, lum, hsv, to, ramp, exact, keep, stripes, camo,
                     darker)

MEMBERS = dict(categories=("beasts",))

big = Match(lambda p: p.share >= 0.008)
coat = figure & big & lum(0.1, 0.72) & ~mats("glow", "clear", "metal")
ground = base & lum(0.24, 1.0) & ~hue(170, 230, smin=0.3)  # turf, rocks, grass, webbing; not the rim or water
RIM = "#2a2724"
ACROSS = (0.2, 1.0, 0.35)               # bands across the body: beasts stand along y

SCHEMES = [
    Scheme("rime",
           keep(hexes(RIM)),
           camo(coat, [None, darker(0.62)], scale=0.6, seed=12, weights=(0.8, 0.2), sharp=0.9),
           ramp(coat, "#7e8896", "#f7f8fa", lo=0.1, hi=0.62),
           hsv(figure & mats("glow"), h=196, s=0.6),
           ramp(ground, "#aeb6c0", "#f4f6f8", lo=0.24, hi=0.6),
           ),
    Scheme("cinder",
           keep(hexes(RIM)),
           stripes(coat, [None, None, None, None, None, "#ff6a1a"], width=0.26, axis=ACROSS, frame="model", sharp=0.92,
                   mat="glow"),
           ramp(coat, "#0c0a0a", "#463e3c", lo=0.1, hi=0.62),
           hsv(figure & mats("glow"), h=22, s=0.9),               # eyes and glows burn ember out of the black
           ramp(ground, "#1e1c1c", "#56504c", lo=0.24, hi=0.6),
           ),
    Scheme("sunstripe",
           keep(hexes(RIM)),
           stripes(coat, [None, None, None, darker(0.36)], width=0.4, axis=ACROSS, frame="model", sharp=0.9),
           ramp(coat, "#5a2e0c", "#eab866", lo=0.1, hi=0.62),
           ramp(ground, "#7a6430", "#d8c080", lo=0.24, hi=0.6),
           ),
]

WHITE_ARCTIC = "#dce8f4"
OVERRIDES = {
    # the white beasts: their coats sit above the coat range, so name them
    "unicorn": {"rime": [to(hexes("#f4f1ec", "#f8f0dc"), "#b6cde8")],                # frost-blue coat
                "cinder": [to(hexes("#f4f1ec", "#f8f0dc"), "#24212a"),
                               to(hexes("#f2b8d8", "#c8b8f4", "#c8f0c8", "#b8e4f4"), "#c9ccd6")],  # black, silver mane
                "sunstripe": [to(hexes("#f4f1ec", "#f8f0dc"), "#d9b06a"),
                           to(hexes("#f2b8d8", "#c8b8f4", "#c8f0c8", "#b8e4f4"), "#f4ecd8")]},     # palomino
    "fluffball": {k: v + [to(hexes("#6e1e30"), "#6e1e30"), to(hexes("#c04a62"), "#c04a62")]  # keep the mouth
                  for k, v in {
        "rime": [to(hexes("#f3f0ea", "#f6f2e6"), WHITE_ARCTIC), to(hexes("#e6ddd0"), "#b8c8da")],
        "cinder": [to(hexes("#f3f0ea", "#f6f2e6"), "#2a272c"), to(hexes("#e6ddd0"), "#1a181c")],
        "sunstripe": [to(hexes("#f3f0ea", "#f6f2e6"), "#e2c48e"), to(hexes("#e6ddd0"), "#b8935a")]}.items()},
    "koi": {"rime": [to(hexes("#f4efe6"), "#d2d8de", mat="metal"),                     # platinum ogon
                       to(hexes("#e0501e", "#f0b030"), "#aab4c0", mat="metal")],
            "cinder": [to(hexes("#f4efe6"), "#1e1c20"), to(hexes("#e0501e"), "#c8401a")],   # karasu
            "sunstripe": [to(hexes("#f4efe6"), "#f0c850"), to(hexes("#e0501e", "#f0b030"), "#e8e0c8")]},  # yamabuki
    "giant_spider": {"cinder": [to(hexes("#2b2622"), "#2a1838", mat="gloss"),        # jet with a violet sheen
                                    to(hexes("#8a2a1c"), "#e6e0ee")]},                     # bone-white hourglass
    "cb_hallucigenia": {"rime": [to(hexes("#d9b8a8"), "#f2f0ec")],
                        "cinder": [to(hexes("#d9b8a8"), "#2e2a30"), to(hexes("#9a6a64"), "#1a181c")],
                        "sunstripe": [to(hexes("#d9b8a8"), "#d8b47a")]},
    "shoggoth": {"cinder": [to(hexes("#e6e2b8"), "#e8b020", mat="gloss")]},            # gold eyes in the black
    "shark": {"rime": [to(hexes("#dfe9ea", "#e2e0da"), "#f6f8fa")]},
}



# ---------------------------------------------------------------- per model: each beast's own believable forms
def X(name, mapping, *rules):
    """A model's own scheme: patterns and rules first (while the paint has its original colour), then the exact
    per-hex recolour (a "#hex" or ("#hex", material))."""
    return Scheme(name, keep(hexes(RIM)), *rules, exact(mapping))


def snow(ground=(), rock=(), grass=()):
    """Turf under snow: the ground, rocks and grass of a base, by their hexes."""
    return {**{h: "#dfe5ea" for h in ground}, **{h: "#9aa2aa" for h in rock}, **{h: "#eef2f5" for h in grass}}


def B(model, *hx):
    """The figure paint of these hexes (a matcher), for patterns."""
    return figure & hexes(*hx)


MEADOW = ("#5c5a48", "#59584a", "#4d4a3e", "#5f6a45")          # the turf bases of the land beasts
SAND = ("#dcc794", "#c6ad7c", "#c8b48a")                         # the beach bases of the Cambrian ones
SPOTS = dict(scale=0.35, weights=(0.84, 0.16), sharp=0.95)      # small round spots
DAPPLE = dict(scale=0.7, weights=(0.55, 0.45), sharp=0.85)

C_IRI = ("#c8a8e8", "#8ce0e0", "#f0b8d0", "#b8f0c8", "#a0c8f0")  # the hermit crab's nacre bands
C_SHELL = figure & hexes(*C_IRI, "#f6dde0")
UNI_MANE = ("#f2b8d8", "#c8b8f4", "#c8f0c8", "#b8e4f4")
FLUFF = ("#f3f0ea", "#f6f2e6")

MODEL_SCHEMES = {
    # horse: three real breeds/coats instead of the bay
    "horse": [
        X("dapple grey", {"#7a4a2a": "#8c8e90", "#1e1612": "#3c3a3a", "#2a2420": "#3a3634", "#e8e0d0": "#d8d8d4",
                          "#efe8dc": "#d8d8d4"},
          camo(B(0, "#7a4a2a"), [None, darker(1.28)], seed=4, **DAPPLE)),
        X("palomino", {"#7a4a2a": "#c99a52", "#1e1612": "#efe4c4", "#2a2420": "#4a3c30", "#e8e0d0": "#f2ece0"}),
        X("black friesian", {"#7a4a2a": ("#1c1a1c", "satin"), "#e8e0d0": ("#1c1a1c", "satin"),
                             "#efe8dc": ("#1c1a1c", "satin"), "#1e1612": ("#0c0a0c", "satin"), "#2a2420": "#141214"}),
    ],
    # hermit crab: real colour forms, each in another species' shell
    "hermit_crab": [
        X("strawberry", {"#e07a68": "#c42a22", "#d8603a": "#a81c1a", "#f4c0b0": "#e8786a"},
          camo(figure & hexes("#e07a68", "#d8603a"), [None, "#f4ece4"], seed=9, scale=0.25, weights=(0.86, 0.14),
               sharp=0.95),
          stripes(C_SHELL, [None, darker(0.5)], width=0.7, axis=(0.25, 0.7, 1.0), frame="model", sharp=0.8),
          to(C_SHELL, "#d8c4a0", mat="satin"), to(base & hexes(*C_IRI), "#c8b494", mat="satin")),
        X("purple pincher", {"#e07a68": "#8a4a8a", "#d8603a": "#5a2a6e", "#f4c0b0": "#c89ac0",
                             "#dcc794": "#3a3634", "#c8b48a": "#4a4440"},
          camo(C_SHELL, [None, "#3e4a2a", "#e8dcc0"], scale=0.6, seed=2, weights=(0.6, 0.28, 0.12), sharp=0.85),
          to(C_SHELL, "#7a6a46", mat="satin"), to(base & hexes(*C_IRI), "#8a7a5a", mat="satin")),
        X("blue-leg", {"#e07a68": "#2e6aa8", "#d8603a": "#d86a2a", "#f4c0b0": "#9ac4e8",
                       "#dcc794": "#eee8dc", "#c8b48a": "#e0d8c8"},
          to(C_SHELL, "#e4ddd2", mat="gloss"), to(base & hexes(*C_IRI), "#f0e4e0")),
    ],
    "bear": [
        X("black bear", {"#4a3426": "#1e1c1e", "#d8ccb0": "#b89a72"}),
        X("grizzly", {"#4a3426": "#6a4a30"},
          camo(B(0, "#4a3426"), [None, "#8e7456"], scale=0.35, seed=6, weights=(0.78, 0.22), sharp=0.4)),
        X("polar", {"#4a3426": "#e8e2d2", "#d8ccb0": "#3a3434", **snow(MEADOW, ("#6c675f",), ("#57663a",))}),
    ],
    "dread_bear": [
        X("cave bear", {"#2e231c": "#5a4a3a", "#4a3a2e": "#7a6a56"}),
        X("ashen", {"#2e231c": "#5a5856", "#4a3a2e": "#7a7874", "#ff2a1a": "#ff8a2a",
                    "#4d4a3e": "#3a3634", "#6c675f": "#5a5652", "#4f5a34": "#4a4440"}),
        X("rime-bound", {"#2e231c": "#c8d0d8", "#4a3a2e": "#e8eef2", "#ff2a1a": "#5ad8ff", "#120e0c": "#2a3440",
                         **snow(("#4d4a3e",), ("#6c675f",), ("#4f5a34",))}),
    ],
    "dire_wolf": [
        X("timber", {"#5b5650": "#7a6a58", "#a49c90": "#c8b89a"}),
        X("arctic", {"#5b5650": "#d8d4cc", "#a49c90": "#f2eee6", **snow(MEADOW, ("#6c675f",), ("#57663a",))}),
        X("black", {"#5b5650": "#242222", "#a49c90": "#4a4440"}),
    ],
    "fluffball": [
        X(name, {**{h: c for h in FLUFF}, "#e6ddd0": c2})
        for name, c, c2 in (("ginger", "#e0a060", "#b87438"), ("blue grey", "#a8b0b8", "#7a848e"),
                            ("black", "#2a272c", "#1a181c"))
    ],
    "unicorn": [
        X("dapple grey", {"#f4f1ec": "#a8aaae", **{h: "#f2f2f0" for h in UNI_MANE}},
          camo(B(0, "#f4f1ec"), [None, darker(1.3)], seed=3, **DAPPLE)),
        X("moonlit black", {"#f4f1ec": "#24212a", "#f8f0dc": "#e8e4f0", **{h: "#c9ccd6" for h in UNI_MANE}}),
        X("palomino", {"#f4f1ec": "#d9b06a", **{h: "#f4ecd8" for h in UNI_MANE}}),
    ],
    # big cats would be Bengal/white/golden; the reptiles get real hide patterns
    "giant_lizard": [
        X("komodo", {"#5a5f3a": "#6a6050", "#3a3d24": "#4a4236", "#a8a07a": "#a89a80"},
          camo(B(0, "#5a5f3a"), [None, darker(0.75)], scale=0.4, seed=8, weights=(0.7, 0.3), sharp=0.7)),
        X("gila banded", {"#5a5f3a": "#1e1a1c", "#3a3d24": "#141214", "#a8a07a": "#e8a88a"},
          camo(B(0, "#5a5f3a"), [None, "#d88a74"], scale=0.45, seed=5, weights=(0.62, 0.38), sharp=0.85)),
        X("frilled desert", {"#5a5f3a": "#b07a48", "#3a3d24": "#7a4a2a", "#a8a07a": "#e8d0a8",
                             "#7a6a4a": "#c8a878", "#8a7a62": "#d8bc8a", "#6a7a3a": "#8a8a4a"},
          stripes(B(0, "#5a5f3a"), [None, None, darker(0.6)], width=0.5, axis=ACROSS, frame="model", sharp=0.8)),
    ],
    "t_rex": [
        X("ochre", {"#4f5a3a": "#9a6a38", "#333b26": "#5a3a1e", "#a9a07a": "#e0c89a"}),
        X("tiger-banded", {"#4f5a3a": "#6a6250", "#333b26": "#2a2620"},
          stripes(B(0, "#4f5a3a"), [None, None, "#2a2620"], width=0.6, axis=ACROSS, frame="model", sharp=0.85)),
        X("slate", {"#4f5a3a": "#4a5260", "#333b26": "#2a2e36", "#a9a07a": "#b8b8b0"}),
    ],
    "triceratops": [
        X("rust and cream", {"#6b6a4e": "#8a5a3a", "#a8552e": "#e0c8a0", "#a19c78": "#c8a888"}),
        X("elephant grey", {"#6b6a4e": "#6e6a66", "#a8552e": "#3a5a7a", "#a19c78": "#9a9690"}),
        X("forest dapple", {"#6b6a4e": "#3e5a30", "#a8552e": "#d8a030", "#a19c78": "#8a9a6a"},
          camo(B(0, "#6b6a4e"), [None, darker(1.22)], scale=0.7, seed=2, weights=(0.75, 0.25), sharp=0.6)),
    ],
    "velociraptor": [
        X("barred grey", {"#7a4a2a": "#7a7a78", "#4a2c18": "#2e2e30", "#d8c4a0": "#e4e2dc", "#6a5a48": "#5a5652"},
          stripes(B(0, "#7a4a2a"), [None, None, "#2e2e30"], width=0.35, axis=ACROSS, frame="model", sharp=0.85)),
        X("magpie", {"#7a4a2a": ("#1a1c22", "satin"), "#4a2c18": ("#1e3a4a", "satin"), "#d8c4a0": "#f2f0ea",
                     "#6a5a48": "#3a3634"}),
        X("rusty red", {"#7a4a2a": "#a83a1e", "#4a2c18": "#5a1a10", "#d8c4a0": "#e8c8a0", "#6a5a48": "#6a5040"}),
    ],
    "dragon": [
        X("emerald", {"#6b1d18": "#1e5a2e", "#8a3324": "#3a7a3a", "#4a1310": "#123a1e", "#4a141a": "#123a1e",
                      "#e2d8c0": "#d8d8a0", "#c59a5c": "#8a8a6a"}),
        X("sapphire", {"#6b1d18": "#1e3a7a", "#8a3324": "#3a6aa8", "#4a1310": "#14244a", "#4a141a": "#14244a",
                       "#e2d8c0": "#c8d8e8", "#c59a5c": "#c8ccd4", "#d4a72c": ("#c0c6cc", "metal"),
                       "#ffb21a": "#8ae0ff"}),
        X("obsidian", {"#6b1d18": "#1c1a1e", "#8a3324": "#5a1e1a", "#4a1310": "#0e0c0e", "#4a141a": "#0e0c0e",
                       "#e2d8c0": "#5a5050", "#c59a5c": "#3a3638", "#d4a72c": ("#8a2a1a", "metal")}),
    ],
    "hydra": [
        X("crimson", {"#3a5a4a": "#7a2a2a", "#293f34": "#4a1a1a", "#a8a878": "#d8b890"}),
        X("swamp black", {"#3a5a4a": "#2a2c26", "#2a3a34": "#1a1c18", "#293f34": "#5a6a2a", "#a8a878": "#8a8a5a",
                          "#e8c020": "#c8f040"}),
        X("sea blue", {"#3a5a4a": "#2a5a7a", "#2a3a34": "#1a3448", "#293f34": "#1a3448", "#a8a878": "#c8e0e0",
                       "#4a5040": "#2a4a5a", "#5e6456": "#4a6a74"}),
    ],
    "koi": [
        X("platinum ogon", {"#f4efe6": ("#d2d8de", "metal"), "#e0501e": ("#aab4c0", "metal"),
                            "#f0b030": ("#aab4c0", "metal")}),
        X("karasu", {"#f4efe6": "#1e1c20", "#e0501e": "#c8401a", "#f0b030": "#2a2628"}),
        X("yamabuki", {"#f4efe6": "#f0c850", "#e0501e": "#e8e0c8", "#f0b030": "#f4d880"}),
    ],
    "shark": [
        X("tiger shark", {"#5e6c78": "#6a6a5a"},
          stripes(B(0, "#5e6c78"), [None, "#34342a"], width=0.55, axis=(0.3, 0, 1), frame="model", sharp=0.8)),
        X("blue shark", {"#5e6c78": "#2a5ab0", "#e2e0da": "#a8c0e0"}),
        X("lemon shark", {"#5e6c78": "#a8945a", "#e2e0da": "#d8ccaa", "#1f4a5a": "#3a8a8a"}),
    ],
    "kraken": [
        X("giant squid", {"#6e2a3a": "#c87a6a", "#4d1c2a": "#9a4a40", "#d8a8a0": "#f2dcd4"},
          camo(B(0, "#6e2a3a"), [None, "#8a3a30"], scale=0.4, seed=4, weights=(0.8, 0.2), sharp=0.8)),
        X("abyssal violet", {"#6e2a3a": "#3a2458", "#4d1c2a": "#1e1430", "#d8a8a0": "#b8a0d8", "#e8b830": "#6aff9a",
                             "#1f4a5a": "#14243a"}),
        X("kelp mottled", {"#6e2a3a": "#7a5a34", "#4d1c2a": "#4a3420", "#d8a8a0": "#e8d4b8"},
          camo(B(0, "#6e2a3a"), [None, darker(0.62), darker(1.3)], scale=0.6, seed=7, weights=(0.6, 0.25, 0.15),
               sharp=0.55)),
    ],
    "mammoth": [
        X("ginger", {"#6a4228": "#a8602e", "#4a2c1a": "#7a3a18"}),
        X("black-brown", {"#6a4228": "#2e221c", "#4a2c1a": "#1e1612", "#e6dcc2": "#d8c8a0"}),
        X("steppe blond", {"#6a4228": "#b89a6a", "#4a2c1a": "#8a6a42", "#d8dde0": "#a89a6a", "#7c7e80": "#7a6a4a"}),
    ],
    "beetle": [
        X("rainbow stag", {"#231a16": ("#2a6a3a", "metal"), "#5c2c18": ("#a8461e", "metal"),
                           "#5a2c1a": ("#a8461e", "metal"), "#3a1e14": ("#1e4a3a", "metal")}),
        X("hercules", {"#231a16": ("#a8945a", "satin"), "#5c2c18": ("#141210", "gloss"),
                       "#5a2c1a": ("#141210", "gloss"), "#3a1e14": "#1a1816"}),
        X("violet ground beetle", {"#231a16": ("#2a2a5a", "metal"), "#5c2c18": ("#3a2a6a", "metal"),
                                   "#5a2c1a": ("#3a2a6a", "metal"), "#3a1e14": "#1e1a2e"}),
    ],
    "centipede": [   # legs #c8742a, back plates #5c2416, underside #b06a3a, head #2c100a
        X("tiger", {"#c8742a": "#e8c050", "#5c2416": "#c8a040", "#b06a3a": "#d8b860", "#2c100a": "#3a2a14"},
          stripes(figure & hexes("#5c2416"), [None, "#2a2014"], width=0.7, axis="y", frame="model", sharp=0.9)),
        X("blue-legged", {"#c8742a": "#3a7ad0", "#5c2416": "#1a1e24", "#b06a3a": "#2a3442", "#2c100a": "#1a2434"}),
        X("giant redhead", {"#c8742a": "#e8b020", "#5c2416": "#1a1614", "#b06a3a": "#2a2420", "#2c100a": "#c42a14"}),
    ],
    "giant_spider": [
        X("tarantula", {"#2b2622": "#3a2a20", "#8a2a1c": "#d8782a"},
          camo(B(0, "#2b2622"), [None, "#7a5a3a"], scale=0.3, seed=2, weights=(0.75, 0.25), sharp=0.6)),
        X("orb weaver", {"#2b2622": "#1a1814", "#8a2a1c": "#f0d040"},
          stripes(B(0, "#2b2622"), [None, "#e8c838"], width=0.5, axis=ACROSS, frame="model", sharp=0.9)),
        X("cave white", {"#2b2622": "#dcd6cc", "#8a2a1c": "#c87a7a", "#45403a": "#3a3634", "#5a554e": "#4a4440"}),
    ],
    "mosquito": [
        X("tiger mosquito", {"#2a2420": "#141416", "#4a4238": "#1e1e22", "#b8b0a0": "#f2f2f0"},
          stripes(figure & hexes("#2a2420", "#4a4238"), [None, None, "#f0f0ee"], width=0.35, axis=ACROSS,
                  frame="model", sharp=0.95)),
        X("marsh tan", {"#2a2420": "#8a7050", "#4a4238": "#a88a60", "#b8b0a0": "#e0d0a8", "#625b52": "#6a5a40",
                        "#8a1c1c": "#6a1414", "#4a5040": "#5a6a3a"}),
        X("spotted wing", {"#2a2420": "#4a3a2a", "#4a4238": "#6a5a44"},
          camo(figure & hexes("#dfeaf0", "#a7b0b4"), [None, "#3a3028"], seed=5, **SPOTS)),
    ],
    "eye_tentacle": [
        X("abyssal purple", {"#5a6a3a": "#4a2a5a", "#3a4626": "#2a1838", "#c8b890": "#d8a8c8", "#e8a020": "#40e0c0"}),
        X("pallid", {"#5a6a3a": "#c8b8a8", "#3a4626": "#9a8478", "#c8b890": "#e8d0c8", "#e8a020": "#c82a2a"}),
        X("blood red", {"#5a6a3a": "#7a1a1e", "#3a4626": "#4a0e12", "#c8b890": "#e8a8a0", "#e8a020": "#e8e040"}),
    ],
    "shoggoth": [
        X("iridescent", {"#1c221f": "#1e1a3a", "#2f3d36": "#2a5a6a", "#4a6a58": "#6a3a8a", "#5a1426": "#8a2a6a"},
          camo(B(0, "#1c221f"), [None, "#1e5a5a", "#4a2a6a"], scale=0.9, seed=3, weights=(0.6, 0.2, 0.2), sharp=0.6)),
        X("pallid", {"#1c221f": "#b8b0a0", "#2f3d36": "#d8d0c0", "#4a6a58": "#e8e0d0", "#5a1426": "#a83a4a",
                     "#e6e2b8": "#1e1a1a", "#0d0d0d": "#c82a2a"}),
        X("crimson", {"#1c221f": "#3a0e14", "#2f3d36": "#6a1a24", "#4a6a58": "#8a2a3a", "#5a1426": "#1a0608",
                      "#e6e2b8": ("#e8d020", "gloss")}),
    ],
    "walking_clam": [
        X("blue-mantle giant", {"#e89a8a": "#d8bca8", "#a04a52": "#2a5ab8", "#a8a294": "#c8c4b8",
                                "#d4ccb8": "#ece8dc", "#2a6ad8": "#e8d040"}),
        X("zebra venus", {"#e89a8a": "#e8c8a0", "#a04a52": "#a87a50", "#a8a294": "#d8c8a8", "#d4ccb8": "#efe4cc"},
          stripes(figure & hexes("#a8a294", "#d4ccb8"), [None, "#5a3a24"], width=0.45, axis=(1, 0.4, 0.3),
                  frame="model", sharp=0.85)),
        X("scallop orange", {"#e89a8a": "#f0d8b8", "#a04a52": "#c87850", "#a8a294": "#d8642a",
                             "#d4ccb8": "#f0a050"}),
    ],
    # the Cambrian creatures: other reconstructions of the same animal
    "cb_ammonite": [
        X("nautilus banded", {"#6a2442": "#d8a890", "#4a2e1c": "#8a3a1a", "#9a6236": "#a84a20"},
          stripes(figure & hexes("#e6d6b4"), [None, "#a84a20"], width=0.8, axis="x", frame="model", sharp=0.8)),
        X("ammolite", {"#e6d6b4": ("#3a9a7a", "metal"), "#4a2e1c": ("#a83a2a", "metal"),
                       "#9a6236": ("#2a5aa8", "metal"), "#6a2442": "#3a2430"}),
        X("deep-water pale", {"#6a2442": "#6a5a8a", "#e6d6b4": "#f0e4e4", "#4a2e1c": "#c89aa0",
                              "#9a6236": "#d8b0b8", "#3a1a2a": "#3a2a4a", "#d88aa0": "#c8b8e8"}),
    ],
    "cb_anomalocaris": [
        X("sandflat", {"#5a1824": "#5a4a30", "#a3302c": "#8a7048", "#d0604a": "#c8a878", "#b8483a": "#a08a5a",
                       "#3c6e8c": "#4a5a3a"},
          camo(figure & hexes("#5a1824", "#a3302c"), [None, "#3a2e20"], scale=0.4, seed=5, weights=(0.75, 0.25),
               sharp=0.8)),
        X("deep violet", {"#5a1824": "#2a1840", "#a3302c": "#4a2a6a", "#d0604a": "#e8783a", "#b8483a": "#d0602a",
                          "#3c6e8c": "#2aa8a0"}),
        X("striped", {"#5a1824": "#1a1a1e", "#a3302c": "#2a2a30", "#d0604a": "#e8e0d0", "#b8483a": "#c8c0b0",
                      "#3c6e8c": "#3a6ac8"},
          stripes(figure & hexes("#5a1824", "#a3302c"), [None, "#e8e0d0"], width=0.6, axis="y", frame="model",
                  sharp=0.9)),
    ],
    "cb_hallucigenia": [
        X("ghost", {"#d9b8a8": ("#eeeae4", "gloss"), "#9a6a64": "#c8b8b0", "#2a2440": "#1a1a1a",
                    "#58c8b8": "#9ab8c8"}),
        X("rust", {"#d9b8a8": "#c06a3a", "#9a6a64": "#8a3a1e", "#2a2440": "#efe4c8", "#58c8b8": "#e8a040"}),
        X("indigo", {"#d9b8a8": "#3a3a8a", "#9a6a64": "#24245a", "#2a2440": "#e8e8f0", "#58c8b8": "#e86aa0"}),
    ],
    "cb_opabinia": [
        X("violet reef", {"#4a5a3a": "#4a3a6a", "#8a8a5a": "#7a6a9a", "#b89a4a": "#e89a3a", "#5a3a7a": "#2a8a8a",
                          "#9a7ac0": "#6ac8c0"}),
        X("sand", {"#4a5a3a": "#a08a60", "#8a8a5a": "#c8b088", "#b89a4a": "#7a5a3a", "#5a3a7a": "#8a4a2a",
                   "#9a7ac0": "#c87a4a"}),
        X("rust red", {"#4a5a3a": "#8a2a24", "#8a8a5a": "#c8604a", "#b89a4a": "#efe0c8", "#5a3a7a": "#2a2a3a",
                       "#9a7ac0": "#5a5a7a"}),
    ],
    "cb_trilobite": [
        X("slate", {"#4a3424": "#3a4048", "#b8705a": "#8a949e", "#6a3a2a": "#4e5660", "#d8a888": "#b8c0c8",
                    "#8a6a3a": "#6a7480"}),
        X("pyrite fossil", {"#4a3424": ("#6a5a3a", "metal"), "#b8705a": ("#b8a46a", "metal"),
                            "#6a3a2a": ("#8a7a4a", "metal"), "#d8a888": ("#d0c490", "metal"),
                            "#8a6a3a": ("#9a8a5a", "metal")}),
        X("spotted amber", {"#4a3424": "#8a5a20", "#b8705a": "#e0a050", "#6a3a2a": "#b07a30", "#d8a888": "#f0d090",
                            "#8a6a3a": "#c89040"},
          camo(figure & hexes("#b8705a", "#6a3a2a", "#d8a888"), [None, "#3a2210"], seed=6, **SPOTS)),
    ],
    "cb_wiwaxia": [
        X("bronze", {**{h: ("#8a6a3a", "metal") for h in ("#1c2a3c", "#2c3c6a")},
                     **{h: ("#6a4a2a", "metal") for h in ("#24504e", "#4a3466")},
                     "#5e6a2c": ("#a8844a", "metal"), "#8a6428": ("#c89a5a", "metal"), "#22262e": "#3a2a1e",
                     "#9ac8d0": "#e8c8a0", "#b88878": "#c8a890"}),
        X("black opal", {**{h: "#141420" for h in ("#1c2a3c", "#2c3c6a", "#22262e")},
                         "#24504e": "#1a6a5a", "#4a3466": "#5a2a8a", "#5e6a2c": "#2a8a3a", "#8a6428": "#a83a2a",
                         "#9ac8d0": "#40e0d0", "#b88878": "#5a4a5a"}),
        X("sea-glass", {**{h: "#5a9a90" for h in ("#1c2a3c", "#2c3c6a")}, "#24504e": "#8ac8b8",
                        "#4a3466": "#6aa8b8", "#5e6a2c": "#a8d0a8", "#8a6428": "#c8e0d0", "#22262e": "#3a6a64",
                        "#9ac8d0": "#f0f8f4", "#b88878": "#d8c8b8"}),
    ],
}
