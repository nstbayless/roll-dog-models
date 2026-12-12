"""Horrors (the "horrors" category): every model has its own three schemes (MODEL_SCHEMES), plausible for that
horror: the nun in the habits of other orders, the flesh things drowned, rotting, charred or bloodless, the
winged eye with other irises, the maw in other ground. Bases: dark rim #2a2724; `soil()` repaints the ground.
"""
from schemes import Scheme, hexes, mats, figure, tag, ramp, exact, to, camo, stripes  # noqa: F401
from palettes.demihuman import S, fig

MEMBERS = dict(categories=("horrors",))

NUN_HABIT, NUN_VEIL = fig("#1a1a20") & ~tag("wimple"), fig("#1a1a20") & tag("wimple")
NUN_SAW, NUN_SKIN = fig("#c8b432"), fig("#e2c0a8", "#b09683", "#615348")
CRAWL, CRAWL_SH, CRAWL_EYE = fig("#b4b8b0"), fig("#6e665a", "#6a6e7a"), fig("#e8f0e0")
HOUND, HOUND_DK, HOUND_BONE, HOUND_EYE = fig("#b06a5e"), fig("#7a3a36"), fig("#e2d6bc"), fig("#e8d020")
HEAP_SKIN = fig("#c9b2a0", "#d9a98a", "#b88a6a", "#e6c3a8", "#a9ae9c", "#8a5a3e", "#6a4632")
HEAP_CLOTH = fig("#48505a", "#4c5044", "#5e4c40", "#6e6450", "#5a554c")
MANTA, MANTA_BELLY, MANTA_MID = fig("#18141e", "#2a2632"), fig("#d0c4b0"), fig("#9a8a96")
MANTA_EYE = fig("#b8ff5a")
MAW = fig("#9e3a44", "#c0586a")
NIGHT, NIGHT_MID, NIGHT_MASK, NIGHT_GLOW = fig("#0c0a10"), fig("#3e3650"), fig("#ece6dc"), fig("#ffd23a")
SEVEN_SKIN, SEVEN_ROBE = fig("#6f93c9", "#57739d", "#303f56"), fig("#24242a", "#141418")
HAND = fig("#c9a690", "#9e7c6a", "#a8868c", "#a8939c", "#83646f", "#d8c0b0")
HAND_BLOOD = hexes("#8e0f14", "#5a0a0e", "#8a1e24")
LEG, LEG_CLAW = fig("#4a4448", "#2a2428", "#5a544c", "#7a6a5a"), fig("#e8dcc4")
EYE_IRIS, EYE_WING = fig("#c9a227"), fig("#7a3a44", "#9a5e5a")
MED_SKIN, MED_SCALE, MED_SCALE_DK, MED_LIPS = fig("#93a18a"), fig("#84957d"), fig("#4a5c48", "#3c4838"), fig("#9a8080")
MED_SNAKE, MED_SNAKE2, MED_BAND, MED_BELLY = fig("#5a8c6c"), fig("#857a46"), fig("#2c3a28"), fig("#c2bc8a")
MED_EYE, MED_SN_EYE, MED_COILS = fig("#d4e08e"), fig("#e2d270"), fig("#3f6450")
BRAIN, MEAT, FAT = fig("#c47884", "#e6a8ae"), fig("#a8543a", "#b03a30", "#7a3a28", "#d08070", "#9a3a4a"), fig("#f2dcc8")

MODEL_SCHEMES = {
    # the habits of other orders, with other chainsaws and other faces
    "chainsaw_nun": [
        S("brown habit", to(NUN_HABIT, "#4a3424"), to(NUN_VEIL, "#3a2a1e"), to(NUN_SAW, "#e8701a"),
          ramp(NUN_SKIN, "#3a2214", "#8a5a3e", lo=0.3, hi=0.8)),
        S("white habit", to(NUN_HABIT, "#e6e2d8"), to(NUN_SAW, "#c81e1e")),
        S("grey sisters", to(NUN_HABIT, "#55585e"), to(NUN_VEIL, "#3a3c42"), to(NUN_SAW, "#3a8a3a"),
          ramp(NUN_SKIN, "#2a1810", "#5a3a28", lo=0.3, hi=0.8)),
    ],
    # a drowned grey-green crawler, a charred one cracked with embers, a jaundiced one
    "crawler": [
        S("drowned", to(CRAWL, "#7a9090"), ramp(CRAWL_SH, "#2e3a40", "#4a5a5a"), to(CRAWL_EYE, "#8af0e0"),
          ground="bog"),
        S("charred", camo(CRAWL, [None, "#ff5a1a"], scale=0.35, seed=5, weights=(0.88, 0.12), sharp=0.95,
                          mat="glow"),
          to(CRAWL, "#2a2422"), ramp(CRAWL_SH, "#141010", "#1e1a18"), to(CRAWL_EYE, "#ff8a3a"), ground="ash"),
        S("jaundiced", to(CRAWL, "#c8b878"), ramp(CRAWL_SH, "#5a4a2a", "#7a6a3a"), to(CRAWL_EYE, "#e8e060")),
    ],
    "flesh_hound": [
        S("raw crimson", to(HOUND, "#8a1a1e"), to(HOUND_DK, "#4a0a0e")),
        S("gangrene", to(HOUND, "#6a7a4a"), to(HOUND_DK, "#3a3a22"), to(HOUND_BONE, "#c8b880"),
          to(HOUND_EYE, "#c8ff4a"), ground="bog"),
        S("albino", to(HOUND, "#e8d6ce"), to(HOUND_DK, "#c08890"), to(HOUND_EYE, "#e02020")),
    ],
    # the whole heap drowned, mummified in a dry pit, or sallow and pocked in a plague pit
    "limb_heap": [
        S("drowned", ramp(HEAP_SKIN, "#3a4a50", "#9ab0b0", lo=0.25, hi=0.8),
          ramp(HEAP_CLOTH, "#1a2420", "#4a5a50", lo=0.25, hi=0.45), ground="bog"),
        S("mummified", ramp(HEAP_SKIN, "#3a2410", "#a07a50", lo=0.25, hi=0.8),
          ramp(HEAP_CLOTH, "#6a5a40", "#a8987a", lo=0.25, hi=0.45), ground="sand"),
        S("plague pit", camo(HEAP_SKIN, [None, "#5a2a2a"], scale=0.18, seed=8, weights=(0.94, 0.06), sharp=0.95),
          ramp(HEAP_SKIN, "#5a5232", "#b8ac80", lo=0.25, hi=0.8),
          ramp(HEAP_CLOTH, "#2a2224", "#5a4e4a", lo=0.25, hi=0.45), ground="ash"),
    ],
    "manta_horror": [
        S("abyssal", ramp(MANTA, "#0a1628", "#16304c"), to(MANTA_BELLY, "#8ab0c0"), to(MANTA_MID, "#4a6a80"),
          to(MANTA_EYE, "#40f0ff")),
        S("blood manta", ramp(MANTA, "#3a0a0e", "#5e161a"), to(MANTA_BELLY, "#e0b8a0"), to(MANTA_MID, "#8a4a4a"),
          to(MANTA_EYE, "#ff7a1a")),
        S("cave albino", ramp(MANTA, "#b8b0b0", "#d8d0d0"), to(MANTA_BELLY, "#f2ece4"), to(MANTA_MID, "#c89aa0"),
          to(fig("#7a2a3a"), "#a01a2a"), to(MANTA_EYE, "#ff2a2a")),
    ],
    # the maw in other ground: a sandworm's throat, a bog maw, an ice maw
    "maw_pit": [
        S("sand maw", ramp(MAW, "#a8783a", "#d8a868"), ground="sand"),
        S("bog maw", ramp(MAW, "#3e4e22", "#7a8a42"), ground="bog"),
        S("ice maw", ramp(MAW, "#3a4a8a", "#7484c8"), ground="snow"),
    ],
    "nightmare": [
        S("hellfire", to(NIGHT_GLOW, "#ff4a14"), to(NIGHT_MID, "#4a1a1a")),
        S("witchlight", to(NIGHT_GLOW, "#7aff4a"), to(NIGHT, "#08140c"), to(NIGHT_MID, "#1e3a2a")),
        S("pale rider", to(NIGHT, "#7a7a80"), to(NIGHT_MID, "#4a4a52"), to(NIGHT_MASK, "#141414"),
          to(NIGHT_GLOW, "#a8e0ff")),
    ],
    "seven_arms": [
        S("corpse grey", ramp(SEVEN_SKIN, "#3e4244", "#a8aca8", lo=0.2, hi=0.6), ramp(SEVEN_ROBE, "#2a0608", "#4a0e12"),
          to(fig("#c8141e"), "#e8d8a0")),
        S("violet", ramp(SEVEN_SKIN, "#3a2a50", "#8a6ab0", lo=0.2, hi=0.6), ramp(SEVEN_ROBE, "#b8b4ac", "#dcd8d0"),
          to(fig("#c8141e"), "#2a2a2a")),
        S("verdigris", ramp(SEVEN_SKIN, "#1e4a3a", "#5aa088", lo=0.2, hi=0.6), ramp(SEVEN_ROBE, "#2e2410", "#4e3e1a")),
    ],
    # whose hand: a dark-skinned hand, a rotting one, a frozen one with a silver ring
    "severed_hand": [
        S("brown hand", ramp(HAND, "#2a160c", "#7a4a30", lo=0.3, hi=0.75)),
        S("rotting", ramp(HAND, "#2e3a20", "#9aa070", lo=0.3, hi=0.75), to(HAND_BLOOD, "#3a1e0c"),
          to(fig("#d8c0b0"), "#c8b870"), ground="bog"),
        S("frozen", ramp(HAND, "#4a5a7a", "#c8d4e4", lo=0.3, hi=0.75), to(fig("#d4a72c"), "#c8ccd0", mat="metal"),
          ground="snow"),
    ],
    "skyward_leg": [
        S("bone", ramp(LEG, "#8a8070", "#e0d8c8", lo=0.15, hi=0.45), to(LEG_CLAW, "#2a2428")),
        S("rust chitin", ramp(LEG, "#3a0e06", "#8a3418", lo=0.15, hi=0.45)),
        S("black gloss", ramp(LEG, "#060608", "#1e1c22", lo=0.15, hi=0.45, mat="gloss"), to(LEG_CLAW, "#c8141e")),
    ],
    # other irises: an ice-blue eye on grey wings, a serpent-green eye, a milky cataract on pale wings
    "winged_eye": [
        S("ice blue", to(EYE_IRIS, "#4a8ad8"), ramp(EYE_WING, "#2e3048", "#5a5a7a")),
        S("serpent green", to(EYE_IRIS, "#5ac83a"), ramp(EYE_WING, "#1e2a1e", "#4a5a3a")),
        S("cataract", to(EYE_IRIS, "#c8ccd0"), to(fig("#e2cfc0"), "#d8d0c4"), ramp(EYE_WING, "#a88880", "#e0c8c0")),
    ],
    # the brain-meat pickled in a jar, smoked, or gone off
    "porkbrains": [
        S("pickled", ramp(BRAIN, "#a8a080", "#d8d4b8"), ramp(MEAT, "#4a3a2e", "#8a7a62"), to(FAT, "#e8e4cc")),
        S("smoked", ramp(BRAIN, "#9a5a32", "#d09a66"), ramp(MEAT, "#2e1206", "#6a2a12"), to(FAT, "#d8b07a")),
        S("rotten", ramp(BRAIN, "#6a7a4a", "#b0b888"), ramp(MEAT, "#222816", "#4e4a2a"), to(FAT, "#c8c890"),
          ground="bog"),
    ],
    # the gorgon pale as a cave albino, black as an adder, or copper-skinned with verdigris-banded snakes
    "medusa_head": [
        S("albino", to(MED_SKIN, "#e2d8d2"), to(MED_SCALE, "#c4b4b8"), to(MED_SCALE_DK, "#a8949c"),
          to(MED_SNAKE, "#e8e0d2"), to(MED_SNAKE2, "#e6cfc4"), to(MED_BAND, "#c48a96"), to(MED_BELLY, "#f4eee4"),
          to(MED_EYE, "#d83a44"), to(MED_SN_EYE, "#d83a44"), to(MED_LIPS, "#c8a0a6"), to(MED_COILS, "#c8b8ae")),
        S("black adder", to(MED_SKIN, "#7a7e78"), to(MED_SCALE, "#5a5e5a"), to(MED_SCALE_DK, "#2a2e2a"),
          to(MED_SNAKE, "#1e211e"), to(MED_SNAKE2, "#34362e"), to(MED_BAND, "#a8a27a"), to(MED_BELLY, "#5a5a50"),
          to(MED_EYE, "#d8e89a"), to(MED_SN_EYE, "#d8e89a"), to(MED_LIPS, "#806e72"), to(MED_COILS, "#141614")),
        S("copper", to(MED_SKIN, "#8a6a52"), to(MED_SCALE, "#7a6046"), to(MED_SCALE_DK, "#5a3e2a"),
          to(MED_SNAKE, "#b46e3e"), to(MED_SNAKE2, "#3e7a64"), to(MED_BAND, "#2a3a30"), to(MED_BELLY, "#e0c49a"),
          to(MED_EYE, "#cce8a8"), to(MED_SN_EYE, "#cce8a8"), to(MED_LIPS, "#8e5e58"), to(MED_COILS, "#6a3a1e")),
    ],
}
