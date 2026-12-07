"""The constructs category (armour statue, flying book, jack-o'-lantern, magic rifle and sword, mannequin,
marionette, mimic, scarecrow): gilded, haunted, verdigris.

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
OVERRIDES = {  # per model, appended to that scheme's rules (so they win); patterns before force()
    "scarecrow": {
        "gilded": [checks(vest, ["#c8962a", "#8a1424"], size=0.9, sharp=0.95)]
        + [exact({SC_COAT: "#4a1424", SC_COAT_DK: "#2e0c16", SC_TROUSERS: "#2a2a3a",
                  SC_VEST: "#8a1424", SC_VEST_DK: "#5a0c18"})],
        "haunted": [exact({SC_COAT: "#22262c", SC_COAT_DK: "#16191e", SC_TROUSERS: "#3a4048",
                           SC_VEST: "#5a6470", SC_VEST_DK: "#3a424c", SC_SACK: "#c8ccc4"})],
        "verdigris": [checks(vest, ["#5a6a2a", "#8a7a3a", "#3a4a2a"], size=0.9, sharp=0.95)]
        + [exact({SC_COAT: "#2e3a22", SC_COAT_DK: "#1e2816", SC_TROUSERS: "#4a5034",
                  SC_VEST: "#5a6a2a", SC_VEST_DK: "#3a4a1a"})]},
    # parcel-gilt: bands of bright steel across the gold plate
    "armour_statue": {"gilded": [stripes(hexes("#a8acb4") & mats("metal"), [None, None, "#d4d8de"], width=0.8,
                                         axis="z", frame="model", sharp=0.95, mat="metal")]},
    "mannequin": {"gilded": force(to(hexes("#c08c56"), "#d8ac4c", mat="metal"),  # gold-leafed limbs
                                  to(hexes("#7e5434"), "#8a6a2a", mat="metal")),
                  "verdigris": force(to(hexes("#c08c56"), "#7e8a68"))},  # weathered, lichened wood
    "jack_lantern": {"gilded": force(to(hexes("#d8701c"), "#e2b84a", mat="metal"),  # a golden pumpkin
                                     to(hexes("#a8500e"), "#9a7426", mat="metal"))},
}
