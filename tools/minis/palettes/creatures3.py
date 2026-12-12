"""Creatures, third batch (creatures3.py) and the restored centaur archer (creatures.py centaur_bow).

Each has its OWN three believable forms (MODEL_SCHEMES): other ant species, smearmeier skins, cow coats (the two
the brief asks for, white with a black back and black with a white underbelly, plus a red one with a white face)
and horse coats with the rider's skin changing too. The acid stays a sickly green in every scheme. Names are
internal authoring notes only.
"""
from palettes.adventurers import own

MEMBERS = dict(names=("smearmeier", "giant_ant", "acid_ant", "cow_halberd", "centaur_bow"))

# original paints, by model
SM_NOSE = "#8a6a58"
SM_SKIN, SM_BELLY, SM_LIP, SM_EYE, SM_LID, SM_WART, SM_SLIME = (
    "#6a6c48 #4a4c30", "#b2a47c", "#a46a62", "#d8b028", "#5c5e3e", "#848660", "#b4c88a")
GA_RED, GA_GAST, GA_LEG, GA_MAND = "#3e1612 #461a14 #24100c", "#141214 #2e2624", "#4a1c14 #5a2618", "#7a3a16"
AA_RED, AA_GAST, AA_LEG, AA_MAND = "#8a3a1c #94401e #3a180c", "#1e1a18 #4a3a2a", "#6e3018 #7e3a1c", "#5a2c14"
COW_WHITE, COW_BLACK, COW_BELLY, COW_FACE, COW_MUZZLE, COW_TUFT = (
    "#ece8e0", "#1e1c1c", "#ebe6dc", "#f0d8d2", "#e2a2a0", "#2a2624")
CB_COAT, CB_MANE, CB_SKIN, CB_HAIR = "#8a4e2a", "#2a1a12", "#c99a72", "#2a1a12"

MODEL_SCHEMES = {
    "smearmeier": [
        own("cellar grey", {SM_SKIN: "#6e6874", SM_NOSE: "#9a8088", SM_BELLY: "#c4b8b4", SM_LIP: "#b0788a", SM_LID: "#5e5866",
                            SM_WART: "#857c88", SM_EYE: "#c8c0a0", SM_SLIME: "#d4d4dc"}),
        own("rust bog", {SM_SKIN: "#7a4a2e", SM_NOSE: "#9a5e48", SM_BELLY: "#c8a47a", SM_LIP: "#9a4a3a", SM_LID: "#6a3e28",
                         SM_WART: "#946042", SM_EYE: "#e0701a", SM_SLIME: "#d8c48a"}),
        own("pond green", {SM_SKIN: "#3e6a4a", SM_NOSE: "#8a6e5e", SM_BELLY: "#c8c890", SM_LIP: "#b46a6e", SM_LID: "#355a3e",
                           SM_WART: "#5a845e", SM_EYE: "#e8d040", SM_SLIME: "#b8dcb0"}),
    ],
    "giant_ant": [
        own("jet black", {GA_RED: "#1c1a1c", GA_GAST: "#0e0c0e", GA_LEG: "#262224", GA_MAND: "#8a4a1a"}),
        own("golden", {GA_RED: "#b06a1e", GA_GAST: "#1a1210", GA_LEG: "#c8862e", GA_MAND: "#e8c060"}),
        own("pale soldier", {GA_RED: "#c49a6a", GA_GAST: "#6a4a32", GA_LEG: "#d4b080", GA_MAND: "#7a3a14"}),
    ],
    "acid_ant": [
        own("black carpenter", {AA_RED: "#2a2224", AA_GAST: "#141012", AA_LEG: "#2e2628", AA_MAND: "#6a3a1a"}),
        own("honey desert", {AA_RED: "#c88a40", AA_GAST: "#8a5a26", AA_LEG: "#d49a50", AA_MAND: "#4a2a12"}),
        own("blood red", {AA_RED: "#7a1410", AA_GAST: "#3a0e0e", AA_LEG: "#5a1410", AA_MAND: "#1a0e0a"}),
    ],
    "cow_halberd": [
        own("white, black back", {COW_WHITE: "#f2efe8", COW_BELLY: "#f0ece4"}),
        own("black, white underbelly", {COW_WHITE: "#1e1c1c", COW_BELLY: "#ece8e0", COW_FACE: "#262222",
                                        COW_MUZZLE: "#c48a8c"}),
        own("red, white face", {COW_WHITE: "#8a3e22", COW_BLACK: "#6a2c16", COW_BELLY: "#e8e0d0",
                                COW_FACE: "#f0e2da", COW_TUFT: "#4a2214"}),
    ],
    "centaur_bow": [
        own("bay", {CB_COAT: "#4e2612", CB_MANE: "#141010", CB_SKIN: "#7a4c30"}),
        own("dapple grey", {CB_COAT: "#8a8a90", CB_MANE: "#e0e0e0", CB_SKIN: "#f0c8a8"}),
        own("palomino", {CB_COAT: "#d4a450", CB_MANE: "#f0e8d0", CB_SKIN: "#b07a50"}),
    ],
}
