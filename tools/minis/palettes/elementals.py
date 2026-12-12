"""Elementals & slimes. Each model has its own three kinds in MODEL_SCHEMES (below); the shared set
(voidborn, starfall, infernal) is only the fallback for models added later.


The same spirit bent another way: voidborn, hollowed out by the void (ink-black substance shot through with
violet, a cold violet core); starfall, made of the night sky (deep navy substance pricked with glowing star
specks, a white core); infernal, risen from the pit (charred black-red substance cracked with ember veins, a
red-orange core). Body paints and glows are ramped separately by lightness, so each elemental keeps its internal
shading and its glowing core; the specks and veins are patterns over the body. Gold is kept for holy magic, so
no scheme here is golden. The ground goes with the scheme.
"""
from schemes import Scheme, hexes, mats, base, figure, lum, hsv, to, ramp, keep, exact, camo, stripes

MEMBERS = dict(categories=("elementals & slimes",))

RIM = "#2a2724"
body = figure & ~mats("glow", "metal")
glow = figure & mats("glow")
ground = base & ~hexes(RIM) & ~mats("glow")

SCHEMES = [
    Scheme("voidborn",
           camo(body, [None, "#5a2a9a"], scale=0.9, seed=3, weights=(0.8, 0.2), sharp=0.8),
           ramp(body, "#06050a", "#3a3048", lo=0.05, hi=0.95),
           ramp(glow, "#4a1a8a", "#e8d0ff", mat="glow", lo=0.2, hi=1.0),
           ramp(ground, "#121016", "#3a3442"),
           ),
    Scheme("starfall",
           camo(body, [None, "#f4f8ff"], scale=0.22, seed=5, weights=(0.95, 0.05), sharp=0.97, mat="glow"),
           ramp(body, "#08123a", "#5a7ad0", lo=0.05, hi=0.95),
           ramp(glow, "#6a8aff", "#f4f8ff", mat="glow", lo=0.2, hi=1.0),
           ramp(ground, "#1a1e2e", "#4a5268"),
           ),
    Scheme("infernal",
           stripes(body, [None] * 7 + ["#ff5a14"], width=0.2, axis=(0.3, 0.5, 1), frame="model",
                   sharp=0.92, mat="glow"),
           ramp(body, "#0e0606", "#5a1a14", lo=0.05, hi=0.95),
           ramp(glow, "#8a1a06", "#ffb060", mat="glow", lo=0.2, hi=1.0),
           ramp(ground, "#1e1414", "#5a3a30"),
           ),
]



# ---------------------------------------------------------------- per model: each spirit's own kinds
def X(name, mapping, *rules):
    """A model's own scheme: rules and patterns first, then the exact per-hex recolour ("#hex" or (hex, mat))."""
    return Scheme(name, keep(hexes(RIM)), *rules, exact(mapping))


def tones(hx, cols, mat=None):
    """Map a model's tones (light to dark) onto new ones."""
    return {h: ((c, mat) if mat else c) for h, c in zip(hx, cols)}


PINKS = hexes("#d898ae", "#e6b2c2", "#eab0c2", "#efbfce", "#f3cad7", "#f6d6e0", "#f9e6ec", "#ffc4da")
CUBE = ("#b8f0e0", "#6ec8b0", "#3a8a78")
SLIME = ("#b8f0a0", "#62b84a", "#3c7d2e")
FIRE = ("#fff1a0", "#ffae3a", "#e8561c", "#9e1f10")
FROST = ("#dcf3ff", "#9fd2ee", "#5f9ac4", "#eef4f8")
LI_FLAME = ("#ff5a7a", "#d8183c", "#c88aa8")
U_GLOW = ("#d8ff9a", "#b8f080", "#7dff3a", "#7ccf4a")
UUU_METAL = ("#efebe3", "#c9c4ba", "#2c2f35", "#77726a", "#a49e94")  # sky, plate, horizon, ground, bounce
UUU_GLOW = ("#e6f4ff", "#7cc4ff")

MODEL_SCHEMES = {
    "air_elemental": [
        X("thunderhead", {"#f2f4f6": "#8a929e", "#b8c0c8": "#5a6270", "#6a7480": "#2a3038", "#fff6b0": "#b8dcff"}),
        X("dust devil", {"#f2f4f6": "#e0ccaa", "#b8c0c8": "#b89a70", "#6a7480": "#7a5e40", "#fff6b0": "#fff0e0",
                         "#a8e0ff": "#ffe0b0", "#8a8070": "#b8a070", "#9a9488": "#c8b490"}),
        X("sunset", {"#f2f4f6": "#fad8c8", "#b8c0c8": "#e8a0a8", "#6a7480": "#7a4a72", "#fff6b0": "#fff0f4",
                     "#a8e0ff": "#ffd0e8"}),
    ],
    "carbon_elemental": [
        X("graphite", {"#1c1c1e": ("#3e4046", "metal"), "#3c3d42": ("#6e727a", "metal"), "#ff6a1a": "#6ad0ff"}),
        X("diamond", {"#1c1c1e": ("#b8ccd8", "gloss"), "#3c3d42": ("#e4f0f6", "gloss"), "#5a5856": "#8aa0b0",
                      "#ff6a1a": "#9ae8ff", "#eaf6ff": "#ffffff"}),
        X("anthracite", {"#1c1c1e": ("#0e0e10", "gloss"), "#3c3d42": ("#24242a", "gloss"), "#ff6a1a": "#ff2a0a",
                         "#eaf6ff": "#9a9aa2", "#bfe0f4": "#6a6a72"}),
    ],
    "cube_slime": [
        X("amber jelly", tones(CUBE, ("#f8dca0", "#e8a83a", "#b8701e"))),
        X("violet ooze", tones(CUBE, ("#d8c0f4", "#8a5ac8", "#5a3a8a"))),
        X("clear", tones(CUBE, ("#f4fafc", "#d4e4ea", "#9ab4be"))),
    ],
    "slime": [
        X("blue", tones(SLIME, ("#c0dcff", "#4a8ae0", "#2a5aa8"))),
        X("ochre jelly", tones(SLIME, ("#f8e0a0", "#d8a030", "#a0701e"))),
        X("magenta ooze", tones(SLIME, ("#f4c0e6", "#c84aa8", "#8a2a74"))),
    ],
    "fire_elemental": [
        X("gas flame", tones(FIRE, ("#eef8ff", "#7ab8ff", "#3a6aff", "#1a2a8a"))),
        X("copper flame", tones(FIRE, ("#e8ffd8", "#a8f080", "#2ab84a", "#0e5a2a"))),
        X("potassium flame", tones(FIRE, ("#f8e8ff", "#e0b0ff", "#a050e8", "#4a1a8a"))),
    ],
    "frost_elemental": [
        X("glacier", tones(FROST, ("#a8dcf4", "#3a8ac8", "#1e4a8a", "#c8e4f4"))),
        X("hoarfrost", tones(FROST, ("#ffffff", "#e8eef2", "#b8c8d4", "#ffffff"), "satin")),
        X("black ice", {**tones(FROST, ("#6a8aa0", "#2a3440", "#141a22", "#8aa4b8")), "#cfdbe4": "#4a5866",
                        "#8aa4b8": "#2a3440"}),
    ],
    "water_elemental": [
        X("sea green", {"#3a8cc4": "#2a9a8a", "#7ccbec": "#7ce0c8", "#eaf7fb": "#e8fbf6", "#1f5f96": "#1a6a5a"}),
        X("swamp", {"#3a8cc4": "#5a6a3a", "#7ccbec": "#8a9a5a", "#eaf7fb": "#d8d8b0", "#1f5f96": "#3a4226",
                    "#bff6ff": "#e8f0a0"}),
        X("glacial melt", {"#3a8cc4": "#7ac0d8", "#7ccbec": "#c8eef8", "#eaf7fb": "#ffffff", "#1f5f96": "#4a90b8"}),
    ],
    "golem": [
        X("sandstone", {"#857f74": "#c09a6a", "#6a645b": "#a07a4a", "#5d7036": "#8a8a4a", "#5fe0ff": "#ff8a3a"}),
        X("basalt", {"#857f74": "#3e3c3a", "#6a645b": "#262422", "#5d7036": "#4a4a3a", "#5fe0ff": "#ff4a1a"}),
        X("marble", {"#857f74": "#e8e4dc", "#6a645b": "#c8c0b8", "#5d7036": "#a8b098", "#5fe0ff": "#6a9aff"}),
    ],
    "lithium_elemental": [
        X("sodium", tones(LI_FLAME, ("#ffc040", "#ff8a10", "#e8b870"))),
        X("potassium", tones(LI_FLAME, ("#d8a0ff", "#8a40d8", "#c0a0d8"))),
        X("caesium", {**tones(LI_FLAME, ("#7aa8ff", "#2a4ad8", "#98a8d8")), "#5e5f64": ("#8a7e62", "satin")}),
    ],
    "uranium_elemental": [
        X("radium", tones(U_GLOW, ("#e0f8ff", "#a0e8ff", "#5ae0ff", "#4ab0d0"))),
        X("plutonium", tones(U_GLOW, ("#ffe0c0", "#ffb080", "#ff6a2a", "#d0502a"))),
        X("thorium", tones(U_GLOW, ("#f0e0ff", "#d0b0ff", "#b070ff", "#8a5ad0"))),
    ],
    "unununium_elemental": [
        X("gunmetal", {**tones(UUU_METAL, ("#b4b8be", "#8a9098", "#16181c", "#4a4e56", "#6a6f78")),
                       **tones(UUU_GLOW, ("#f2e8ff", "#a87cff"))}),
        X("blackened silver", {**tones(UUU_METAL, ("#8a8a8e", "#505056", "#08080a", "#26262b", "#3c3c44")),
                               **tones(UUU_GLOW, ("#e0faff", "#3ab8e8"))}),
        X("white platinum", {**tones(UUU_METAL, ("#ffffff", "#e4e2de", "#5a5e66", "#a8a6a2", "#c8c6c2")),
                             **tones(UUU_GLOW, ("#ffffff", "#b0dcff"))}),
    ],
    "sakura_elemental": [
        X("plum blossom", {}, ramp(PINKS, "#b81e44", "#fbf6f4", lo=0.66, hi=0.93)),
        X("wisteria", {}, ramp(PINKS, "#6a4aa8", "#efe6fa", lo=0.66, hi=0.93)),
        X("autumn maple", {"#5e7036": "#8a6a2a"}, ramp(PINKS, "#a8240e", "#f4b040", lo=0.66, hi=0.93)),
    ],
}

AU = ("#f3d06a", "#d9a634", "#a8741c", "#6e4a12")  # gold_elemental, light to dark (metal, never glowing)
AME = ("#cdb6ea", "#9a70cc", "#673a9a", "#3c1c5e")  # crystal_elemental's amethyst, light to dark

MODEL_SCHEMES.update({
    "gold_elemental": [
        X("rose gold", tones(AU, ("#f2c4a8", "#d89878", "#a8664a", "#6a3a28"))),
        X("electrum", {**tones(AU, ("#eee8c4", "#d4cc98", "#a49a66", "#625a3c")), "#9e1024": "#1e6a8a"}),
        X("old hoard", {**tones(AU, ("#d4a850", "#a87c2a", "#74521a", "#463010")), "#9e1024": "#1a7a44",
                        "#ece6da": "#c8c0b0", "#c6beb0": "#a49c8e", "#5a5048": "#3e3a36"}),
    ],
    "crystal_elemental": [
        X("smoky quartz", tones(AME, ("#d8c8b4", "#a08a74", "#6a5444", "#3a2c24"))),
        X("rose quartz", {**tones(AME, ("#fadce6", "#eeb2c6", "#cc7c9a", "#8a4462")), "#d8a8c0": "#cdb6ea"}),
        X("fluorite", {**tones(AME, ("#c4ecd8", "#7cc4a0", "#3a8a6a", "#1c4a3a")), "#d8a8c0": "#b6a0e0"}),
    ],
})
