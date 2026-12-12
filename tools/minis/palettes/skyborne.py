"""Skyborne monsters and the wagon (skyborne.py): each has its OWN three plausible forms (MODEL_SCHEMES), not a
category theme.

- wyvern: an ash-grey drake with a blood-red membrane, a banded sand wyvern, a near-black marsh wyvern.
- griffin: a white-headed sea-eagle fore over a dun lion, a barred snowy griffin, a rufous kite over a red lion.
- harpy: barn-owl (buff and white, dark skin), crow (black, pale skin), kestrel (russet and barred, brown skin).
- wagon: blue-painted box on red running gear, dark oak with an oxblood tilt, weathered silver-grey timber.
Recolours use own() from adventurers.py: listed ORIGINAL hexes all move by the same shift as the first, so shades
keep their spread. Scheme names are internal only.
"""
from schemes import hexes, figure, base, tag, stripes, camo, darker
from palettes.adventurers import own

MEMBERS = dict(names=("wyvern", "griffin", "harpy", "wagon"))

ACROSS = (0.2, 1.0, 0.35)  # bands across a beast's body

# wyvern paints
W_SCALE, W_DK, W_BELLY, W_MEM, W_HORN, W_STING, W_EYE = ("#4e5a3c", "#2f3826", "#a99c6c", "#6a3e30", "#d8ccb0",
                                                        "#2a2220", "#d8d050")
W_GROUND, W_ROCK, W_GRASS = "#5c564a", "#726b60", "#6a6a3a"
# griffin paints
G_FEATH, G_FEATH_DK, G_HEAD, G_FUR, G_FUR_DK, G_BEAK, G_LEG = ("#5a3e26", "#3a2818", "#a87c46", "#b48c58",
                                                              "#6a4a2e", "#d4aa3a", "#c8a24a")
# harpy paints
H_SKIN, H_LIPS, H_FEATH, H_LT, H_DK, H_LEG, H_HAIR, H_EYE = ("#c89a7c", "#8a4a46", "#5e4632", "#8c7458", "#2e2219",
                                                             "#a8925e", "#2a1d16", "#c8a018")
# wagon paints
V_WOOD, V_WOOD_DK, V_IRON, V_CANVAS, V_ROPE, V_SACK, V_BARREL, V_HOOP = (
    "#8a6440", "#5a3e26", "#3e3a36", "#d6ccae", "#b8a078", "#a88f66", "#7a5232", "#4a4440")

W_HIDE = figure & hexes(W_SCALE)
G_WING = figure & hexes(G_FEATH, G_FEATH_DK)
H_PLUME = figure & hexes(H_FEATH, H_DK)
CARGO = tag("cargo")

MODEL_SCHEMES = {
    "wyvern": [
        own("ash drake", {W_SCALE: "#62646a", W_DK: "#34363c", W_BELLY: "#b8b0a2", W_MEM: "#7a1e1c",
                          W_STING: "#141416", W_EYE: "#e86a1a"},
            stripes(W_HIDE, [None, None, None, darker(0.6)], width=0.5, axis=ACROSS, frame="model", sharp=0.85)),
        own("sand wyvern", {W_SCALE: "#a27a46", W_DK: "#6a4626", W_BELLY: "#e2cfa2", W_MEM: "#b48a58",
                            W_STING: "#3a2414", W_GROUND: "#b49a6c", W_ROCK: "#c0a47a", W_GRASS: "#8a7a42"},
            camo(W_HIDE, [None, darker(0.62)], scale=0.45, seed=6, weights=(0.72, 0.28), sharp=0.85)),
        own("marsh wyvern", {W_SCALE: "#2a3230", W_DK: "#141a18", W_BELLY: "#6a7656", W_MEM: "#384836",
                             W_HORN: "#8a8670", W_EYE: "#e04a1a", W_GROUND: "#3e4232", W_GRASS: "#4e6a2e"}),
    ],
    "griffin": [
        own("sea eagle", {G_HEAD: "#ece6d8", G_FEATH: "#3c2c1e", G_FEATH_DK: "#22180f", G_FUR: "#a68662",
                          G_FUR_DK: "#5a4430"}),
        own("snowy", {G_HEAD: "#f2f0ea", G_FEATH: "#dcd8d0", G_FEATH_DK: "#6e6a66", G_FUR: "#d8ceba",
                      G_FUR_DK: "#8a806e", G_BEAK: "#2a2826", G_LEG: "#5a5650"},
            stripes(G_WING, [None, None, "#4a4644"], width=0.45, axis=(0.3, 0.3, 1), frame="model", sharp=0.85)),
        own("red kite", {G_HEAD: "#c8bcae", G_FEATH: "#8e421e", G_FEATH_DK: "#2e1810", G_FUR: "#a4643a",
                         G_FUR_DK: "#4a2614"}),
    ],
    "harpy": [
        own("barn owl", {f"{H_SKIN} {H_LIPS}": "#6e4630", H_FEATH: "#c8a068", H_LT: "#f0eadf", H_DK: "#8a6a44",
                         H_HAIR: "#121010", H_LEG: "#8a8270"},
            camo(H_PLUME, [None, "#6a5440"], scale=0.25, seed=4, weights=(0.85, 0.15), sharp=0.95)),
        own("crow", {f"{H_SKIN} {H_LIPS}": "#e4c6ae", H_FEATH: "#1e1e26", H_LT: "#3c3c4a", H_DK: "#0e0e12",
                     H_HAIR: "#0c0a0c", H_LEG: "#2e2c2a", H_EYE: "#b8c8d8"}),
        own("kestrel", {f"{H_SKIN} {H_LIPS}": "#7a4a32", H_FEATH: "#9a4e26", H_LT: "#dcbc94", H_DK: "#3a2214",
                        H_HAIR: "#5a2412", H_LEG: "#d0a840"},
            stripes(H_PLUME, [None, None, "#2e1a10"], width=0.35, frame="model", sharp=0.85)),
    ],
    "wagon": [
        own("painted", {V_WOOD: "#3a5878", V_WOOD_DK: "#8a2a1e", V_CANVAS: "#e2dcc8",
                        (CARGO & hexes(V_WOOD), V_WOOD): "#9a7448"}),
        own("oak and oxblood", {V_WOOD: "#5c4430", V_WOOD_DK: "#34261a", V_CANVAS: "#86382c", V_BARREL: "#5a3a22",
                                V_ROPE: "#a89070"}),
        own("weathered", {V_WOOD: "#8c867a", V_WOOD_DK: "#5c5650", V_CANVAS: "#b4a888", V_IRON: "#6a3e26",
                          V_HOOP: "#6a3e26", V_SACK: "#8a7c62", V_BARREL: "#6e665a"}),
    ],
}
