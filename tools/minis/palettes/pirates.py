"""Pirates (pirates.py): each pirate has its own three schemes (MODEL_SCHEMES), other plausible slop-chest outfits
on other members of a mixed crew. Every scheme changes the skin tone (and hair) as well as the cloth, so each model
shows a different person in each variant: crews were African, Caribbean, European, South Asian, East Asian and
Indigenous American. Names are internal only. No gold; the sea-witch's lantern stays a cold sea-green or another
non-gold colour.
"""
from scene import shade
from palettes.adventurers import own

MEMBERS = dict(prefixes=("pirate_",), categories=("pirates",))


def _sh(h, f):
    """scene.shade exactly (same float rounding), so derived shades match the hexes the model paints."""
    return shade(h, f)


def skin(h):
    """A Figure's skin key: the skin, its lips and the mouth line."""
    lips = _sh(h, 0.78)
    return f"{h} {lips} {_sh(lips, 0.55)}"


def cloth(h, *fs):
    """A cloth key: the colour and the shades derived from it (jacket edges 0.85, cuffs 0.72, patches 0.7...)."""
    return " ".join([h] + [_sh(h, f) for f in fs])


# pirate_deckhand's paints (original hexes; shades listed after the colour they come from)
_DH_SKIN = "#7b4f35 #603e29 #352217"
_DH_JACKET = "#3b4757 #323c4a #2a333f"

MODEL_SCHEMES = {
    "pirate_deckhand": [
        # fair, wind-burnt skin and ginger hair; a brown wool jacket, tarred canvas slops, a faded blue kerchief,
        # a dull red sash and a navy knit cap
        own("tarred north sea", {_DH_SKIN: "#d2a084", "#1b1512": "#6e4024", "#3a2f28": "#8a5632",
                                 _DH_JACKET: "#5a4434", "#a39780": "#4e4a42", "#d2c8b2": "#cbc2ac",
                                 "#7a2c24": "#3e5a7a", "#8c6a38": "#7a3028", "#5a5046": "#2e3a4a"}),
        # olive-tan skin and black hair; a faded madder-red jacket, oatmeal slops, a pale blue linen shirt, a black
        # kerchief, a grey-green sash and a red knit cap
        own("madder and oatmeal", {_DH_SKIN: "#b07c56", "#3a2f28": "#1e1814", _DH_JACKET: "#6a2e26",
                                   "#a39780": "#c2b494", "#d2c8b2": "#a9b2b6", "#7a2c24": "#1e1c1a",
                                   "#8c6a38": "#4e5a44", "#5a5046": "#76302a"}),
        # deep brown skin, grizzled grey hair and beard; a grey-green wool jacket, bleached sailcloth slops, an
        # ochre kerchief, a dark blue sash and an undyed oatmeal knit cap
        own("grizzled grey", {_DH_SKIN: "#4c2f21", "#1b1512": "#7e7a74", "#3a2f28": "#9a968e",
                              _DH_JACKET: "#4a5246", "#a39780": "#bdb49c", "#d2c8b2": "#e0d8c4",
                              "#7a2c24": "#a07a30", "#8c6a38": "#2e3448", "#5a5046": "#8a7e68"}),
    ],
}

# ---------------------------------------------------------------- the captains
_CM = dict(skin=skin("#3e271b"), coat=cloth("#5a1e22", 0.85), cuff=cloth("#24242a", 0.85), waist=cloth("#a8946a", 0.85),
           sash="#2a3448", hat="#1e1c1a", tape="#bdb6a2")
MODEL_SCHEMES["pirate_captain_m"] = [
    # a pale, grey-whiskered northern captain: slate-blue coat with claret cuffs, a cream waistcoat, a red sash
    own("slate and claret", {_CM["skin"]: "#dcae90", "#2c2826": "#8a8680", "#3e3a36": "#a29e98",
                             _CM["coat"]: "#2e3a4e", _CM["cuff"]: "#5a1e22", _CM["waist"]: "#c8bea6",
                             _CM["sash"]: "#6a2a22"}),
    # a South Asian captain: an ochre coat with dark green cuffs, a dark brown waistcoat, a crimson sash
    own("ochre coat", {_CM["skin"]: "#9a6644", "#2c2826": "#141010", "#3e3a36": "#1e1a18", _CM["coat"]: "#8a6a2a",
                       _CM["cuff"]: "#2a3a2a", _CM["waist"]: "#3a2a22", _CM["sash"]: "#7a2030"}),
    # a tawny-skinned captain in black with red cuffs, a fawn waistcoat, a green sash and grey tape on the hat
    own("black and red", {_CM["skin"]: "#b07a52", "#2c2826": "#1a1612", "#3e3a36": "#2a2420",
                          _CM["coat"]: "#222024", _CM["cuff"]: "#6a1e22", _CM["waist"]: "#7a6a4a",
                          _CM["sash"]: "#4a5a3a", _CM["tape"]: "#8a8a84"}),
]

_CF = dict(skin=skin("#eac4a6"), coat=cloth("#243a30", 0.85), cuff="#3e2e22", breech="#8a7a5a", sash="#5a2438",
           boot=cloth("#3a281c", 1.0))
MODEL_SCHEMES["pirate_captain_f"] = [
    # a Black captain with close black hair: a deep blue coat with tan cuffs, grey breeches, a red sash
    own("deep blue", {_CF["skin"]: "#5a3a28", "#6a2e1a": "#141010", _CF["coat"]: "#22304e", _CF["cuff"]: "#8a6a48",
                      _CF["breech"]: "#6a6a66", _CF["sash"]: "#7a2420"}),
    # an olive-skinned captain with dark brown hair: a wine coat with black cuffs, buff breeches, a teal sash
    own("wine coat", {_CF["skin"]: "#c8946a", "#6a2e1a": "#2e1e14", _CF["coat"]: "#4e1e2a", _CF["cuff"]: "#1e1c1c",
                      _CF["sash"]: "#2a5a5a"}),
    # an East Asian captain with black hair: a dove-grey coat, black boots and cuffs, dark breeches, a mustard sash
    own("dove grey", {_CF["skin"]: "#dcb48e", "#6a2e1a": "#121010", _CF["coat"]: "#6a6c6a", _CF["cuff"]: "#1e1e20",
                      _CF["breech"]: "#2e2c2a", _CF["sash"]: "#9a7a2a", "#3a281c": "#1c1a18"}),
]

# ---------------------------------------------------------------- the first mates
_MM = dict(skin=skin("#d2a67c"), jacket=cloth("#283040", 0.85, 0.72), shirt="#b8ae98", slops="#5a4a38",
           sash="#1e1e22", scarf="#5a2420", scar="#e2bc98")
MODEL_SCHEMES["pirate_mate_m"] = [
    # a ruddy, fair mate with a brown beard: a faded green jacket, grey slops, a blue head-cloth
    own("fair and green", {_MM["skin"]: "#e0b49a", "#141210": "#5a3e26", _MM["jacket"]: "#3e4a36",
                           _MM["slops"]: "#6a6862", _MM["scarf"]: "#2e3e5e", _MM["scar"]: "#f0ccb8"}),
    # a dark-skinned mate: a rust jacket, canvas slops, a striped-blue shirt, an ochre head-cloth
    own("rust jacket", {_MM["skin"]: "#4a2e20", _MM["jacket"]: "#7a3a22", _MM["slops"]: "#a89c80",
                        _MM["shirt"]: "#7a8aa0", _MM["scarf"]: "#a07a30", _MM["sash"]: "#3a2a1e",
                        _MM["scar"]: "#6e4a38"}),
    # a brown-skinned mate with grey in his beard: a black jacket, tarred slops, a red sash, a white head-cloth
    own("black and white", {_MM["skin"]: "#a06e4a", "#141210": "#5a5650", _MM["jacket"]: "#1e1e20",
                            _MM["slops"]: "#3e3a34", _MM["sash"]: "#7a2a22", _MM["scarf"]: "#cfc8b8",
                            _MM["scar"]: "#c49470"}),
]

_MF = dict(skin=skin("#68432e"), shirt="#cfc4ac", vest=cloth("#4a3424", 0.85), slops="#4a525a", sash="#7a3a22",
           scarf="#a8562a")
MODEL_SCHEMES["pirate_mate_f"] = [
    # a fair, freckle-pale mate with fair hair: an oxblood waistcoat, tan slops, a blue head-cloth and green sash
    own("oxblood", {_MF["skin"]: "#e6c0a0", "#1a1210": "#b08a5a", _MF["vest"]: "#5a2220", _MF["slops"]: "#9a8a6a",
                    _MF["scarf"]: "#2e4a6a", _MF["sash"]: "#3e5a3a"}),
    # an Indigenous American mate: a black waistcoat, faded red slops, a white head-cloth, an ochre sash
    own("red slops", {_MF["skin"]: "#a8714a", _MF["vest"]: "#1e1c1a", _MF["slops"]: "#7a3a30",
                      _MF["scarf"]: "#d0c8b6", _MF["sash"]: "#a07a30"}),
    # a very dark-skinned mate: a buff leather waistcoat, slate slops, an indigo head-cloth, a scarlet sash
    own("buff and indigo", {_MF["skin"]: "#3a2418", _MF["vest"]: "#8a6e4a", _MF["slops"]: "#3a4048",
                            _MF["scarf"]: "#28305a", _MF["sash"]: "#8a2a24"}),
]

# ---------------------------------------------------------------- the lookout, cook, sea-witch, salty dog, dread
_LO = dict(skin=skin("#a06a46"), shirt="#c8bfa8", jerkin=cloth("#6a5a40", 0.85), slops="#7a7462", band="#7a3a26")
MODEL_SCHEMES["pirate_lookout"] = [
    # pale with sandy hair: a grey jerkin, blue slops, a green band
    own("sandy", {_LO["skin"]: "#e8c4a8", "#151210": "#a07a4a", _LO["jerkin"]: "#5a5a56", _LO["slops"]: "#4a5a6e",
                  _LO["band"]: "#3e5a3a"}),
    # East Asian with black hair: an indigo jerkin, oatmeal slops, a red band
    own("indigo", {_LO["skin"]: "#d6ae86", _LO["jerkin"]: "#2a3048", _LO["slops"]: "#b8ac90", _LO["band"]: "#8a2a22"}),
    # deep brown: a tan leather jerkin, a faded blue shirt, dark slops, an ochre band
    own("tan leather", {_LO["skin"]: "#4e3022", _LO["jerkin"]: "#9a7a50", _LO["shirt"]: "#9aa6b0",
                        _LO["slops"]: "#3e3a34", _LO["band"]: "#a07a30"}),
]

_CK = dict(skin=skin("#946240"), shirt="#8a8a82", apron="#b4a88c", slops="#5a4a38", rag="#7a4a34")
MODEL_SCHEMES["pirate_cook"] = [
    # a ruddy, fair cook with a ginger moustache: a blue-grey shirt, a stained grey apron, black slops
    own("ginger", {_CK["skin"]: "#e2b096", "#141010": "#9a5a2a", _CK["shirt"]: "#6a7a8a", _CK["apron"]: "#a8a49a",
                   _CK["slops"]: "#2a2826", _CK["rag"]: "#3e5a7a"}),
    # a Black cook: a faded red shirt, an oatmeal apron, blue slops, a yellow rag
    own("red shirt", {_CK["skin"]: "#4a2c1e", _CK["shirt"]: "#7a3a30", _CK["apron"]: "#c8bc9e",
                      _CK["slops"]: "#3a4458", _CK["rag"]: "#b08a3a"}),
    # an East Asian cook with a grey moustache: a white shirt, a brown leather-dark apron, green slops
    own("grey whiskers", {_CK["skin"]: "#d0a47a", "#141010": "#8a8680", _CK["shirt"]: "#cfc8b8",
                          _CK["apron"]: "#6a5a44", _CK["slops"]: "#4a5440", _CK["rag"]: "#8a2a24"}),
]

_HX = dict(skin=skin("#3a2418"), coat=cloth("#4e5448", 0.85, 0.72), dress="#3a3030", shirt="#6a4a3a",
           scarf="#26304a", sash="#5a4630", glow="#62e8b0")
MODEL_SCHEMES["pirate_hexer"] = [
    # a pale, white-haired witch of the northern isles: a black coat, a grey skirt, a red head-cloth, ice-blue light
    own("ice light", {_HX["skin"]: "#e0c2aa", "#8e8a84": "#dcd8d0", "#55514c": "#b0aca4", _HX["coat"]: "#222224",
                      _HX["dress"]: "#5a5a5a", _HX["scarf"]: "#6a2222", _HX["glow"]: "#8ad8ff"}),
    # a South Asian conjurer with black hair: an indigo coat, a madder skirt, a saffron cloth, a violet light
    own("violet light", {_HX["skin"]: "#946240", "#8e8a84": "#161210", "#55514c": "#161210",
                         _HX["coat"]: "#2a2e4a", _HX["dress"]: "#6a2a24", _HX["scarf"]: "#b08030",
                         _HX["glow"]: "#c89aff"}),
    # an olive-skinned witch with dark auburn hair: a sea-green coat, a black skirt, a pale cloth, a pale green light
    own("sea-green coat", {_HX["skin"]: "#b88a60", "#8e8a84": "#4a2418", "#55514c": "#3a2016",
                           _HX["coat"]: "#2e4a44", _HX["dress"]: "#1e1c1c", _HX["scarf"]: "#c8c0ae",
                           _HX["glow"]: "#a8ffb0"}),
]

_SD = dict(skin=skin("#e2ae90"), jacket=cloth("#5a4e3e", 0.85, 0.72), shirt="#7a8aa0", slops="#3e3a34",
           hat="#2a2824", parrot="#7d8084 #9ea1a4", parrot_wing=_sh("#7d8084", 0.85), tail="#a3362a")
MODEL_SCHEMES["pirate_salty"] = [
    # an old Black tar with a white beard: a navy jacket, a red check shirt, canvas slops; a green parrot
    own("navy and green", {_SD["skin"]: "#4a2e20", _SD["jacket"]: "#2a3244", _SD["shirt"]: "#8a3a30",
                           _SD["slops"]: "#9a8e74", _SD["parrot"]: "#4a7a3a", _SD["parrot_wing"]: "#3e6a30",
                           _SD["tail"]: "#c8a030"}),
    # a brown, Caribbean tar with an iron-grey beard: a tan jacket, a white shirt, a straw-coloured hat
    own("straw hat", {_SD["skin"]: "#8a5a3c", "#d8d4cc": "#7a7670", _SD["jacket"]: "#8a744e",
                      _SD["shirt"]: "#d0c8b6", _SD["slops"]: "#4a4a52", _SD["hat"]: "#a8935e"}),
    # a weathered tawny tar: a faded red jacket, a blue shirt, a black tarred hat; a blue-and-yellow parrot
    own("red jacket", {_SD["skin"]: "#b47c56", "#d8d4cc": "#bcb8b0", _SD["jacket"]: "#6a2e26",
                       _SD["slops"]: "#5a5040", _SD["parrot"]: "#3a5a8a", _SD["parrot_wing"]: "#2e4a74",
                       _SD["tail"]: "#c8a030"}),
]

_DR = dict(skin=skin("#b48a62"), coat=cloth("#1c1c1e", 0.85, 0.72), waist=cloth("#3e1a1a", 0.85), shirt="#4e4c48",
           mask="#2a2826", ribbon="#4a1618", hat="#161616")
MODEL_SCHEMES["pirate_dread"] = [
    # a dark-skinned dread pirate: an oxblood coat, a black waistcoat, a grey scarf and black ribbons
    own("oxblood coat", {_DR["skin"]: "#3a2418", _DR["coat"]: "#3a1416", _DR["waist"]: "#1e1c1c",
                         _DR["mask"]: "#4a4844", _DR["ribbon"]: "#1a1a1a"}),
    # a pale dread pirate with long dark-red hair: a charcoal-blue coat, a grey waistcoat, a blue-black scarf
    own("charcoal blue", {_DR["skin"]: "#e2c2aa", "#141212": "#4a1e16", _DR["coat"]: "#22283a",
                          _DR["waist"]: "#4a4a4c", _DR["mask"]: "#1c2030", _DR["ribbon"]: "#5a5a5a"}),
    # an East Asian dread pirate: a dark green-black coat, a deep green waistcoat, an oxblood scarf and ribbons
    own("green-black", {_DR["skin"]: "#d6ae88", _DR["coat"]: "#1a221e", _DR["waist"]: "#22382c",
                        _DR["mask"]: "#4a1a1a", _DR["ribbon"]: "#5a1c1e"}),
]
