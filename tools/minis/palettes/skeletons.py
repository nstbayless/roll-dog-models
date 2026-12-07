"""The Hollow Regiment (skelarmy.py, skeletons.py: every skel_ model) and the two horrors skeletons: rimefront,
deathshead, pyre.

Original paint: ivory bone (skin/satin #d9cfb4, old bone #c8bc9a), drab grey-green greatcoats (#4b5247, #353a33),
oxblood facings (#5c2b26), mud-brown packs (#4b3f30), khaki puttees (#57513f), dark verdigris gorgets and kit
(satin #3e584b, #2a3b33), grey kettle helmets (#585a52, #3b3c36), dark leather (#3a2e22, #1c1a18), tarnished brass,
green ghost-fire (#5effc8, #d8fff0, #2bcf98), yellow muzzle flashes; plank-and-bone vehicles (#45382b, #2a2420);
grave-dirt bases (#463d33 ground, #201d1a rim, #5f5a52 rocks, #7a7670 headstones, #4e5a30 moss).

- rimefront: the regiment dug in on the frozen front. Snow smocks over the coats, whitewashed helmets, frost-grey
  bone, ice-blue ghost-fire; the vehicles carry a patchy whitewash over the dark planks; the druid's leaves rimed
  with frost; a snowfield.
- deathshead: the regiment on parade. Black greatcoats with scarlet facings and cuffs, polished brass for the
  verdigris, bleached and waxed bone, gold ghost-light, a crimson colour with a gold coffin and gold edge; the
  vehicles in black lacquer with a brass coachline; the druid's sapling in spring blossom; a raked gravel square.
- pyre: marched back out of the fire. Charred bone, ember-crimson coats scorched black at the hems, blued iron,
  orange ghost-fire, the vehicles' planks burnt with glowing embers in the cracks; leaves burnt to cinders; ash.
The tracks and tyres are always dark iron or rubber (no snowy cleats). The bearer's colour is tagged "banner"
(skelarmy.py skel_bearer).
"""
from schemes import (Scheme, hue, hexes, mats, base, figure, hsv, to, ramp, exact, lum, sat, tag, keep,
                     camo, hem, halves, chevron, darker)

MEMBERS = dict(prefixes=("skel_",), names=("skeleton", "skeleton_blunderbuss"))

BONE, OLD_BONE = "#d9cfb4", "#c8bc9a"
COAT, COAT_DK, FACING, MUD, PUTTEE = "#4b5247", "#353a33", "#5c2b26", "#4b3f30", "#57513f"
VERD, VERD_DK, HELM, HELM_DK = "#3e584b", "#2a3b33", "#585a52", "#3b3c36"
BELT, BLACK, LINEN, WOOD, BRASS, GLASS = "#3a2e22", "#1c1a18", "#bdb49a", "#5a4330", "#9a7c3c", "#3a4a44"
GHOST, GHOST_LT, GHOST_DK, LICH = "#5effc8", "#d8fff0", "#2bcf98", "#7affd8"
PURPLE = "#4a3a4e"                                    # the old purple rag
PLANK, PLANK_DK, IRON, TYRE = "#45382b", "#2a2420", "#4e4b44", "#1d1b19"
ROBE = "#2a302b"                                      # the necromancer's robe
BB_COAT, BB_COAT_DK, BB_HAT = "#3a2a3a", "#22182a", "#1a1414"  # the blunderbuss skeleton (horrors.py)
GROUND, RIM, ROCK, STONE, STONE_DK, MOSS = "#463d33", "#201d1a", "#5f5a52", "#7a7670", "#55524d", "#4e5a30"
GROUND2 = "#4d4433"
SHIELD, SHIELD_DK = "#7a5a3a", "#5a4a38"               # the first skeleton's round shield

bones_ = hexes(BONE, OLD_BONE, "#c8c0a8", "#b8ad90", "#e2d8bc", "#d8d0bc", "#cbbb98", "#ece4cf")
ghost = mats("glow") & hue(140, 178)
running = tag("track", "tyre", "running_gear", "wheel*")   # tracks, tyres, wheels: always dark iron and rubber
foliage = figure & tag("leaves", "moss")  # the druid's sapling, ivy and moss: never the cloth's colour
banner = tag("banner")
coats = hexes(COAT, COAT_DK, BB_COAT, ROBE) & ~banner
planks = figure & hexes(PLANK, PLANK_DK) & tag("body_box", "coffin_shape", "skel_*_v") & ~running
# other drab cloth (the original nine's rags, tabards, cloaks and hats): dull matte paints of middling lightness
drab = figure & mats("matte") & lum(0.15, 0.55) & sat(0, 0.55) & ~bones_ & ~hue(195, 235, smin=0.05) & ~running
dirt = base & ~hexes(RIM, "#2a2724") & ~bones_ & ~mats("glow")


def iron(dark, light, mat="metal"):
    """Tracks, tyres and wheels: a dark ramp, so the treads and road wheels keep their shading."""
    return [ramp(running & ~mats("glow") & ~bones_, dark, light, mat=mat), keep(running)]


SCHEMES = [
    Scheme("rimefront",
           *iron("#141618", "#3c4248"),
           camo(coats & figure, [None, "#a4acb0"], scale=1.4, seed=21, weights=[0.72, 0.28], sharp=0.85),  # smocks
           chevron(banner, "#e8ecee", width=1.6, at=0.25, slope=0.9, sharp=0.95),  # a white chevron on blue
           camo(planks, [None, "#d8dcdc", "#b4bcbe"], scale=2.2, seed=7, weights=[0.42, 0.4, 0.18], sharp=0.9),
           ramp(foliage, "#5a706e", "#d2e2e6"), keep(foliage),                     # leaves rimed with frost
           ramp(banner, "#2c3c56", "#4a6488"), keep(banner),                       # a winter-blue colour
           exact({COAT: "#cdd1d0", COAT_DK: "#9aa2a4", FACING: "#3d5168", MUD: "#6d6a62", PUTTEE: "#8e9294",
                  VERD: ("#8fb1bc", "satin"), VERD_DK: ("#5e7d88", "satin"),
                  HELM: "#e4e6e3", HELM_DK: "#a9b0b2", PURPLE: "#5a6680",
                  BELT: "#3a3836", LINEN: "#e8eaea",
                  GHOST: "#8fdcff", GHOST_LT: "#eef8ff", GHOST_DK: "#4aa8e8", LICH: "#9ae4ff",
                  PLANK: "#3c3a38", PLANK_DK: "#262524", IRON: ("#5a6068", "metal"), ROBE: "#d4d8da",
                  BB_COAT: "#b9bec4", BB_COAT_DK: "#7a828c", SHIELD: "#e0e2e0", SHIELD_DK: "#3d5168",
                  GROUND: "#d9dee2", GROUND2: "#c9d0d6", ROCK: "#8a929a", STONE: "#a2aab0", STONE_DK: "#7a8288",
                  MOSS: "#b6c2c8"}),
           ramp(bones_, "#9ca2a4", "#d6d8d4"),                                     # frost-greyed bone
           hsv(ghost, h=200),
           ramp(drab, "#7a8288", "#d2d6d6", lo=0.15, hi=0.55),
           hsv(dirt & hue(0, 360, smin=0.0), ds=0.2, dv=2.4),                       # snow over the rest of the dirt
           ),
    Scheme("deathshead",
           *iron("#0e0e10", "#34363c"),
           hem(banner, "#d8aa3e", width=0.9, edge="high", sharp=0.95, mat="metal"),  # a gold-edged colour
           hem(banner, "#d8aa3e", width=1.4, edge="low", sharp=0.95, mat="metal"),
           chevron(planks, "#c9a046", width=0.4, at=0.55, slope=0.0, sharp=0.95, mat="metal", per="tag"),
           hem(coats & figure, "#a8141c", width=0.55, edge="low", sharp=0.92),     # scarlet-edged coat skirts
           ramp(foliage & tag("leaves"), "#c87a9a", "#f4d4e0"), keep(foliage),      # the sapling in blossom
           ramp(banner, "#6a0a12", "#b0182a"), keep(banner),                       # a crimson colour
           exact({COAT: "#1f2027", COAT_DK: "#15161b", FACING: "#a8141c", MUD: "#2a2a30", PUTTEE: "#1a1a1e",
                  VERD: ("#d1a640", "metal"), VERD_DK: ("#9a7428", "metal"), BRASS: ("#e0b850", "metal"),
                  HELM: ("#26272c", "gloss"), HELM_DK: ("#c9a046", "metal"), PURPLE: "#5a1a6a",
                  BELT: "#ecebe4", BLACK: ("#101012", "gloss"), LINEN: "#f4f2ea", WOOD: "#5a2a1a",
                  GHOST: "#ffd86a", GHOST_LT: "#fff6d8", GHOST_DK: "#e8a838", LICH: "#ffe08a",
                  PLANK: ("#1c1c22", "gloss"), PLANK_DK: ("#101014", "gloss"), IRON: ("#2c2e34", "metal"),
                  ROBE: "#1a1a20", BB_COAT: "#1f2027", BB_COAT_DK: "#a8141c", BB_HAT: "#101012",
                  SHIELD: "#a8141c", SHIELD_DK: "#1f2027",
                  GROUND: "#8a8478", GROUND2: "#7e786c", ROCK: "#a8a294", STONE: "#c8c2b4", STONE_DK: "#9a958a",
                  MOSS: "#4a6a2a"}),
           ramp(bones_, "#cfc8b6", "#f6f2e6", mat="satin"),                         # bleached and waxed
           hsv(ghost, h=44, ds=1.1),
           ramp(drab, "#141418", "#3e3e48", lo=0.15, hi=0.55),
           hsv(dirt & hue(0, 360, smin=0.0), ds=0.4, dv=1.9),
           ),
    Scheme("pyre",
           *iron("#121010", "#3a302c"),
           camo(planks, [None, "#ff6a1e"], scale=0.55, seed=5, weights=[0.93, 0.07], sharp=0.95, mat="glow"),
           camo(foliage & tag("leaves"), [None, "#ff7a2a"], scale=0.6, seed=9, weights=[0.7, 0.3], mat="glow"),
           hem(coats & figure, darker(0.35), width=1.6, edge="low"),               # hems scorched black
           ramp(foliage, "#140e0c", "#3a2a24"), keep(foliage),                     # burnt to cinders
           ramp(banner, "#120e0e", "#2e2222"), keep(banner),                       # a black colour
           exact({COAT: "#6a1a14", COAT_DK: "#44100c", FACING: "#141012", MUD: "#2e2420", PUTTEE: "#3a2a24",
                  VERD: ("#3a3e4e", "metal"), VERD_DK: ("#24262f", "metal"),
                  HELM: ("#2a2624", "metal"), HELM_DK: ("#1a1716", "metal"), PURPLE: "#2a1016",
                  BELT: "#1a1412", LINEN: "#6a5e52",
                  GHOST: "#ff5a1e", GHOST_LT: "#ffd08a", GHOST_DK: "#e02a10", LICH: "#ff6a2a",
                  PLANK: "#241a16", PLANK_DK: "#120d0c", ROBE: "#3a0e0c",
                  BB_COAT: "#6a1a14", BB_COAT_DK: "#2a0a0a", SHIELD: "#2a2220", SHIELD_DK: "#6a1a14",
                  GROUND: "#2a2624", GROUND2: "#302a26", ROCK: "#3a3432", STONE: "#4a4240", STONE_DK: "#2e2826",
                  MOSS: "#3a1a10"}),
           ramp(bones_, "#2a2220", "#6a5a52", mat="satin"),                         # charred bone
           hsv(ghost, h=14, ds=1.2),
           ramp(drab, "#2e0e0c", "#7a2418", lo=0.15, hi=0.55),
           hsv(dirt & hue(0, 360, smin=0.0), ds=0.4, dv=0.6),
           ),
]

OVERRIDES = {}
