"""The feudal category (aristocrat, farmer, peasant woman, the children, noble rider, catapult): azure, crimson,
plague.

Original paint: plain homespun browns, blues and oatmeal linen for the peasants, plum satin and gold for the
aristocrat, a claret-and-blue caparison on the noble's grey, raw timber and iron on the catapult; dirt and grass.

- azure: the house of the blue lion, in azure and straw-gold, silvered trim, a green spring field. The noble's
  saddle-cloth is quartered azure and gold, and the catapult's timbers are painted in the house's bands.
- crimson: the house of the red hart, in crimson and black with cream linen and bright gold on an autumn stubble
  field. The noble rides a black horse under a saddle-cloth halved crimson and black; the catapult is banded red
  and black.
- plague: the bad year. Everything faded and stained, sallow skin, grey mud and ash underfoot, hems dragged
  through the muck, the catapult's timber rotten and sooty.
"""
from schemes import to, hexes, ramp, tag, quarters, halves, stripes, hem, darker, figure, mats
from palettes._folk import scheme, force, restore, cool, skin

MEMBERS = dict(categories=("feudal",))

TIMBER = ("#7a5432",)
VELVET, HORSE, MANE = "#5a1e3a", "#d8d6d0", "#8a8884"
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

HAIR = {"peasant_woman": ("#9a4a32",), "child_lantern": ("#c8862e",)}
saddle = tag("saddle") & hexes(VELVET)
timber = hexes(*TIMBER)
OVERRIDES = {  # per model, appended to that scheme's rules (so they win); wrap in force()
    "child_lantern": {s: restore(*HAIR["child_lantern"]) for s in ("azure", "crimson", "plague")},
    "peasant_woman": {"azure": force(ramp(cool, "#0a1a40", "#3a64b4", lo=0.12, hi=0.6))  # already blue: deep azure
                      + restore(*HAIR["peasant_woman"]),
                      **{s: restore(*HAIR["peasant_woman"]) for s in ("crimson", "plague")}},
    "noble_rider": {"azure": [quarters(saddle, ["#1e3a78", "#d8b448"], sharp=0.95)],
                    "crimson": [halves(saddle, ["#a01a1e", "#141214"], sharp=0.95)]
                    + force(to(tag("horse_body") & hexes(HORSE), "#1e1a1a", mat="satin"),
                            to(tag("horse_body") & hexes(MANE), "#0e0c0c")),
                    "plague": force(to(tag("horse_body") & hexes(HORSE), "#8a8676"))},
    # (patterns before force(): a frozen paint takes no pattern)
    "catapult": {"azure": [stripes(timber, [None, "#d8b448"], width=3.2, axis="z", frame="model", sharp=0.95)]
                 + force(to(timber, "#2c4a78")),
                 "crimson": [stripes(timber, [None, "#18141a"], width=3.2, axis="z", frame="model", sharp=0.95)]
                 + force(to(timber, "#7a2420")),
                 "plague": force(to(timber, "#3a3229"))},  # rotten, sooty timber
}
