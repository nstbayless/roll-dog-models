"""Tomb folk (tombfolk.py): the mummy, ghoul, wraith and death knight (undead), the troll and the hyena person
(demihuman). Every model has its own three schemes (MODEL_SCHEMES, built with own() from adventurers.py): other
embalmings, other corpse pallors, other spectral lights, other cursed fires, other hides and pelts. Names are
internal only. None of the glows here is holy, so none is gold.
"""
from palettes.adventurers import own

MEMBERS = dict(names=("mummy", "ghoul", "wraith", "death_knight", "troll", "hyena_person", "hyena_carbine"))

MODEL_SCHEMES = {
    "mummy": [
        # black bog-resin embalming, smoke-browned linen, jade for lapis
        own("bog resin", {"#4e3626": "#261a14", "#cbbd98 #9e8b64 #ddd2b2": "#8c7e64", "#24428c": "#2a6a48",
                          "#a6f0de": "#c8ff9a"}),
        # salt-dried grey skin, bright new linen, a grey stone tomb
        own("salt dried", {"#4e3626": "#6e665e", "#cbbd98 #9e8b64 #ddd2b2": "#ebe6d6", "#9a3220": "#2a2a6a",
                           "#b49c70 #a8977a": "#a09c94", "#a8783a": "#8a8a84"}),
        # red-ochre wrappings over reddish skin, black inlay, red desert sand
        own("ochre", {"#4e3626": "#6a2e1e", "#cbbd98 #9e8b64 #ddd2b2": "#c49a62", "#24428c": "#1c1c24",
                       "#b49c70 #a8977a": "#b0704c", "#a6f0de": "#ff9a6a"}),
    ],
    "ghoul": [
        own("drowned blue", {"#8d918a #5d6260": "#7c8a9c", "#d8d26a": "#e4ecf2", "#b4aa92 #8a8070": "#9aa0a0"}),
        own("sallow", {"#8d918a #5d6260": "#a49c6a", "#d8d26a": "#d84a26", "#4a4236": "#5a4a2e"}),
        own("ash black", {"#8d918a #5d6260": "#4e4a48", "#d8d26a": "#f0f0dc", "#b4aa92 #8a8070": "#dcd8cc",
                          "#7a3040": "#4a1a24"}),
    ],
    "wraith": [
        own("grave green", {"#2a2e36 #3a404a": "#1e2a22", "#43505c": "#3e5446", "#5f7c86": "#5a8a62",
                            "#8cc4c2": "#8ad49a", "#c2f4ea": "#d0facc", "#e4fff8": "#f0ffe4", "#7c8a92": "#7c9284"}),
        own("violet", {"#2a2e36 #3a404a": "#221c2e", "#43505c": "#4a4060", "#5f7c86": "#6e5a94",
                       "#8cc4c2": "#a890d8", "#c2f4ea": "#e2d6ff", "#e4fff8": "#f6eeff", "#7c8a92": "#8a8098"}),
        # pale ash shroud, colourless light, red eyes
        own("ashen", {"#2a2e36 #3a404a": "#5a5654", "#43505c": "#6a6a6e", "#5f7c86": "#8e8e94",
                      "#8cc4c2": "#c8c8ce", "#c2f4ea": "#f0f0f4", "#e4fff8": "#ff5a46", "#7c8a92": "#a6a29a"}),
    ],
    "death_knight": [
        own("frost", {"#ff3a24 #ffb090": "#5ad2ff", "#3a1618 #4e2224": "#16203a", "#8a7248": ("#a6acb6", "metal")}),
        own("plague", {"#ff3a24 #ffb090": "#8aff3a", "#3a1618 #4e2224": "#1e2a14",
                       "#42454c #62666f #45474d": "#4e3c30", "#8a7248": "#5a5a30"}),
        # bleached bone-white plate, black trim and cloak, violet fire
        own("bleached", {"#42454c #62666f #45474d": "#aaa69c", "#8a7248": "#2a2a2c", "#3a1618 #4e2224": "#16141a",
                         "#ff3a24 #ffb090": "#c05aff", "#3e4149": "#2a2a30"}),
    ],
    "troll": [
        # the ONLY acid scheme: the mud pool and the blood runs turn to bubbling green acid, the steam to fumes
        own("moss grey", {"#7d7460 #968a6e": "#6a7464", "#2a221a": "#1e2418", "#c48e7e": "#c8a0a0",
                          "#3e2e1e": "#8ae030", "#6a5436": "#d4ff7a", "#6e1c14": "#8ae030",
                          "#aca89e": "#a8b898", "#d8d4cc": "#d0dccc"}),
        # a black cave floor, the pool a slick of dark blood
        own("cave blue", {"#7d7460 #968a6e": "#5e6a7a", "#2a221a": "#14161c", "#c89a20": "#d04020",
                          "#3a3428": "#2e2e34", "#3e2e1e": "#3a0e0c", "#6a5436": "#6a1c16"}),
        # red mud hide wading through red clay mud
        own("mud red", {"#7d7460 #968a6e": "#7a5446", "#c48e7e": "#d8a088",
                        "#3e2e1e": "#5a3020", "#6a5436": "#8a5838"}),
    ],
    "hyena_person": [
        # dark shaggy coat with a pale mane
        own("brown coat", {"#b39468 #d4c29a": "#6a5440", "#3e2e22": "#22180f", "#2e2219": "#c8b890",
                           "#2a201a": "#1a1410"}),
        own("grey coat", {"#b39468 #d4c29a": "#9a968a", "#3e2e22": "#262626", "#2a8a8a": "#a03020",
                          "#7a5a3a": "#5a4a3a"}),
        # warm ochre coat, black mane, red beads and a red-stained kilt
        own("ochre coat", {"#b39468 #d4c29a": "#c08850", "#3e2e22": "#4a2010", "#2e2219": "#141010",
                           "#2a8a8a": "#c8402a", "#7a5a3a": "#7a3a2a"}),
    ],
    "hyena_carbine": [
        # sooty dark coat, rust-brown mane, blued iron, a pale bleached stock, bone-white bead
        own("soot coat", {"#a8865a #cbb68c": "#5a4c40", "#3a2a1e": "#1a1410", "#2a1f16": "#6a3a20",
                          "#6a4426": "#a89070", "#3e3c3c": "#2a2e36", "#b83a28": "#e8e0cc",
                          "#6e4e34": "#4a4038"}),
        # pale sandy coat with sparse dark spots, black mane, a dark walnut stock, turquoise bead
        own("sand coat", {"#a8865a #cbb68c": "#d2bc8e", "#3a2a1e": "#4a3a2a", "#2a1f16": "#181412",
                          "#6a4426": "#3e2618", "#b83a28": "#2a9a8a", "#6e4e34": "#8a6a48"}),
        # reddish-tawny coat, grey-black mane and mask, red-ochre kilt, iron gone to rust brown
        own("tawny coat", {"#a8865a #cbb68c": "#a8603a", "#3a2a1e": "#3a1a12", "#2a1f16": "#2a2a2a",
                           "#261c16": "#1e1e1e", "#6e4e34": "#8a3a26", "#3e3c3c": "#5a4436",
                           "#b83a28": "#e0b040"}),
    ],
}
