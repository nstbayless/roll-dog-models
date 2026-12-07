"""The feudal category (aristocrat, farmer, peasant woman, the children, noble rider, catapult).

Each model has its own three schemes (MODEL_SCHEMES): the peasants and children in other homespun dyes (and other
skin and hair), the aristocrat in other silks, the noble on three real horse coats (bay, black, chestnut with a
flaxen mane) with a saddle-cloth to match, and the catapult in other timber. The shared SCHEMES (azure, crimson,
plague over the _folk.py paint classes) are only a fallback for models added later. The recolour helper own() is
in adventurers.py.
"""
from schemes import tag, hexes, hem, darker, figure
from palettes._folk import scheme, skin
from palettes.adventurers import own

MEMBERS = dict(categories=("feudal",))

cloths = figure & tag("robe", "*skirt", "trousers", "cape") & ~skin

SCHEMES = [
    scheme("azure",
           warm_=("#102448", "#7ea6dc", None, 0.12, 0.6),
           cool_=("#4a3a0c", "#dcc060", None, 0.12, 0.6),
           dark_=("#0e1626", "#26344c"),
           gold_=("#8c949e", "#e0e4ea", "metal"),
           ground_={"h": 92, "ds": 1.3, "dv": 1.1}),
    scheme("crimson",
           warm_=("#3a0a0e", "#d4503e", None, 0.12, 0.6),
           cool_=("#121014", "#4a4448", None, 0.12, 0.6),
           dark_=("#1c0a0c", "#3c1418"),
           pale_=("#e8d6b0", "#f6ead0"),
           ground_={"h": 38, "ds": 1.2, "dv": 1.05}),
    scheme("plague",
           first=[hem(cloths, darker(0.55), width=1.3, per="tag")],              # hems dragged through the muck
           skin_={"ds": 0.55, "dv": 0.92},
           warm_=("#24261e", "#8a8c70", None, 0.12, 0.6),
           cool_=("#1e2422", "#6a7a70", None, 0.12, 0.6),
           pale_=("#a8a28a", "#bcb69c"),
           brown_={"ds": 0.55, "dv": 0.8},
           gold_=("#5a4a2a", "#8a7a52", "metal"),
           ground_={"ds": 0.35, "dv": 0.75}),
]

HORSE = tag("horse_body")
TIMBER, TIMBER_DK, IRON = "#7a5432", "#4a3320", "#45403c"

MODEL_SCHEMES = {
    "aristocrat": [
        own("emerald court", {"#4a2347": "#1e5a3e"}),
        own("sapphire", {"#4a2347": "#1e3a7a", "#e8c9b4 #b59d8c #64564d": "#7a4a30"}),
        own("rose silk", {"#4a2347": "#b86078", "#d4a72c #c9b57a": ("#c8ccd2", "metal")}),
    ],
    "catapult": [
        own("pale ash", {TIMBER: "#b09068", TIMBER_DK: "#8a6a48"}),
        own("tarred", {TIMBER: "#3a2e26", TIMBER_DK: "#241c18", IRON: ("#5a5a5e", "metal")}),
        own("weathered grey", {TIMBER: "#847c70", TIMBER_DK: "#5e5850", "#c8b080 #aa966d": "#a8a08a"}),
    ],
    "child_hoop": [
        own("sailor blue", {"#6a5a44": "#2a3a5a", "#3a2a1e": "#c8a060"}),
        own("sunday tweed", {"#6a5a44": "#5a5a3a", "#d8d2c0": "#c8d4e0", "#d9a882 #a98365 #5d4838": "#6a4430",
                             "#3a2a1e": "#141010"}),
        own("red cap", {"#4a4e5a #3f424d #434651": "#8a2a1e", "#6a5a44": "#4a3a2c", "#d9a882 #a98365 #5d4838": "#ecc4a4",
                        "#3a2a1e": "#a2471c"}),
    ],
    "child_lantern": [
        own("bluebell", {"#7a3e5a": "#2a4a7a", "#3d5a4a": "#b08a30", "#c8862e": "#1a1412",
                         "#f0c8a8 #bb9c83 #675648": "#8a5a3a"}),
        own("meadow", {"#7a3e5a": "#3e5a2e", "#3d5a4a": "#7a4a2a", "#c8862e": "#d0aa60"}),
        own("rosehip", {"#7a3e5a": "#8a2420", "#3d5a4a": "#2a3a4e", "#c8862e": "#5a3a22",
                        "#f0c8a8 #bb9c83 #675648": "#c89a70"}),
    ],
    "child_sword": [
        own("green tunic", {"#c8742e": "#3e6a2e", "#4a5a6a": "#5a4a34", "#8a5a3a #6c462d #3b2719": "#e8c0a0",
                            "#1a1210": "#c8a060"}),
        own("blue tunic", {"#c8742e": "#2a4a8a", "#4a5a6a": "#5a5a5a"}),
        own("red tunic", {"#c8742e": "#8a1e1e", "#4a5a6a": "#3a3a3e", "#8a5a3a #6c462d #3b2719": "#c08a60",
                          "#1a1210": "#5a3a22"}),
    ],
    "farmer": [
        own("blue smock", {"#e6dcc4 #cfc6b0": "#6a84a8", "#5f4a34": "#4a4a40"}),
        own("madder red", {"#e6dcc4 #cfc6b0": "#a84a32", "#5f4a34": "#3a3a2e", "#c99a72 #9d7859 #564231": "#5a3a26",
                           "#5a3e26": "#141010"}),
        own("grey homespun", {"#e6dcc4 #cfc6b0": "#a8a49a", "#5f4a34": "#2e3a4a", "#d8c07a": "#b09a5a",
                              "#c99a72 #9d7859 #564231": "#ecc0a0", "#5a3e26": "#a2581e"}),
    ],
    "noble_rider": [
        # a bay (red-brown, black points) under a green saddle-cloth
        own("bay", {(HORSE & hexes("#d8d6d0"), "#d8d6d0"): "#5a2c16", (HORSE & hexes("#f0f0f0"), "#f0f0f0"): "#6a3620", (HORSE & hexes("#8a8884"), "#8a8884"): "#1a1412",
                    "#bab8b3": "#1a1412", "#5a1e3a": "#1e4a2e", "#2e3a5a": "#c8a040"}),
        # a black destrier under crimson, the rider olive-skinned and dark-haired
        own("black destrier", {(HORSE & hexes("#d8d6d0"), "#d8d6d0"): ("#221e1e", "satin"),
                               (HORSE & hexes("#f0f0f0"), "#f0f0f0"): "#2a2626",
                               (HORSE & hexes("#8a8884"), "#8a8884"): "#0e0c0c", "#bab8b3": "#0e0c0c",
                               "#5a1e3a": "#8a1a1e", "#2e3a5a": "#1a1a1e", "#e0b48e #af8c6f #604d3d": "#c09068",
                               "#5a3a22": "#141010"}),
        # a chestnut with a flaxen mane under royal blue
        own("chestnut", {(HORSE & hexes("#d8d6d0"), "#d8d6d0"): "#b8642a", (HORSE & hexes("#f0f0f0"), "#f0f0f0"): "#c87038", (HORSE & hexes("#8a8884"), "#8a8884"): "#d8c088",
                         "#bab8b3": "#d8c088", "#5a1e3a": "#1e3a78", "#2e3a5a": "#e8e0cc",
                         "#e0b48e #af8c6f #604d3d": "#6a4430"}),
    ],
    "peasant_woman": [
        own("madder red", {"#5b6e8a": "#8a3a2a", (tag("hair") & hexes("#9a4a32"), "#9a4a32"): "#c8a060",
                           (tag("hood") & hexes("#9a4a32"), "#9a4a32"): "#5a6a3a"}),
        own("weld green", {"#5b6e8a": "#4a6a3a", (tag("hair") & hexes("#9a4a32"), "#9a4a32"): "#141010",
                           "#e3b896 #b19075 #614f40": "#6a4430"}),
        own("russet", {"#5b6e8a": "#7a5a3a", (tag("hair") & hexes("#9a4a32"), "#9a4a32"): "#3a2a1e",
                       (tag("hood") & hexes("#9a4a32"), "#9a4a32"): "#3e4a6a", "#e3b896 #b19075 #614f40": "#c89a70"}),
    ],
}
