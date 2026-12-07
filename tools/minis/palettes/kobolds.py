"""The kobold warren (kobolds.py and the older horde/variant kobolds, anything named kobold_): greenbrood, ashclaw,
hoardwatch.

Original paint: rust-orange to ochre scales (skin, plus matte shades of the same hue for the throat, belly and
shadows), the odd blue or green horde kobold, canvas and rag (#6e6048, #7a6a4c), rope (#a8915e), brown leathers
(#5a3a24, #3a271a, #6b4426, #3f2a1a), dark iron (#58544e, #3a3834, #7a746a), brass (#a07a3a), wood (#6a4a2e,
#4a3320), ivory teeth and horn, amber eyes, candle flames (#ffc860), a dark mine-floor base with ore nuggets.

Parts split by tag: the tail and limbs take the brood's banding (a stripes pattern) apart from the rest of the
scales; the clothes (dress, uniform: shirt, trousers) and the helmets (cap & metal) take each warren's livery; the
vehicles' plank hulls (body_box, planks) are painted apart from the iron running gear; the riding drake is a beast
of its own.
"""
from schemes import (Scheme, Match, hexes, mats, base, figure, hsv, to, ramp, exact, keep, tag, sat, lum,
                     stripes, camo, hem, halves, darker)

MEMBERS = dict(prefixes=("kobold_",))

SKINS = ("#a85a32", "#9c6a36", "#a24e2e", "#a8703e", "#8e6634", "#a65c38", "#9a7438",  # the warren
         "#c4622d", "#4a6a9a", "#5a7a9a", "#6a8a3a")                                    # the horde kobolds
CANVAS, RAG, ROPE, RAG2 = "#6e6048", "#7a6a4c", "#a8915e", "#7a6a4a"
LEATHER, LEATHER_DK, LEATHER2, LEATHER3 = "#5a3a24", "#3a271a", "#6b4426", "#3f2a1a"
IRON, IRON_DK, IRON_LT, CLAW = "#58544e", "#3a3834", "#7a746a", "#2a221c"
BRASS, WOOD, WOOD_DK = "#a07a3a", "#6a4a2e", "#4a3320"
EYE, EYE2, PUPIL = "#d8a030", "#e8b030", "#1a1008"
TEETH, TEETH2, HORN, WAX = "#e6dcc0", "#e8dcc0", "#d8ccb0", "#e4dcc0"
FLAME = "#ffc860"
ORE = "#c8902a"


def _skin_hs():
    import colorsys
    out = []
    for h in SKINS:
        r, g, b = (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
        hh, s, v = colorsys.rgb_to_hsv(r, g, b)
        out.append((hh * 360, s))
    return out


_SK = _skin_hs()


def _scaly(p):
    """The scale colours: the skin paint itself, or a matte shade of it (throat, belly, the dark under the jaw)."""
    if p.orig_mat == "skin":
        return True
    if p.where == "base" or p.orig_mat != "matte":
        return False
    h, s, v = p.hsv
    return any(abs(h - h0) <= 5 and abs(s - s0) <= 0.14 for h0, s0 in _SK)


NOT_SCALES = ("#6a4a30", "#8a3a24", "#4a3020", "#1a1008", "#3e4e28", "#4a5a2e", "#4e2e22", "#7a4a2a", "#5a341e",
              "#6e2e1e")  # aprons, coats, hoods and ghillie rags that happen to sit near some kobold's scale hue
scales = Match(_scaly) & ~hexes(CANVAS, RAG, ROPE, RAG2, *NOT_SCALES)
cloth = figure & hexes(CANVAS, RAG, RAG2, "#6a6460", "#55514a", "#494640", "#6a6058", "#3e3428", "#5e4a38")
leathers = figure & (mats("leather") | hexes(LEATHER, LEATHER_DK, LEATHER2, LEATHER3))
irons = figure & hexes(IRON, IRON_DK, IRON_LT)
woods = figure & hexes(WOOD, WOOD_DK, "#4e3622", "#3a2c20")  # stocks, hafts, and the planking of the vehicles

helmets = tag("cap") & mats("metal") & ~tag("kb_head")
clothes = ((tag("dress", "uniform", "shirt", "trousers") & figure & ~scales & ~mats("metal", "glow", "gloss"))
           | (figure & hexes("#6a4a30")))  # the horde kobolds' aprons
limbs = tag("tail", "leg", "arm") & scales & ~tag("hand", "claw")
hulls = tag("body_box", "planks") & ~mats("metal")
drake = tag("cave_drake") & ~hexes("#2a221c", "#ece4cf")
rope = hexes(ROPE)
ground = base & ~hexes("#2a2724", ORE) & ~mats("glow")

SCHEMES = [
    # the Greenbrood, hatched from a green dragon's clutch: emerald scales banded dark across tail and limbs, moss-dyed
    # canvas, bronze for iron, leaf-camouflaged hulls, a mossy mine floor
    Scheme("greenbrood",
           stripes(limbs, [None, None, darker(0.5)], width=0.45, axis="z", frame="model", sharp=0.9),
           camo(hulls, ["#4a5a2a", "#2e3a1c", "#6a5a34"], scale=2.4, seed=11, weights=(0.45, 0.3, 0.25)),
           exact({EYE: "#f0e040", EYE2: "#f0e040"}),
           ramp(scales & ~drake, "#0e2e18", "#7ac46a", mat="skin", lo=0.15, hi=0.65),
           ramp(drake, "#1a2a1a", "#6a8a5a", mat="satin", lo=0.15, hi=0.6),
           ramp(clothes | cloth, "#262e18", "#7a8a4a"),
           ramp(irons | helmets, "#4a3412", "#c8943a", mat="metal"),
           hsv(rope, h=70, ds=0.6),
           ramp(ground & lum(0.2, 1), "#2a3220", "#6a7a4a"),
           ),
    # the Ashclaw, out of the deep forges: soot-black scales banded with ember orange, glowing eyes, scorched rags
    # and leathers, charred hulls hemmed in ember, the ore glowing in a cinder floor
    Scheme("ashclaw",
           stripes(limbs, [None, None, "#c8501a"], width=0.4, axis="z", frame="model", sharp=0.9),
           hem(hulls, "#d8581a", width=1.0, sharp=0.95),
           exact({EYE: ("#ff8a1a", "glow"), EYE2: ("#ff8a1a", "glow"), PUPIL: "#2a0800",
                  ORE: ("#ff7a24", "glow")}),
           ramp(scales & ~drake, "#100e10", "#4e4644", mat="skin", lo=0.15, hi=0.65),
           ramp(drake, "#120e0e", "#5a3a2a", mat="satin", lo=0.15, hi=0.6),
           ramp(clothes | cloth, "#2a2624", "#7a7068"),
           ramp(leathers, "#100e0e", "#3a2a24"),
           ramp(hulls | woods, "#0e0c0c", "#3a302a"),
           hsv(rope, ds=0.3, dv=0.6),
           ramp(ground & lum(0.2, 1), "#1c1a1a", "#56504c"),
           ),
    # the Hoardwatch in the dragon's parade livery: cobalt scales, crimson coats hemmed in gold braid, brass helmets
    # and fittings, gold-braid rope, black-lacquered stocks, crimson hulls with a gold skirt
    Scheme("hoardwatch",
           hem(tag("shirt", "uniform") & clothes, "#d8b048", width=0.5, mat="metal", sharp=0.95),
           hem(hulls, "#d8b048", width=1.0, mat="metal", sharp=0.95),
           exact({EYE: "#f0d890", EYE2: "#f0d890", ROPE: ("#d8b048", "metal"), BRASS: ("#e0bc58", "metal")}),
           ramp(scales & ~drake, "#12204a", "#7aa2e6", mat="skin", lo=0.15, hi=0.65),
           ramp(drake, "#101830", "#4a6a9a", mat="satin", lo=0.15, hi=0.6),
           ramp(clothes | cloth, "#3a0a0e", "#b02a28"),
           ramp(hulls, "#3a0a0e", "#9a2024", mat="gloss"),
           ramp(helmets, "#7a5a24", "#f0cc68", mat="metal"),
           ramp(leathers, "#0e0a0a", "#2e2424", mat="gloss"),
           ramp(woods, "#0e0a0a", "#2e2424", lo=0.1, hi=0.45, mat="gloss"),
           ),
]

# the ghillie rags and bundled grass that the scale/cloth rules don't reach
_GHILLIE = figure & hexes("#575040", "#3e3a30", "#4e463a", "#6a5e48", "#3e4e28", "#4a5a2e", "#4a4a34", "#56662f",
                          "#5e5444", "#6e6458")

OVERRIDES = {
    "kobold_ghillie": {
        "greenbrood": [camo(_GHILLIE, ["#2a3a1a", "#4a5a2a", "#6a6a3a"], scale=1.0, seed=5)],
        "ashclaw": [camo(_GHILLIE, ["#141212", "#2e2a28", "#4a4440"], scale=1.0, seed=5)],
        "hoardwatch": [ramp(_GHILLIE, "#1e0a0a", "#6a3424", lo=0.15, hi=0.5)],
    },
}
