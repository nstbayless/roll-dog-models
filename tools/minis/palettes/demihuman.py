"""Demihumans (the "demihuman" category: ogre, minotaur, wolfman, lizardfolk, crowfolk, fish_person, ant_person,
cyclops, centaur, the mushroom folk and the gnomes; the goblins have their own module).

Every model has its own three schemes (MODEL_SCHEMES), named for what they are: other breeds, coats, species or
outfits of that creature. A horse-bodied centaur is a bay, a dapple grey or a palomino; a wolfman a timber, black
or arctic wolf; each mushroom another real fungus. Human skin varies between schemes. Bases: dark rim #2a2724,
earthy tops and grass tufts, which `soil()` can turn to sand, snow, bog, moor, rock, ash or autumn.
"""
from schemes import Scheme, hexes, mats, base, figure, tag, ramp, exact, keep, to, stripes, camo, hem

GOBLINS = ("goblin", "goblin_archer", "goblin_bazooka", "goblin_crossbow", "goblin_rifle", "goblin_sneak")
MEMBERS = dict(categories=("demihuman",), exclude=GOBLINS)

RIM = "#2a2724"
TUFTS = ("#5a7a33", "#5d7a33", "#4d5a33", "#3e5a3a")  # the grass tufts on the bases
_tufts = base & hexes(*TUFTS)
_ground = base & ~hexes(RIM, *TUFTS) & ~mats("glow", "metal")
SOILS = {  # (ground dark, ground light, tufts)
    "sand": ("#8a7048", "#e6d29c", "#a89a52"),
    "snow": ("#a2aebc", "#f4f6f9", "#dde3ea"),
    "bog": ("#1a1e14", "#4e4c30", "#3e5a2a"),
    "moor": ("#3a3024", "#7a6648", "#7a4a72"),
    "rock": ("#3e3e40", "#9a9894", "#5a6a3a"),
    "ash": ("#1c1a1a", "#5e5854", "#3a3432"),
    "autumn": ("#3a2a1a", "#806040", "#c8641e"),
    "shore": ("#9a8a64", "#e2d6b0", "#2e5a3a"),
}


def soil(kind):
    """Rules repainting a base's ground and grass tufts (the rim is left)."""
    d, l_, t = SOILS[kind]
    return [ramp(_ground, d, l_, lo=0.2, hi=0.6), to(_tufts, t)]


def S(name, *rules, ground=None):
    """A scheme: patterns first (they skip paint frozen by exact()), then the rules, then the soil."""
    return Scheme(name, keep(hexes(RIM)), *rules, *(soil(ground) if ground else []))


fig = lambda *hs: hexes(*hs) & figure  # noqa: E731

# ---------------------------------------------------------------- the big folk
OGRE_SKIN, OGRE_HAIR = fig("#a88a6a", "#836c53", "#483b2e"), tag("hair", "brows")
OGRE_CLOTH = fig("#5a4630")  # the loincloth (the club is #4a3320)
CYC_SKIN, CYC_FUR, CYC_SKIRT = fig("#6f86a4", "#576980", "#303a46"), fig("#2e2622"), fig("#7a5a36")
MINO_FUR = ("#5a3a26", "#3f291b")
WOLF_FUR, WOLF_PANTS = ("#4d4038", "#7d6e60"), fig("#3a3d4a")

# ---------------------------------------------------------------- the beast folk
LIZ, LIZ_BELLY, LIZ_CREST = fig("#4f7a4a"), fig("#b8b07a"), fig("#c04a2a")
CROW = "#16161c"
FISH = fig("#5f8a8e", "#7a9ea1", "#9ab0b6")
FISH_FIN, FISH_SKIN, FISH_PANTS = fig("#d0743a", "#a65d2e"), figure & mats("skin"), fig("#c43a4a")
ANT = fig("#4a1e14", "#6e3020") & ~tag("shield")
ANT_SHELL = fig("#4a1e14", "#6e3020") & tag("shield")
HORSE, HOOF = fig("#8a4e2a"), fig("#2a2420")
MANE = fig("#2a1a12") & ~tag("hair", "beard", "brows")
RIDER_HAIR = fig("#2a1a12") & tag("hair", "beard", "brows")
RIDER_SKIN = fig("#c99a72", "#9d7859", "#564231")
RIDER_VEST = fig("#5a4632")


def skin(m, dark, light):
    """Human skin: the model's skin paints ramped between two tones, keeping their spread."""
    return ramp(m, dark, light, lo=0.2, hi=0.75)


# ---------------------------------------------------------------- the mushrooms
SPOTS = tag("spots")
MF_CAP, MF_SPOT, MF_STEM, MF_GILL = fig("#b23a28"), fig("#f4efe2"), fig("#e8dcc2"), fig("#c9b08a")
MS_CAP, MS_STEM, MS_GILL = fig("#b8281e"), fig("#ece4d0", "#e6dfcc", "#d4cdbb"), fig("#e2d6bc")
MR_CAP, MR_STEM, MR_PORE = fig("#6e4024"), fig("#dccba4", "#c6b794"), fig("#cdb86a")
INK_CAP, INK_STEM = fig("#ece7dc", "#b4aca2", "#b6a68a"), fig("#efebe2", "#d7d3cb")
CH_CAP, CH_STEM = fig("#df9a2a", "#eab454"), fig("#e8bf6a", "#d1ac5f")

MODEL_SCHEMES = {
    # ogres of other lands: a green bog ogre, a blue-grey frost ogre in grey fur on snow, a dark desert ogre in ochre
    "ogre": [
        S("bog ogre", ramp(OGRE_SKIN, "#1e2a12", "#8a9a5a", lo=0.2, hi=0.6), to(OGRE_HAIR, "#141210"),
          ground="bog"),
        S("frost ogre", ramp(OGRE_SKIN, "#3a4a5e", "#aabace", lo=0.2, hi=0.6), to(OGRE_HAIR, "#e8e8ec"),
          ramp(OGRE_CLOTH, "#6a6a6a", "#9a9a98"), ground="snow"),
        S("desert ogre", ramp(OGRE_SKIN, "#2a1a10", "#8a5a3a", lo=0.2, hi=0.6), to(OGRE_HAIR, "#100c0a"),
          ramp(OGRE_CLOTH, "#9a6a2a", "#c08a34"), ground="sand"),
    ],
    # cyclopes: a sea-green shore giant with a kelp beard, a grey storm giant gone white, a sun-bronzed herdsman in
    # sheepskin with a red beard
    "cyclops": [
        S("sea cyclops", ramp(CYC_SKIN, "#16342e", "#6a9a8a", lo=0.2, hi=0.55), to(CYC_FUR, "#2a3a1e"),
          to(CYC_SKIRT, "#7a6a4a"), ground="shore"),
        S("storm cyclops", ramp(CYC_SKIN, "#2e3238", "#a4a8ae", lo=0.2, hi=0.55), to(CYC_FUR, "#dcdce0"),
          to(CYC_SKIRT, "#3a3e4a"), ground="rock"),
        S("bronzed cyclops", ramp(CYC_SKIN, "#3a2010", "#c08858", lo=0.2, hi=0.55), to(CYC_FUR, "#8a3a1a"),
          to(CYC_SKIRT, "#dcd0b4"), ground="moor"),
    ],
    # cattle coats: a black bull in a blue kilt, a shaggy ginger highland bull in green, a cream bull in ochre
    "minotaur": [
        S("black bull", exact({MINO_FUR[0]: "#1c1a1a", MINO_FUR[1]: "#121010", "#7a2a1e": "#22305a"}),
          ground="rock"),
        S("highland bull", exact({MINO_FUR[0]: "#9a5a2e", MINO_FUR[1]: "#6e3c1c", "#7a2a1e": "#2a4a2a"}),
          ground="moor"),
        S("cream bull", exact({MINO_FUR[0]: "#d6c6a6", MINO_FUR[1]: "#ae9e80", "#7a2a1e": "#9a6a1a",
                            "#d8ccb0": "#8a7a62"}), ground="sand"),
    ],
    # wolf coats: timber grey in brown breeches, a black wolf in rust, an arctic white wolf in dark green on snow
    "wolfman": [
        S("timber wolf", exact({WOLF_FUR[0]: "#5e5c5e", WOLF_FUR[1]: "#b0aca6"}), to(WOLF_PANTS, "#5a4030")),
        S("black wolf", exact({WOLF_FUR[0]: "#181618", WOLF_FUR[1]: "#3e3a3a"}), to(WOLF_PANTS, "#6a2a22"),
          ground="ash"),
        S("arctic wolf", exact({WOLF_FUR[0]: "#d8d6d0", WOLF_FUR[1]: "#f4f2ee"}), to(WOLF_PANTS, "#2e3a2a"),
          ground="snow"),
    ],
    # lizard species: a black-and-salmon gila, a banded sand-coloured monitor, a blue-grey orange-spotted tokay
    "lizardfolk": [
        S("gila", camo(LIZ, [None, "#e8866a"], scale=0.7, seed=6, weights=(0.6, 0.4), sharp=0.92),
          to(LIZ, "#1a1614"), to(LIZ_BELLY, "#3a2a26"), to(LIZ_CREST, "#e8a080"), ground="sand"),
        S("monitor", stripes(LIZ & ~tag("beast_head"), [None, None, "#3a2a18"], width=0.5, axis=(0.25, 0.3, 1),
                             frame="model", sharp=0.92),
          to(LIZ, "#9a845a"), to(LIZ_BELLY, "#e2d6aa"), to(LIZ_CREST, "#6a4a2a"), ground="rock"),
        S("tokay", camo(LIZ, [None, "#e8743a"], scale=0.5, seed=3, weights=(0.86, 0.14), sharp=0.95),
          to(LIZ, "#6a7a96"), to(LIZ_BELLY, "#c8ccd4"), to(LIZ_CREST, "#e8743a"), ground="bog"),
    ],
    # other corvids: a hooded crow (grey body, black wings and head), a magpie (white breast, blue-glossed wings),
    # a slate jackdaw with a pale grey nape
    "crowfolk": [
        S("hooded crow", to(fig(CROW) & tag("skirt", "torso"), "#76746f"), ground="moor"),
        S("magpie", hem(fig(CROW) & tag("skirt"), "#eceae4", width=4.0, edge="high", sharp=0.9),
          to(fig(CROW) & tag("torso"), "#eceae4"), to(fig(CROW) & tag("sleeve"), "#16223a", mat="gloss"),
          to(fig("#2c2e3e"), "#1e3a3a", mat="gloss")),
        S("jackdaw", to(fig(CROW), "#46484e"), to(fig("#2c2e3e"), "#5a5e66"), to(fig("#d8a820"), "#e8eef0"),
          ground="rock"),
    ],
    # fish heads: a white koi blotched orange and black, an olive pike with pale spots, a barred mackerel
    "fish_person": [
        S("koi", camo(FISH, [None, "#e8501a", "#141214"], scale=0.5, seed=4, weights=(0.5, 0.38, 0.12),
                      sharp=0.92),
          ramp(FISH, "#cfcac0", "#f8f6f0"), to(FISH_FIN, "#f2f0ea"), to(FISH_PANTS, "#2a3a6a"),
          skin(FISH_SKIN, "#7a4c2e", "#c88e62")),
        S("pike", camo(FISH, [None, "#d8d49a"], scale=0.3, seed=9, weights=(0.8, 0.2), sharp=0.95),
          ramp(FISH, "#2a3a1a", "#7a8a4a"), to(FISH_FIN, "#a8642a"), to(FISH_PANTS, "#5a4630"),
          skin(FISH_SKIN, "#b08066", "#f2d0b4"), ground="bog"),
        S("mackerel", stripes(FISH, [None, None, "#0e1a20"], width=0.35, axis=(0.3, 0, 1), frame="model",
                              sharp=0.92),
          ramp(FISH, "#1a5a5e", "#b4ccd0"), to(FISH_FIN, "#8a9a9a"), to(FISH_PANTS, "#c8a03a"),
          skin(FISH_SKIN, "#3e2418", "#7a4c34")),
    ],
    # ant species, each with a shield cut from another beetle: a black ant with a ladybird shell, a weaver ant
    # with a jewel-beetle shell, a fire ant with a stag-beetle shell
    "ant_person": [
        S("black ant", camo(ANT_SHELL, [None, "#141214"], scale=0.35, seed=5, weights=(0.78, 0.22), sharp=0.95),
          ramp(ANT, "#100e10", "#2e2a2c"), to(ANT_SHELL, "#c81e14")),
        S("weaver ant", ramp(ANT, "#a85a14", "#e0a040"), ramp(ANT_SHELL, "#0a3a2a", "#2ab06a", mat="metal"),
          ground="bog"),
        S("fire ant", ramp(ANT, "#b0300e", "#e8622a"), ramp(ANT_SHELL, "#1e140e", "#4a3020"), ground="sand"),
    ],
    # horse coats: a bay (black mane and legs), a dapple grey, a palomino with a cream mane; the rider's skin and
    # hair change with them
    "centaur": [
        S("bay", hem(HORSE, "#141010", width=5.0, edge="low", sharp=0.85), to(HORSE, "#4e2612"), to(MANE, "#141010"), to(HOOF, "#141010"), to(RIDER_HAIR, "#141010"),
          skin(RIDER_SKIN, "#3e2416", "#7a4c30")),
        S("dapple grey", camo(HORSE, [None, "#c8c8cc"], scale=0.35, seed=7, weights=(0.6, 0.4), sharp=0.9),
          to(HORSE, "#8a8a90"), to(MANE, "#e0e0e0"), skin(RIDER_SKIN, "#a87a5e", "#f0c8a8"),
          to(RIDER_VEST, "#3a3e4a"), ground="moor"),
        S("palomino", to(HORSE, "#d4a450"), to(MANE, "#f0e8d0"), to(RIDER_HAIR, "#7a2e14"),
          skin(RIDER_SKIN, "#6a4024", "#b07a50"), to(RIDER_VEST, "#6a3a22"), ground="sand"),
    ],
    # real fungi
    "mushroom_folk": [
        S("panther cap", to(MF_CAP, "#6a4a2e")),
        S("yellow fly agaric", to(MF_CAP, "#e8a020")),
        S("violet webcap", to(MF_CAP, "#4a2a6a"), to(MF_SPOT, "#6a4a8a"), to(MF_STEM, "#c4b4d4"),
          to(MF_GILL, "#5a3a6a"), ground="bog"),
    ],
    "mushroom_sword": [
        S("destroying angel", to(MS_CAP, "#f0ede4")),
        S("caesar's mushroom", to(MS_CAP, "#e8701a"), to(fig("#f4efe2") & SPOTS, "#e8701a"),
          ramp(MS_STEM, "#d8a828", "#f0d060"), to(MS_GILL, "#e8c040")),
        S("death cap", to(MS_CAP, "#9aa060"), to(fig("#f4efe2") & SPOTS, "#c8cca0"), ground="moor"),
    ],
    "mushroom_rifle": [
        S("devil's bolete", to(MR_CAP, "#d8d4c8"), ramp(MR_STEM, "#a82a1e", "#d84a32"), to(MR_PORE, "#d84a1a")),
        S("birch bolete", camo(MR_STEM, [None, "#2a2422"], scale=0.22, seed=3, weights=(0.86, 0.14), sharp=0.95),
          to(MR_CAP, "#8a6e50"), ramp(MR_STEM, "#d8d4cc", "#f0ece4"), to(MR_PORE, "#d8ccb8"), ground="moor"),
        S("slippery jack", to(MR_CAP, "#4a2a1e", mat="gloss"), ramp(MR_STEM, "#c8a838", "#e8cc60"),
          to(MR_PORE, "#d8b830")),
    ],
    "mushroom_rocket": [
        S("inky cap", hem(INK_CAP, "#1c1a1f", width=2.2, edge="low", sharp=0.9)),
        S("magpie inkcap", camo(INK_CAP, [None, "#ece8e0"], scale=0.45, seed=2, weights=(0.62, 0.38), sharp=0.93),
          ramp(INK_CAP, "#1e1c1e", "#3a3636")),
        S("morel", camo(INK_CAP, [None, "#3a2814"], scale=0.3, seed=4, weights=(0.6, 0.4), sharp=0.9),
          ramp(INK_CAP, "#7a5a34", "#a88a5a"), ground="autumn"),
    ],
    "mushroom_crossbow": [
        S("black trumpet", ramp(CH_CAP, "#1e1a1e", "#3a3236"), ramp(CH_STEM, "#3a3438", "#5a5458")),
        S("yellowfoot", ramp(CH_CAP, "#4a3020", "#7a5634"), ramp(CH_STEM, "#d09a28", "#e8bc48"), ground="autumn"),
        S("pig's ear", ramp(CH_CAP, "#5a3a6a", "#9a6a9a"), ramp(CH_STEM, "#b498b4", "#d4bcd0"), ground="bog"),
    ],
}

# ---------------------------------------------------------------- the gnomes
GM_ROBE, GM_HAT, GM_STAR = fig("#3a4868", "#2a3450"), fig("#2c2858", "#46407a"), fig("#d8dcea")
GM_MANTLE, GM_SKIN = fig("#566238"), fig("#6e4630", "#2f1e14")
GM_MAGIC = ("#b88aff", "#9a5cff", "#e4d8ff")  # the spell on his staff and hand
GG_VEST, GG_SLEEVE, GG_PANTS = fig("#7a2420", "#561814"), fig("#e8dcc4"), fig("#5a4c3c")
GG_HAT, GG_HAIR, GG_SKIN = fig("#3e5a32", "#2c4024"), fig("#b2561e"), fig("#ecbc9c", "#b8937a", "#655143")


def magic(*cols):
    return exact(dict(zip(GM_MAGIC, cols)))


MODEL_SCHEMES.update({
    # other gnome sages: a moss sage with green magic, an ember sage in red with gold stars, a frost sage in
    # white and pale blue with navy stars
    "gnome_mystic": [
        S("moss sage", ramp(GM_ROBE, "#2e3a1c", "#4a5a30"), ramp(GM_HAT, "#22301a", "#3e5426"),
          to(GM_MANTLE, "#7a5a30"), skin(GM_SKIN, "#5a3a24", "#c89070"), magic("#8aff7a", "#4ae05a", "#e0ffd0")),
        S("ember sage", ramp(GM_ROBE, "#4a1210", "#6e1e1a"), ramp(GM_HAT, "#22140e", "#3e2a20"),
          to(GM_STAR, "#e8c060"), to(GM_MANTLE, "#6a6a66"), skin(GM_SKIN, "#a06a50", "#ecbc9c"),
          magic("#ff8a3a", "#ff5a1a", "#ffe0c0")),
        S("frost sage", ramp(GM_ROBE, "#7a889c", "#a8b6ca"), ramp(GM_HAT, "#c8cedc", "#e8ecf2"),
          to(GM_STAR, "#2a3450"), to(GM_MANTLE, "#4a5a6a"), magic("#8ad8ff", "#4ab0ff", "#e0f4ff"), ground="snow"),
    ],
    # frontier outfits: a prospector in a denim vest and brown hat, a lawman in black, a scout in buckskin
    "gnome_magnum": [
        S("prospector", ramp(GG_VEST, "#1a2640", "#2a3a5a"), ramp(GG_HAT, "#3a2818", "#6a4a2a"),
          to(GG_PANTS, "#4a4438"), to(GG_HAIR, "#1e1614"), skin(GG_SKIN, "#2e1a10", "#7a4a30"), ground="sand"),
        S("lawman", ramp(GG_VEST, "#0e0c0e", "#1e1c1e"), ramp(GG_HAT, "#2e2e32", "#5a5a5e"),
          to(GG_SLEEVE, "#f2eee6"), to(GG_PANTS, "#4a3a2a"), to(GG_HAIR, "#c8c4bc"),
          skin(GG_SKIN, "#6a4632", "#b88060"), ground="rock"),
        S("scout", ramp(GG_VEST, "#7a5a32", "#a07a4a"), ramp(GG_HAT, "#4a1210", "#8a2420"),
          to(GG_SLEEVE, "#6a7450"), to(GG_PANTS, "#3a3a30"), to(GG_HAIR, "#d8b060"), ground="moor"),
    ],
})
