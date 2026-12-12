"""The adventurers category (wizard, cleric, paladin, thief, pirate, monk, ninja, nun and the rest).

Every hero has their OWN three schemes (MODEL_SCHEMES): other outfits that suit them (another order, another
season, another rank or region), and often another skin tone and hair colour. The shared SCHEMES below (royal,
winter, shadow over the _folk.py paint classes) are only a fallback for heroes added later.

The recolour helpers (shift, own) live here and the other non-army modules import them: own("name", {"#a #b": "#c"})
recolours the paints whose ORIGINAL hex is listed, all by the same shift in hue, saturation and value that takes the
first of them to the new colour, so a set of shades (skin and its shading, a robe and its folds) keeps its spread.

Layout branches in model code: barbarian()'s woad fires on "winter" and paladin()'s gilt cross on "royal", so
those two keep those names. Holy glows (the nun's, the friar's and the prophet's star-bursts) stay gold: the engine
guards them.
"""
import colorsys

from schemes import Scheme, Match, ramp, to, hexes, tag, mats, stripes, quarters, hem, halves, camo, darker, \
    figure, base, hsvhex
from palettes._folk import scheme, force

MEMBERS = dict(categories=("adventurers",))


# ---------------------------------------------------------------- helpers (shared by the non-army modules)
def _hsv(h):
    h = h.lstrip("#")
    return colorsys.rgb_to_hsv(*(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))


def shift(src, dst):
    """A colour function: the paint's original colour moved as src moves to dst (hue turned, saturation and value
    scaled), so shades of one paint stay shades of the new one."""
    sh, ss, sv = _hsv(src)
    dh, ds, dv = _hsv(dst)

    def f(p):
        h, s, v = _hsv(p.orig)
        nh = dh if ss < 0.06 or s < 0.04 else h + (dh - sh)
        ns = s * ds / ss if ss >= 0.06 else ds + (s - ss)
        nv = v * dv / sv if sv >= 0.03 else dv + (v - sv)
        return hsvhex(nh * 360, ns, nv)
    return f


def recolour(spec):
    """Rules from {key: new}. key: "#hex #hex ..." (original hexes; the first is the reference) or (matcher,
    "#ref"); new: "#hex" or ("#hex", material). Later keys win, so put tag-limited keys after plain ones."""
    rules = []
    for k, v in spec.items():
        new, mat = v if isinstance(v, tuple) else (v, None)
        if isinstance(k, tuple):
            m, ref = k
        else:
            hs = k.split()
            m, ref = hexes(*hs), hs[0]
        rules.append(to(m, shift(ref, new), mat=mat))
    return rules


def own(name, spec, *extra):
    """A model's own scheme: the recolour spec, then any extra rules or patterns (which win)."""
    return Scheme(name, *recolour(spec), *extra)


# ---------------------------------------------------------------- the shared fallback
TABARD = tag("tabard") & ~tag("charge")
SHIELD = tag("kite_shield") & hexes("#e9e2d0")
robes = figure & tag("robe", "*skirt", "cape", "leaned_cape", "cloak", "fitted_robe") & ~mats("skin")

SCHEMES = [
    scheme("royal",
           first=[hem(robes, "#d4aa40", width=0.7, sharp=0.95, mat="metal", per="tag")],
           warm_=("#26103c", "#b48ae0", None, 0.12, 0.6),
           cool_=("#0c1640", "#5a7ad8", None, 0.12, 0.6),
           dark_=("#141018", "#2e2638"),
           pale_=("#e2d2a8", "#f6ecd2"),
           steel_=("#9ca0aa", "#e4e6ec", "metal"),
           glow_={"h": 46, "s": 0.55},
           ground_=("#5a5662", "#c9c4d2", None, 0.1, 0.55)),
    scheme("winter",
           first=[hem(robes, "#eef0f2", width=1.0, per="tag")],
           warm_=("#3e444e", "#e2e8ee", None, 0.12, 0.6),
           cool_=("#1c2836", "#9fbcd6", None, 0.12, 0.6),
           drab_=("#2e3034", "#8a9098", None, 0.12, 0.6),
           dark_=("#1a2028", "#38424e"),
           pale_=("#eef2f6", "#ffffff"),
           brown_={"ds": 0.6},
           glow_={"h": 196, "s": 0.5},
           ground_=("#a8b2be", "#f4f7fa", None, 0.1, 0.55)),
    scheme("shadow",
           first=[hem(robes, darker(0.45), width=1.2, per="tag")],
           warm_=("#1a080a", "#6a2028", None, 0.12, 0.6),
           cool_=("#121114", "#4e4856", None, 0.12, 0.6),
           drab_=("#141210", "#3e3630", None, 0.12, 0.6),
           dark_=("#0c0b0e", "#1e1c22"),
           pale_=("#8e8678", "#b2aa98"),
           brown_={"ds": 0.7, "dv": 0.6},
           steel_=("#2e3038", "#5a5e6a", "metal"),
           gold_=("#5a4022", "#9a7442", "metal"),
           glow_={"h": 128, "s": 0.6},
           ground_=("#18181c", "#4a4a54", None, 0.1, 0.55)),
]

# ---------------------------------------------------------------- each hero's own schemes
SNOW_BASE = {"#4e4a44 #66605a": "#c8ced6"}

MODEL_SCHEMES = {
    "barbarian": [
        # a northern raider in wolf-grey furs, flaxen hair; the woad is barbarian()'s "winter" branch
        own("winter", {"#a8644a #834e3a #482b20": "#e2b49a", "#6a2c14": "#c8a060", "#8a7660": "#9a9894",
                       "#4a2e1a #5e4027 #6b4426": "#3e342e"}),
        own("steppe horseman", {"#a8644a #834e3a #482b20": "#c08a64", "#6a2c14": "#1a1410",
                                "#8a7660": "#a0582a", "#4a2e1a #5e4027 #6b4426": "#7a5232"}),
        own("lion hunter", {"#a8644a #834e3a #482b20": "#5a3624", "#6a2c14": "#141010", "#8a7660": "#c09a52",
                            "#4a2e1a #5e4027 #6b4426": "#8a5a2a", "#b8962e": "#d8d0c0"}),
    ],
    "blade_rush": [
        own("silver fox", {"#efc8a8": "#f2d0b4", (tag("hair", "brows") & hexes("#c8203a"), "#c8203a"): "#d8dce4",
                           (tag("sash"), "#c8203a"): "#1a8a8a", "#1e2a4a": "#1a1a1e"}),
        own("raven", {"#efc8a8": "#c08a64", (tag("hair", "brows") & hexes("#c8203a"), "#c8203a"): "#1c1a22",
                      "#ece6da #e8e0d0": "#3a383e", "#1e2a4a": "#3a0e14", "#6ff0ff": "#ff5a3a",
                      "#e8ffff": "#ffe0d8"}),
        own("jade", {"#efc8a8": "#e8c0a0", (tag("hair", "brows") & hexes("#c8203a"), "#c8203a"): "#1e8a5a",
                     (tag("sash"), "#c8203a"): "#d4aa40", "#1e2a4a": "#202a24", "#6ff0ff": "#7dffb0",
                     "#e8ffff": "#e8fff0"}),
    ],
    "brawler": [
        own("blue corner", {"#8a2424": "#1e3a8a"}),
        own("pit fighter", {"#3a2419 #2d1c14 #190f0b": "#dcae8a", "#8a2424": "#1e1c20", "#e6dcc8": "#a8987a",
                            "#d39b2a": ("#a9adb3", "metal"), "#15100c": "#8a3a1a"}),
        own("harbour bruiser", {"#3a2419 #2d1c14 #190f0b": "#9a6440", "#8a2424": "#2e5a3a", "#d39b2a": "#6b4426",
                                "#15100c": "#3a2a1e"}),
    ],
    "cleric": [
        own("crimson stole", {"#3c5a8a": "#8a1a24"}),
        own("grey order", {"#a06a45 #7d5336 #452e1e": "#e6c0a0", "#1e1612": "#7a5a34", "#e6dfcc": "#8e8c88",
                           "#3c5a8a": "#26262c", "#d4a72c #c49a3a": ("#c0c4ca", "metal")}),
        own("desert order", {"#a06a45 #7d5336 #452e1e": "#5a3a26", "#e6dfcc": "#d8c49a", "#3c5a8a": "#1e6a6a"}),
    ],
    "druid": [
        own("autumn", {"#3f6b3a": "#7a4a22", "#5a7430": "#a0601e", "#6f9a3a": "#c08a2a", "#b6f58a": "#ffa060",
                       "#a8452f": "#7a1e18"}),
        own("winter", {"#3f6b3a": "#4a5a62", "#5a7430 #6f9a3a": "#9ab0b4", "#b6f58a": "#bfe8ff",
                       "#2e1d12": "#d8d4cc", "#b47c55 #8c6142 #4d3524": "#eac4a8", "#5b4128 #7a5532": "#5a5450"}),
        own("moonlit grove", {"#3f6b3a": "#283a5a", "#5a7430 #6f9a3a": "#7a9a88", "#b6f58a": "#c8a8ff",
                              "#b47c55 #8c6142 #4d3524": "#6a4228", "#2e1d12": "#141016"}),
    ],
    "duelist": [
        own("green and gold", {"#8a1e2e": "#a07a24", "#2f3e6a": "#1e5a3a"}),
        own("black and silver", {"#8a1e2e": "#2a2a30", "#2f3e6a": "#1a1a1e", "#c49a3a": ("#c3c7cf", "metal"),
                                 "#b07c55 #896142 #4b3524": "#eac2a2", "#20150f": "#c8a060"}),
        own("masquerade", {"#8a1e2e": "#6a2a8a", "#2f3e6a": "#9a4a1e", "#b07c55 #896142 #4b3524": "#5a3a26",
                           "#20150f": "#141010"}),
    ],
    "dwarf": [
        own("black beard", {"#a2471c": "#1c1816", "#8e9298 #5d6166": ("#5a5c62", "metal"),
                            "#c49a3a": ("#a0682a", "metal")}),
        own("grey elder", {"#a2471c": "#dcd8d0", "#4a3a2c": "#2a3a5a", "#d8a27e #a87e62 #5c4536": "#e8a888"}),
        own("copper hold", {"#8e9298 #5d6166": ("#b07a4a", "metal"), "#a2471c": "#5a3a22", "#4a3a2c": "#2e4a2e",
                            "#d8a27e #a87e62 #5c4536": "#8a5a3a"}),
    ],
    "dwarf_hammer": [
        own("fire runes", {"#62e0ff": "#ff8a3a", "#3a2a1e": "#a2471c", "#4a3a2c": "#5a2a20"}),
        own("deepstone", {"#62e0ff": "#7aff8a", "#8e9298 #7a7e86 #5d6166": ("#5a5e60", "metal"),
                          "#3a2a1e": "#8a8680", "#4a3a2c": "#2e3a2e", "#c98d6a #9d6e53 #563d2e": "#7a4a30"}),
        own("frost-beard", {"#62e0ff": "#b48aff", "#3a2a1e": "#e0dcd4", "#4a3a2c": "#2a3a5a",
                            "#c98d6a #9d6e53 #563d2e": "#eab898"}),
    ],
    "friar": [
        own("grey friar", {"#6a4a2e": "#6e6c68"}),
        own("white friar", {"#6a4a2e": "#e0dcd0", "#c8b48a": "#3a2a1a", "#d9a47e #a98062 #5d4636": "#6a4428"}),
        own("black friar", {"#6a4a2e": "#24222a", "#c8b48a": "#e8e2d4", "#d9a47e #a98062 #5d4636": "#c08a60"}),
    ],
    "halfling": [
        own("harvest", {"#5b7a3a": "#a8401e", "#7a5a38": "#5a4a30", "#5a3a1e": "#a2581e"}),
        own("sunday best", {"#5b7a3a": "#2a4a7a", "#7a5a38": "#3a3a3e", "#5a3a1e": "#1e1612",
                            "#e6b48e #b38c6f #624d3d": "#8a5a3a"}),
        own("yellow waistcoat", {"#5b7a3a": "#c8a030", "#7a5a38": "#4a5a3a", "#5a3a1e": "#b08a4a"}),
    ],
    "monk": [
        own("saffron", {"#3f5068": "#d87a1a", "#2c2f34": "#7a2a1a"}),
        own("white crane", {"#3f5068": "#e8e4da", "#2c2f34": "#4a4a50", "#b98560 #90684b #4f3929": "#e8c4a4",
                            "#1a1512": "#9a9890"}),
        own("red lotus", {"#3f5068": "#8a1a1e", "#2c2f34": "#1a1a1e", "#b98560 #90684b #4f3929": "#5a3a24",
                          "#d9d0bd": "#d8b880"}),
    ],
    "necromancer": [
        own("amethyst cult", {"#2c2433 #1d1a22": "#3a1a52", "#7dff9a": "#c87aff"}),
        own("blood magus", {"#2c2433 #1d1a22": "#5a0e14", "#7dff9a": "#ff4a4a", "#e8e4e0": "#16141a",
                            "#cfc3b8 #a19890 #59544f": "#8a6656"}),
        own("frost tomb", {"#2c2433 #1d1a22": "#2a3a4e", "#7dff9a": "#8ae0ff", "#cfc3b8 #a19890 #59544f": "#d8dce4"}),
    ],
    "ninja": [
        own("snow", {**SNOW_BASE, "#1c1e26 #14141a": "#8a929c", "#2a2e3a": "#a8b0ba",
                     "#4a4e5c": "#c8ced6"},
            camo(tag("shirt", "sleeve", "trousers", "hood*"), [None, "#6e7884", "#f4f6f8"], scale=1.6, seed=2,
                 weights=[0.45, 0.3, 0.25])),
        own("crimson", {"#2a2e3a": "#3e1418", "#1c1e26": "#2a0e10", "#4a4e5c": "#5a2028"}),
        own("moss", {"#2a2e3a": "#26321f", "#1c1e26": "#1a2418", "#4a4e5c": "#3e4a36",
                     "#d9b090 #5d4b3e": "#9a6a48"}),
    ],
    "nun_cleric": [
        own("grey sister", {"#1c1c22": "#6a6a70"}),
        own("white sister", {"#1c1c22": "#e8e4da", "#ece8de": "#3a5a8a", "#e8c2a4 #b59780 #645346": "#6a4430"}),
        own("brown sister", {"#1c1c22": "#5a3e2a", "#e8c2a4 #b59780 #645346": "#c89870"}),
    ],
    "paladin": [
        # a herald's tabard quartered azure and argent under the gilt cross (paladin()'s "royal" branch)
        own("royal", {},
            quarters(TABARD, ["#2a3c86", "#ece4d0"], sharp=0.95),
            hem(TABARD, "#c9a227", width=0.45, mat="metal", sharp=0.95),
            hem(SHIELD, "#c9a227", width=0.6, mat="metal", sharp=0.95), to(SHIELD, "#2a3c86")),
        own("black order", {"#f0ead8 #e9e2d0": "#1e1c20", "#9a2121": "#ece8dc",
                            "#6b4330 #533425 #2e1d14": "#e0b898", "#141010": "#5a3a22"}),
        own("hospitaller", {"#f0ead8 #e9e2d0": "#8a1a1e", "#9a2121": "#ece8dc",
                            "#6b4330 #533425 #2e1d14": "#b07a50", "#b8bcc2 #9ca0a5": ("#8a8e94", "metal")}),
    ],
    "pirate": [
        own("navy coat", {"#6e1f22": "#1e2a4a", "#c68e5f #9a6f4a #553d29": "#e8b898", "#3a2316": "#b08a4a",
                          "#2f4f6a": "#8a1a1e"}),
        own("green buccaneer", {"#6e1f22": "#2a4a2e", "#2f4f6a": "#8a1a1e", "#c68e5f #9a6f4a #553d29": "#4a2e1e",
                                "#3a2316": "#121010"}),
        own("black coat", {"#6e1f22": "#1e1c1e", "#2f4f6a": "#5a2a6a", "#3a2316": "#8a3a1a",
                           "#d4a72c": ("#c0c4ca", "metal")}),
    ],
    "prophet": [
        own("ash", {"#c8bca0": "#6a6660", "#b07a56 #4b3425": "#dab090"}),
        own("saffron", {"#c8bca0": "#b0661e"}),
        own("indigo", {"#c8bca0": "#2e3a5e", "#b07a56 #4b3425": "#5a3624", "#6b5a48": "#4a4038"}),
    ],
    "shrine_maiden": [
        own("scarlet hakama", {"#2e3756 #4a5268": "#a0141e"}),
        own("plum", {"#2e3756 #4a5268": "#5a2a5a", "#5e6a4a": "#8a6a2a"}),
        own("moss", {"#2e3756 #4a5268": "#3e5a3a", "#f0d2bc #bba493 #675a51": "#c89a74", "#14101a": "#4a2e1e"}),
    ],
    "thief": [
        own("burgundy", {"#1f4a4d": "#5a1a24"}),
        own("forest", {"#1f4a4d": "#2e4a24", "#2b2f36 #24272c": "#4a3524", "#d9a982 #5d4938": "#6a4430"}),
        own("city grey", {"#1f4a4d": "#4a4a4e", "#2b2f36 #24272c": "#1e1e22", "#d9a982 #5d4938": "#c09068"}),
    ],
    "witch": [
        own("swamp", {"#2c2430 #1e1a22": "#2a3a2a", "#463a3a": "#3a3a2a", "#d8d4cc": "#1a1a1e"}),
        own("hedge witch", {"#2c2430 #1e1a22": "#4a3a2a", "#463a3a": "#6a2a1e", "#d8d4cc": "#a04a1e",
                            "#b9b49a #908c78 #4f4d42": "#e0b090"}),
        own("midnight", {"#2c2430 #1e1a22": "#1a2040", "#463a3a": "#2a2a3e", "#b9b49a #908c78 #4f4d42": "#e8d8d0"}),
    ],
    "wizard": [
        own("blue", {"#5b2c86 #4c2474 #3b1c5e": "#2a3c8a", "#d4a72c": ("#c0c4ca", "metal"),
                     "#5a3823 #27180f": "#e8c0a0"}),
        own("red", {"#5b2c86 #4c2474 #3b1c5e": "#8a1e1e", "#62e0ff": "#ff8a3a", "#5a3823 #27180f": "#b07a50"}),
        own("grey", {"#5b2c86 #4c2474 #3b1c5e": "#6a6a6e", "#d4a72c": ("#c0c4ca", "metal"), "#62e0ff": "#e8f4ff"}),
    ],
    "human_demon": [
        own("crimson", {"#3f7f7a #326662": "#7a1e2a", "#3a3440": "#1e1c20"}),
        own("ashen", {"#e9b3a2 #b0505a #612c32": "#b0a8ac", "#3f7f7a #326662": "#3a3a3e", "#3a1e2a": "#e0dcd8",
                      "#9a2a3a": "#3a3a40"}),
        own("violet", {"#e9b3a2 #b0505a #612c32": "#8a5048", "#3f7f7a #326662": "#4a2a6a", "#9a2a3a": "#6a2a8a",
                       "#3a3440": "#2a2430"}),
    ],
    # neanderthals: skin (with lips and mouth corners), hair, fur, hides, and the body paint (ochre, charcoal, clay)
    "neanderthal_m": [
        own("tundra", {"#b47e5c #8c5a46 #4d3227": "#e0b090", "#4a2e1c": "#8a3e1c", "#6c5440": "#aca69c",
                       "#8a6644": "#a8906a", "#5c4129": "#6e5c48", "#a3402a": "#2a2624"}),
        own("riverbank", {"#b47e5c #8c5a46 #4d3227": "#6a4430", "#4a2e1c": "#16110e", "#6c5440": "#3e2e22",
                          "#8a6644": "#6e5236", "#5c4129": "#3a2c20", "#a3402a": "#ddd6c6"}),
        own("steppe", {"#b47e5c #8c5a46 #4d3227": "#a8785a", "#4a2e1c": "#2e2018", "#6c5440": "#a07a48",
                       "#8a6644": "#8a5034", "#5c4129": "#4a3a2a", "#a3402a": "#b8863a"}),
    ],
    "neanderthal_f": [
        own("birch", {"#c4906a #ad7860 #5f4235": "#e2b898", "#2e1e14": "#7a3418", "#8a7458": "#c2baa8",
                      "#9c7650": "#c0a47c", "#5e442c": "#7a6450", "#b04a2e": "#2a2624"}),
        own("deep forest", {"#c4906a #ad7860 #5f4235": "#6e4630", "#2e1e14": "#141010", "#8a7458": "#4a3828",
                            "#9c7650": "#6e5034", "#5e442c": "#3a2a1e", "#b04a2e": "#e0d8c8"}),
        own("red cliff", {"#c4906a #ad7860 #5f4235": "#a87050", "#2e1e14": "#3a2416", "#8a7458": "#9a5a32",
                          "#9c7650": "#8a5a3a", "#5e442c": "#4e3426", "#b04a2e": "#b8863a"}),
    ],
}

OVERRIDES = {  # per model, run last (only for scheme names the model still has)
    # winter: the woad laid on in barbarian()'s layout branch, and woad rings tattooed round the arms
    "barbarian": {"winter": force(to(tag("warpaint"), "#2a4c8c", mat="matte"))
                  + [stripes(tag("arm") & ~tag("hand") & mats("skin"), [None, None, "#2a4c8c"], width=0.35,
                             axis="z", frame="model", sharp=0.95)]},
}
