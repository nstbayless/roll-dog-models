"""The constructs category (armour statue, flying book, jack-o'-lantern, magic rifle and sword, mannequin,
marionette, mimic, scarecrow).

Each model has its own three schemes (MODEL_SCHEMES, built with own() from adventurers.py): the statue in other
metals, the book in other bindings, the pumpkin as other squash, the enchanted arms in other enchantments, the
mannequin and the mimic in other woods. The shared SCHEMES below (gilded, haunted, verdigris) are only a fallback
for models added later.

Original paint: polished steel, dark wood and leather, painted lacquer, sackcloth, pale-blue and violet glows,
dark stone or dirt bases.

- gilded: out of a dragon's hoard. Gold leaf over the steel (the armour statue parcel-gilt in bands of gold and
  bright steel), crimson and royal-blue velvet, ivory, gold light, marble; the scarecrow dressed for the harvest
  fair in wine and a gold-and-crimson patchwork waistcoat; a golden pumpkin.
- haunted: the colour drained to ghost blue-grey, steel gone dark, sickly ghost-light, a black floor; the scarecrow
  in grave-grey rags with a bleached sack face.
- verdigris: left in the damp for centuries. Copper-green steel, bronze trim, moss-stained cloth, moss underfoot;
  the scarecrow in lichen and moss patchwork.
The scarecrow's coat, trousers and waistcoat always change together, so the figure never reads as a body floating
inside an unchanged coat.
"""
from schemes import to, hexes, tag, exact, stripes, checks, mats, figure
from palettes._folk import scheme, force
from palettes.adventurers import own

MEMBERS = dict(categories=("constructs",))

SCHEMES = [
    scheme("gilded",
           steel_=("#7a5a1e", "#f2d488", "metal", 0.15, 0.8),
           warm_=("#3a0812", "#b02a3c", None, 0.12, 0.6),
           cool_=("#0e1a4a", "#5a7ad0", None, 0.12, 0.6),
           drab_="keep",
           dark_=("#1a0a10", "#3a1420"),
           pale_=("#eee2c2", "#fbf3dc"),
           glow_={"h": 44, "s": 0.6},
           ground_=("#6e6a66", "#dcd8d2", None, 0.1, 0.55)),
    scheme("haunted",
           warm_=("#1c2028", "#8a96a8", None, 0.12, 0.6),
           cool_=("#1c2028", "#8a96a8", None, 0.12, 0.6),
           drab_={"ds": 0.3, "dv": 0.7},
           pale_=("#b4c4be", "#cad8d2"),
           brown_={"ds": 0.3, "dv": 0.65},
           steel_=("#2a3030", "#5e6a68", "metal"),
           gold_=("#4a4a38", "#7e7c60", "metal"),
           glow_={"h": 150, "s": 0.5},
           ground_=("#121614", "#3a4240", None, 0.1, 0.55)),
    scheme("verdigris",
           steel_=("#244a40", "#8ccab0", "satin", 0.15, 0.8),
           gold_=("#5a3e1e", "#b0844a", "metal"),
           warm_=("#2a3018", "#8a9a52", None, 0.12, 0.6),
           cool_=("#2a3018", "#8a9a52", None, 0.12, 0.6),
           drab_={"ds": 0.8, "dv": 0.8},
           dark_=("#141a12", "#2e3a26"),
           brown_={"ds": 0.8, "dv": 0.8},
           glow_={"h": 168},
           ground_={"h": 98, "ds": 1.5}),
]

# the scarecrow: coat, coat shadow, trousers, waistcoat and its shadow, hat, sack face
SC_COAT, SC_COAT_DK, SC_TROUSERS, SC_VEST, SC_VEST_DK, SC_SACK = (
    "#3a362c", "#2e2a24", "#4a4a3a", "#7a2e24", "#4a1a16", "#b89a64")
vest = hexes(SC_VEST, SC_VEST_DK) & ~tag("sleeve")

def enchant(name, glow, steel, gold=None):
    """The magic rifle and sword: another enchantment (glow) and another enamel on the steel furniture."""
    spec = {"#7ad0ff #8af0ff #5ad8ff": glow, "#1e2a5a": steel}
    if gold:
        spec["#d4a72c"] = (gold, "metal")
    return own(name, spec)


MODEL_SCHEMES = {
    "armour_statue": [
        own("parcel-gilt", {"#a8acb4 #9ca0a8": ("#c8a24a", "metal"), "#8a1e24": "#1e3a7a"},
            stripes(hexes("#a8acb4") & mats("metal"), [None, None, "#d4d8de"], width=0.8, axis="z",
                    frame="model", sharp=0.95, mat="metal")),
        own("blackened", {"#a8acb4 #9ca0a8": ("#3e4046", "metal"), "#8a1e24": "#d8d2c4"}),
        own("bronze", {"#a8acb4 #9ca0a8": ("#9a7040", "metal"), "#8a1e24": "#2e4a2e"}),
    ],
    "flying_book": [
        own("green grimoire", {"#6a1a24 #3e0e16": "#1e4a2e", "#9a7aff": "#7aff9a", "#e8dcff": "#dcffe4"}),
        own("blue tome", {"#6a1a24 #3e0e16": "#1e2a5a", "#9a7aff": "#7ad0ff", "#e8dcff": "#dcf4ff",
                          "#d4a72c #c8a030": ("#c8ccd2", "metal")}),
        own("black book", {"#6a1a24 #3e0e16": "#1a1618", "#9a7aff": "#ff5a3a", "#e8dcff": "#ffe0d0"}),
    ],
    "jack_lantern": [
        own("white pumpkin", {"#d8701c #a8500e": "#e8e0cc", "#fff0a0": "#a0ffb0", "#2a2630 #1a1820": "#1e2a1e"}),
        own("blue hubbard", {"#d8701c #a8500e": "#7a8a8e", "#fff0a0": "#8af0ff", "#2a2630 #1a1820": "#2a1a30"}),
        own("green gourd", {"#d8701c #a8500e": "#5a7a2a", "#fff0a0": "#ffb070", "#2a2630 #1a1820": "#3a1e1e",
                            "#4a5a24 #3e5a24": "#6a4a24"}),
    ],
    "magic_rifle": [enchant("ember", "#ff7a3a", "#4a0e0e"), enchant("verdant", "#7aff8a", "#0e3a1e"),
                    enchant("void", "#c07aff", "#1a0e2a", gold="#c8ccd2")],
    "magic_sword": [enchant("ember", "#ff7a3a", "#4a0e0e"), enchant("verdant", "#7aff8a", "#0e3a1e"),
                    enchant("void", "#c07aff", "#1a0e2a", gold="#c8ccd2")],
    "mannequin": [
        own("ebony", {"#c08c56 #7e5434 #5e3a22": "#4a3226", "#2e2e30": ("#b08a3a", "metal")}),
        own("birch", {"#c08c56 #7e5434 #5e3a22": "#e0d0b0", "#2e2e30": ("#a8acb4", "metal")}),
        own("red lacquer", {"#c08c56 #7e5434 #5e3a22": ("#8a1e1e", "gloss")}),
    ],
    "marionette": [
        own("harlequin blue", {"#5a1a2a #3a0e1a": "#1e3a7a"}),
        own("jester green", {"#5a1a2a #3a0e1a": "#1e5a2e", "#2a2a3a": "#5a1a2a"}),
        own("mourning black", {"#5a1a2a #3a0e1a": "#1a1618", "#d8b48a #a8784a": "#f0e0d4"}),
    ],
    "mimic": [
        own("ebony chest", {"#6e4626 #8a5c34": "#24181a", "#4a4c50": ("#b08a3a", "metal")}),
        own("sea chest", {"#6e4626 #8a5c34": "#5a6a6e", "#4a4c50": ("#7a4a2a", "metal"), "#6a4650 #3e2830": "#5a6a7a"}),
        own("red lacquer", {"#6e4626 #8a5c34": ("#8a1e1e", "gloss"), "#4a4c50": ("#c8a040", "metal"),
                            "#6a4650 #3e2830": "#4a3a5a"}),
    ],
    "scarecrow": [
        # dressed for the harvest fair: a wine coat and a gold-and-crimson patchwork waistcoat
        own("harvest fair", {SC_COAT: "#4a1424", SC_COAT_DK: "#2e0c16", SC_TROUSERS: "#2a2a3a",
                             SC_VEST: "#8a1424", SC_VEST_DK: "#5a0c18"},
            checks(vest, ["#c8962a", "#8a1424"], size=0.9, sharp=0.95)),
        own("denim and gingham", {SC_COAT: "#2a3a5a", SC_COAT_DK: "#1e2a44", SC_TROUSERS: "#5a6a8a",
                                  SC_VEST: "#c8c4b8", SC_VEST_DK: "#8a8a86"},
            checks(vest, ["#e8e4da", "#3a5a9a"], size=0.7, sharp=0.95)),
        own("grave rags", {SC_COAT: "#22262c", SC_COAT_DK: "#16191e", SC_TROUSERS: "#3a4048",
                           SC_VEST: "#5a6470", SC_VEST_DK: "#3a424c", SC_SACK: "#c8ccc4"}),
    ],
}
