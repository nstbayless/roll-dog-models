"""Wild beasts (wildbeasts.py): the giant rat, crocodile, giant snake, giant scorpion, owl bear and pack pony.

Each has its OWN three believable forms (MODEL_SCHEMES): other rat coats, crocodile and constrictor species,
scorpion colourings, owl plumages and pony breeds. Names are internal authoring notes only.
"""
from schemes import hexes, camo, stripes, darker
from palettes.adventurers import own

MEMBERS = dict(names=("giant_rat", "crocodile", "giant_snake", "giant_scorpion", "owl_bear", "pack_pony"))

# original paints, by model
RAT_FUR, RAT_BELLY, RAT_SKIN, RAT_EYE = "#5b5046 #3e352e", "#8c7f6c", "#c48a80 #9a7468", "#8a1612"
CROC_HIDE, CROC_BELLY, CROC_EYE, CROC_GROUND = "#4e5a34 #363f24", "#b5aa7c", "#c8b030", "#5e5240"
SNAKE_SKIN, SNAKE_BLOTCH, SNAKE_BELLY, SNAKE_EYE = "#7d6c3c", "#3a2e1a", "#d4c898", "#d09a2a"
SC_CHITIN, SC_LEG, SC_CLAW, SC_VENOM, SC_GROUND = "#5a3220 #2a1810", "#6a3c26", "#2a1a12 #1a1210", "#a8d84a", "#b09468"
OB_FUR, OB_FEATH, OB_FACE, OB_EYE = "#4e3a2a #6e5640", "#8a7052 #5e4a34 #33261a", "#d6c6a2", "#e0861a"
PONY_COAT, PONY_MANE, PONY_BLANKET = "#8a6a44", "#2a2018", "#7a2e24"

MODEL_SCHEMES = {
    "giant_rat": [
        own("black rat", {RAT_FUR: "#2c2826", RAT_BELLY: "#4a4440"}),
        own("pale escapee", {RAT_FUR: "#d2cabb", RAT_BELLY: "#e8e2d4", RAT_EYE: "#8a1820"}),
        own("ginger sewer rat", {RAT_FUR: "#8a5a30", RAT_BELLY: "#c29c6c"}),
    ],
    "crocodile": [
        own("saltwater", {CROC_HIDE: "#6e6842", CROC_BELLY: "#ddd3ac"}),
        own("swamp black", {CROC_HIDE: "#2c3028", CROC_BELLY: "#8c886a", CROC_EYE: "#9ab040",
                            CROC_GROUND: "#3e3a30"}),
        own("river mottled", {CROC_HIDE: "#6a7044", CROC_BELLY: "#cfc49a"},
            camo(hexes(*CROC_HIDE.split()), [None, darker(0.55)], scale=1.6, seed=5, weights=(0.68, 0.32),
                 sharp=0.9)),
    ],
    "giant_snake": [
        own("rock python", {SNAKE_SKIN: "#8c7c5c", SNAKE_BLOTCH: "#4a3a26", SNAKE_BELLY: "#e2dabc"}),
        own("emerald", {SNAKE_SKIN: "#2e7a3a", SNAKE_BLOTCH: "#d8e8c8", SNAKE_BELLY: "#d8d878",
                        SNAKE_EYE: "#c8c040"}),
        own("albino", {SNAKE_SKIN: "#e8dcc0", SNAKE_BLOTCH: "#dca840", SNAKE_BELLY: "#f4ecd8",
                       SNAKE_EYE: "#c83030"}),
    ],
    "giant_scorpion": [
        own("black emperor", {SC_CHITIN: "#202024", SC_LEG: "#2a2a2e", SC_CLAW: "#101012",
                              SC_GROUND: "#7a6a54"}),
        own("desert straw", {SC_CHITIN: "#c49a50", SC_LEG: "#d4ac62", SC_CLAW: "#5a3e1e"}),
        own("cave slate", {SC_CHITIN: "#3a4a5a", SC_LEG: "#4a5a6a", SC_CLAW: "#182028", SC_VENOM: "#5ad8c8",
                           SC_GROUND: "#6a6a66"}),
    ],
    "owl_bear": [
        own("snowy", {OB_FUR: "#d2cec6", OB_FEATH: "#eeeae2", OB_FACE: "#fafaf4", OB_EYE: "#f0c020"},
            stripes(hexes("#8a7052"), [None, None, "#6a6660"], width=0.35, axis="z", frame="model", sharp=0.9)),
        own("barn", {OB_FUR: "#6a4a30", OB_FEATH: "#c89a5a", OB_FACE: "#f4efe4", OB_EYE: "#1a1210"}),
        own("black forest", {OB_FUR: "#201c1a", OB_FEATH: "#4c4438", OB_FACE: "#8a7a62", OB_EYE: "#e05a1a"}),
    ],
    "pack_pony": [
        own("grey dun", {PONY_COAT: "#8c8a84", PONY_MANE: "#2e2c2a", PONY_BLANKET: "#2e4a6a"}),
        own("flaxen chestnut", {PONY_COAT: "#8a4a24", PONY_MANE: "#c8a46e", PONY_BLANKET: "#3a5a2a"}),
        own("black fell", {PONY_COAT: "#24201e", PONY_MANE: "#141210", PONY_BLANKET: "#8a6a3a"}),
    ],
}
