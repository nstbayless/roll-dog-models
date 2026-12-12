"""The fae category (not the fmr_ misremembered army): fairies, kitsune, redcap, changeling, cats and the cu sith, kasa-obake,
treant, selkie, will-o'-wisp, plus the uncategorised fairy_grenade.

Every model has its own three schemes (MODEL_SCHEMES): cat coats, fox colours from the old tales, tree species for
the treant, seal species for the selkie's skin, flower and berry dresses for the fairies (each with her own skin
and hair), other papers for the umbrella ghost, other flames for the wisp. The fairy grenade stays olive drab.
"""
from schemes import Scheme, hexes, figure, tag, ramp, exact, to, camo, stripes, darker  # noqa: F401
from palettes.demihuman import S, fig

MEMBERS = dict(categories=("fae",), names=("fairy_grenade",), exclude=(
    "fae_bean_sidhe", "fae_elk_knight", "fae_knight", "fae_owl_wizard"))  # palettes/fae.py paints these

# ---------------------------------------------------------------- the beasts
CAT, CAT_EYE = fig("#8a8a8e"), fig("#8ac83a")
CU_COAT, CU_MOSS = fig("#2c4030", "#1a281c"), ("#3e5a2a", "#56703a", "#4a6630")
FOX, FOX_SOCK, FOXFIRE, FOX_COLLAR = fig("#d9772b"), fig("#3a2418"), fig("#8fe6ff"), fig("#b3202a")
FOX_WHITE = fig("#fbf6ee", "#f3e7d6", "#d8ccb0")
BARK, CROWN, MOSS = fig("#5e4632", "#3d2d1f"), fig("#2a381c", "#3e5426", "#56662e"), fig("#66763a")
WISP, WISP_CORE, WISP_VEIL = fig("#6ae8d0"), fig("#b8ffe8"), fig("#c8fff4")

# ---------------------------------------------------------------- the folk
PELT, PELT_SPOT = fig("#a4a9aa", "#c4c7c4"), fig("#5c534b")
SELKIE_DRESS, SELKIE_HAIR = fig("#88aaa5", "#4d6c68"), fig("#262c30", "#4a4642")
SELKIE_SKIN = fig("#cdc6be", "#a89090", "#5c4f4f")
REDCAP_COAT, REDCAP_BEARD = fig("#4a3a2c"), fig("#cfc8bc")
REDCAP_SKIN = fig("#b49b84", "#8c7967", "#4d4339")
CH_SKIN = fig("#c9b49a", "#9d8c78", "#564d42")
CH_LEAF = ("#4e7a2e", "#426827", "#758324", "#8a9a2a", "#5a6a2a", "#2e4a1e")  # greens, light to dark varies
CH_TURN = ("#a8601e", "#8f5219")  # the turned leaves
PAPER, PAPER_DK = fig("#b8322a"), fig("#8a2018")
PATCH = fig("#e6d6ac", "#d8c8a0")
FAIRY_SKIN = fig("#efd2bd", "#baa493")


def fskin(dark, light):
    """A fairy's skin (the face shade with it)."""
    return ramp(FAIRY_SKIN, dark, light, lo=0.6, hi=0.86)


def leaves(*cols, turned=None):
    """The changeling's leaf rags (on the figure and fallen on the base): six greens, two turned leaves."""
    m = dict(zip(CH_LEAF, cols))
    if turned:
        m.update(zip(CH_TURN, turned))
    return exact(m)


MODEL_SCHEMES = {
    # cat coats: a ginger tabby, a black-and-white tuxedo, a calico
    "cat": [
        S("ginger tabby", stripes(CAT, [None, None, darker(0.6)], width=0.4, axis=(0.2, 1, 0.3), frame="model",
                                  sharp=0.9), to(CAT, "#d0782e"), to(CAT_EYE, "#d8a020")),
        S("tuxedo", to(CAT, "#1a1a1e"), to(CAT_EYE, "#e0c030")),
        S("calico", camo(CAT, [None, "#d0762a", "#1e1a1a"], scale=0.7, seed=6, weights=(0.5, 0.3, 0.2), sharp=0.9),
          to(CAT, "#f0ece4"), to(CAT_EYE, "#c8782a")),
    ],
    # hounds of the other world: the white red-eared hound of the hunt, the black dog of the lanes, an autumn
    # hound grown over with fallen leaves
    "cu_sith": [
        S("white hound", ramp(CU_COAT, "#c8c2bc", "#ece8e4"), exact(dict(zip(CU_MOSS, ("#8a2a1a", "#a83a22",
                                                                                     "#9a3020"))))),
        S("black dog", ramp(CU_COAT, "#0a0a0c", "#1a181c"), exact(dict(zip(CU_MOSS, ("#2a2a2e", "#3a3a3e",
                                                                                   "#323236")))), ground="moor"),
        S("autumn hound", ramp(CU_COAT, "#2e180c", "#5a3018"), exact(dict(zip(CU_MOSS, ("#c8641e", "#e0902a",
                                                                                     "#b04a18")))),
          ground="autumn"),
    ],
    # other otherworlds: a black void cat with cyan fires, a hellfire cat, a teal deep-sea cat with magenta lights
    "eldritch_cat": [
        S("void", exact({"#6c3aa8": "#16161c", "#3a1c62": "#0c0c12", "#2a1440": "#08080c", "#c890ff": "#5af0ff",
                         "#ff7ae8": "#a0f8ff", "#7affc8": "#ffffff", "#f0a0e0": "#a0e8f0", "#ff5ad0": "#3ad0ff",
                         "#2a2236": "#14161c", "#3e3450": "#22262e"})),
        S("hellfire", exact({"#6c3aa8": "#6a1010", "#3a1c62": "#3a0808", "#2a1440": "#220404", "#c890ff": "#ff6a1a",
                             "#ff7ae8": "#ffb050", "#7affc8": "#fff0c0", "#f0a0e0": "#f0a070", "#ff5ad0": "#ff3a10",
                             "#2a2236": "#2a1614", "#3e3450": "#3e2420"})),
        S("deep sea", exact({"#6c3aa8": "#0e4a5a", "#3a1c62": "#08303c", "#2a1440": "#061e26", "#c890ff": "#ff5ad0",
                             "#ff7ae8": "#ff9af0", "#7affc8": "#c8ff7a", "#f0a0e0": "#f0a0e0", "#ff5ad0": "#ff2ab0",
                             "#2a2236": "#0e2228", "#3e3450": "#1a3640"})),
    ],
    # foxes of the old tales: the white fox with pale-blue fire, the black fox with violet fire, the golden fox
    "kitsune": [
        S("white fox", to(FOX, "#f2eee8"), to(FOX_SOCK, "#b8b0a8"), to(FOXFIRE, "#a8c8ff")),
        S("black fox", to(FOX, "#1e1a1e"), to(FOX_SOCK, "#0e0c0e"), to(fig("#fbf6ee", "#f3e7d6"), "#d8d4d0"),
          to(FOXFIRE, "#c070ff")),
        S("golden fox", to(FOX, "#e8b03a"), to(FOX_SOCK, "#7a4a16"), to(FOXFIRE, "#ff8a3a"),
          to(FOX_COLLAR, "#5a1a6a")),
    ],
    # the redcap keeps his red cap (it is his name): a moss-green coat, a buff leather jack, a grey frieze coat,
    # each a different face
    "redcap": [
        S("moss coat", to(REDCAP_COAT, "#36462a")),
        S("buff leather", to(REDCAP_COAT, "#8a6a3e"), ramp(REDCAP_SKIN, "#2e1c12", "#6a4630", lo=0.25, hi=0.65),
          to(REDCAP_BEARD, "#ece8e0")),
        S("grey frieze", to(REDCAP_COAT, "#4c4e52"), ramp(REDCAP_SKIN, "#6a4a3a", "#e0b8a0", lo=0.25, hi=0.65),
          to(REDCAP_BEARD, "#b0784a"), ground="rock"),
    ],
    # tree species: a silver birch, a copper beech, an autumn maple
    "treant": [
        S("silver birch", camo(BARK, [None, "#1e1c1c"], scale=0.4, seed=3, weights=(0.82, 0.18), sharp=0.95),
          ramp(BARK, "#bcb8b0", "#e8e6e0"), ramp(CROWN, "#4a7a22", "#9ac850"), to(MOSS, "#5a7a3a")),
        S("copper beech", ramp(BARK, "#4e4e4c", "#808078"), ramp(CROWN, "#3a1018", "#8a3a2a"),
          to(MOSS, "#4a5a3a")),
        S("autumn maple", ramp(BARK, "#2a1c14", "#4a3424"), ramp(CROWN, "#9a160c", "#f08a1e"),
          to(MOSS, "#8a6a2a"), ground="autumn"),
    ],
    # other marsh lights: a cold blue corpse candle, a sickly green marsh fire, an orange lantern-light
    "will_o_wisp": [
        S("corpse candle", to(WISP, "#8ab4ff"), to(WISP_CORE, "#e8f0ff"), to(WISP_VEIL, "#e0ecff")),
        S("marsh fire", to(WISP, "#b0e83a"), to(WISP_CORE, "#eaffa0"), to(WISP_VEIL, "#f0ffd0")),
        S("lantern light", to(WISP, "#ff8a1a"), to(WISP_CORE, "#ffd8a8"), to(WISP_VEIL, "#fff0d8")),
    ],
    # seal species for her skin: a white harp seal, a brown fur seal, a dark leopard seal; her dress, hair and
    # skin change with it
    "selkie": [
        S("harp seal", ramp(PELT, "#dcdad2", "#f4f2ec"), to(PELT_SPOT, "#1e1c1e"),
          ramp(SELKIE_DRESS, "#1a2640", "#2e3e60"), ramp(SELKIE_SKIN, "#3a2418", "#7a5038", lo=0.3, hi=0.8)),
        S("fur seal", ramp(PELT, "#5a4030", "#7a5a40"), to(PELT_SPOT, "#3a2a1e"),
          ramp(SELKIE_DRESS, "#6a5028", "#9a7a40"), ramp(SELKIE_SKIN, "#8a6048", "#e0bc9c", lo=0.3, hi=0.8),
          to(fig("#262c30"), "#5a2a18")),
        S("leopard seal", ramp(PELT, "#40444c", "#62666e"), to(PELT_SPOT, "#141618"),
          ramp(SELKIE_DRESS, "#4a1a2a", "#7a2e40"), ramp(SELKIE_SKIN, "#6a4a30", "#b8885e", lo=0.3, hi=0.8)),
    ],
    # the seasons' rags: spring greens with blossom, a red-and-gold high autumn, dark holly with red berries on a
    # frost-pale changeling
    "changeling": [
        S("spring", leaves("#5aa03a", "#4a8a2e", "#8ac04a", "#a8d060", "#6a9a3a", "#3a6a24",
                           turned=("#f0b0c8", "#e890b0")),
          ramp(CH_SKIN, "#3a2416", "#7a5236", lo=0.3, hi=0.75)),
        S("high autumn", leaves("#a83a1a", "#7a2a12", "#d08a2a", "#e0b040", "#8a4a1a", "#4a2410",
                                turned=("#6a3a1a", "#5a3014")), ground="autumn"),
        S("winter holly", leaves("#1e3a24", "#163020", "#2a4a2e", "#34543a", "#203a26", "#0e2214",
                                 turned=("#1a3420", "#c01a1a")),
          ramp(CH_SKIN, "#7a8898", "#d8dee6", lo=0.3, hi=0.75), ground="snow"),
    ],
    # other umbrella papers: indigo, natural oiled paper, black lacquer (the cream patches, eye and tongue stay)
    "kasa_obake": [
        S("indigo", to(PAPER, "#2a3a7a"), to(PAPER_DK, "#1a2450")),
        S("oiled paper", to(PAPER, "#d0a058"), to(PAPER_DK, "#a07434"), to(PATCH, "#8a5a2e")),
        S("black lacquer", to(PAPER, "#22202a", mat="gloss"), to(PAPER_DK, "#141218", mat="gloss")),
    ],
    # flower fairies, each with her own skin and hair
    "fairy": [
        S("bluebell", to(fig("#6fa35a"), "#4a5ac8"), to(fig("#a5cf7a"), "#8a9ae8"), to(fig("#d6c3ef"), "#241a16"),
          fskin("#5a3420", "#9a6a4a")),
        S("wild rose", to(fig("#6fa35a"), "#d84a6a"), to(fig("#a5cf7a"), "#f0a0b0"), to(fig("#d6c3ef"), "#e8c860")),
        S("rowan berry", to(fig("#6fa35a"), "#c8501e"), to(fig("#a5cf7a"), "#e8904a"), to(fig("#d6c3ef"), "#6a2a14"),
          fskin("#8a5a3a", "#c89a72")),
    ],
    "fairy_pistol": [
        S("foxglove", to(fig("#c84a6a"), "#8a3a9a"), to(fig("#f08aa0"), "#c890d8"),
          to(fig("#f0a8c8", "#c87898"), "#141012"), fskin("#3a2216", "#6e4a32")),
        S("buttercup", to(fig("#c84a6a"), "#e8c020"), to(fig("#f08aa0"), "#f8e070"),
          to(fig("#f0a8c8", "#c87898"), "#b8481e")),
        S("blackthorn", to(fig("#c84a6a"), "#26222e"), to(fig("#f08aa0"), "#4a4658"),
          to(fig("#f0a8c8", "#c87898"), "#eeeef2"), fskin("#9a6a4a", "#d4a47e")),
    ],
    "fairy_grenade": [
        S("primrose", to(fig("#5a8ac8"), "#e0d060"), to(fig("#8ab4e8"), "#f4ec98"),
          to(fig("#9ad0f0", "#5a8ab0"), "#5a3420"), fskin("#8a5a3a", "#c89a72")),
        S("heather", to(fig("#5a8ac8"), "#8a4a9a"), to(fig("#8ab4e8"), "#c08ad0"),
          to(fig("#9ad0f0", "#5a8ab0"), "#ece4c4")),
        S("poppy", to(fig("#5a8ac8"), "#d0281e"), to(fig("#8ab4e8"), "#f0604a"),
          to(fig("#9ad0f0", "#5a8ab0"), "#1e1614"), fskin("#3a2216", "#6e4a32")),
    ],
}
