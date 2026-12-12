"""The risen host (skelhost.py, skelarmy.py, skeletons.py, the skel_ functions in heavies.py and pikemen.py: every
skel_ model) and the two horrors skeletons: barrow, sunbleached, ossuary.

Original paint: ivory bone (#d9cfb4, old bone #c8bc9a) with dark empty sockets (#17130f, tagged "eyes"). Each dead
wears what it died in, gone to rot: linen and shroud (#bdb49a, #a59c84), crimson, plum, velvet, navy, moss and ochre
cloth, dark leather, tarnished gilt and bronze, rust, mail and iron. The Hollow Regiment few keep their grey-green
greatcoats (#4b5247) and oxblood facings. All the fire is ordinary firelight: candles, lamps and lanterns (#ffa63a,
#fff0c8), flames (#ff8a2a, #e0461a) and muzzle flashes (#ffc23a, #fff2c4). Nothing glows cold.
Vehicles are coffin-wood and bone (#45382b, #2a2420) with no glows. Bases are grave dirt (#463d33)
with grey stones and moss.

- barrow: dug out of a peat barrow. Bone stained tea-brown, darkest in the hollows; all the cloth gone to the
  peat's browns and umbers with darker, mud-soaked hems; metal black-green with age; the vehicles' wood black bog-oak;
  a wet black peat ground with sphagnum moss. The firelight stays warm.
- sunbleached: dead a long time in the desert sun. Chalk-white bone; the cloth faded to pale, dusty versions of its
  old colours; rust gone orange and dry; the vehicles' wood weathered silver-grey; a pale sand ground with
  sun-whitened stones.
- ossuary: arranged in a charnel house. Bone waxed and yellowed to honey, the cloth gone to deep reds, black and
  mourning greys, the gilt and brass polished, the vehicles' coffin-wood lacquered oxblood; a grey flagstone floor.
Every scheme keeps the firelight warm and the sockets dark: nothing in the host glows cold.
The tracks and tyres are always dark iron or rubber. The bearer's streamers are tagged "banner".
"""
from schemes import (Scheme, hue, hexes, mats, base, figure, hsv, to, ramp, exact, lum, sat, tag, keep, hem)

MEMBERS = dict(prefixes=("skel_",), names=("skeleton", "skeleton_blunderbuss"))

BONE, OLD_BONE = "#d9cfb4", "#c8bc9a"
EYE = "#17130f"
COAT, COAT_DK = "#4b5247", "#353a33"
PLANK, PLANK_DK = "#45382b", "#2a2420"
GROUND, RIM, ROCK, STONE, STONE_DK = "#463d33", "#201d1a", "#5f5a52", "#7a7670", "#55524d"

bones_ = hexes(BONE, OLD_BONE, "#c8c0a8", "#b8ad90", "#e2d8bc", "#d8d0bc", "#cbbb98", "#ece4cf")
eyes = tag("eyes")
glows = mats("glow")
running = tag("track", "tyre", "running_gear", "wheel*")
foliage = figure & tag("leaves", "moss")
banner = tag("banner")
planks = figure & hexes(PLANK, PLANK_DK) & ~running
metal = figure & mats("metal") & ~running
cloth = figure & mats("matte", "leather") & ~bones_ & ~eyes & ~running & ~foliage & ~hexes(EYE)
hems = figure & mats("matte") & tag("cloak", "robe", "habit", "gown", "mantle_skirt", "tabard", "shroud*") & ~banner
dirt = base & ~hexes(RIM, "#2a2724") & ~bones_ & ~glows
stones = base & hexes(ROCK, STONE, STONE_DK, "#7a7670")


def iron(dark, light, mat="metal"):
    """Tracks, tyres and wheels: a dark ramp, so the treads and road wheels keep their shading."""
    return [ramp(running & ~glows & ~bones_, dark, light, mat=mat), keep(running)]


SCHEMES = [
    Scheme("barrow",
           *iron("#141210", "#3a342c"),
           hem(hems, "#2a2016", width=1.6),                                   # peat-soaked hems
           keep(glows), keep(eyes),
           ramp(bones_, "#5e4630", "#b49670", mat="satin"),                   # tea-stained bone
           ramp(foliage, "#3a4420", "#8a9a4a"), keep(foliage),                # sphagnum
           ramp(planks, "#141110", "#2e2822"), keep(planks),                  # bog-oak
           hsv(metal, dh=0, ds=0.55, dv=0.6),
           hsv(metal & hue(25, 60), h=75, ds=0.8),                            # brass and gilt gone black-green
           ramp(cloth & lum(0.0, 0.25), "#1c1610", "#3a2c1e"),
           ramp(cloth & lum(0.25, 1.0), "#3a2c1c", "#8a7050", lo=0.2, hi=0.75),
           ramp(stones, "#2e2c28", "#5a5650"),
           ramp(dirt & ~stones & ~foliage, "#141110", "#3a3024"),
           ),
    Scheme("sunbleached",
           *iron("#24201c", "#5a5248"),
           keep(glows), keep(eyes),
           ramp(bones_, "#b8ae98", "#f6f0e2", mat="satin"),                   # chalk-white bone
           ramp(foliage, "#7a6a3a", "#c8b67a"), keep(foliage),                # dry grass
           ramp(planks, "#5a5550", "#a8a090"), keep(planks),                  # silver-grey weathered wood
           hsv(metal & hue(5, 30), ds=1.1, dv=1.35),                          # dry orange rust
           hsv(metal & ~hue(5, 30), ds=0.7, dv=1.2),
           hsv(cloth, ds=0.5, dv=1.6),                                        # faded, dusty
           hsv(cloth & lum(0.0, 0.18), dv=1.4),
           ramp(stones, "#a8a090", "#e6e0d2"),
           ramp(dirt & ~stones & ~foliage, "#8a7250", "#d2b888"),
           ),
    Scheme("ossuary",
           *iron("#141210", "#3a342c"),
           keep(glows), keep(eyes),
           ramp(bones_, "#7a5a30", "#e8cc90", mat="satin"),                   # honey-waxed charnel-house bone
           ramp(foliage, "#3a3a24", "#7a7a4a"), keep(foliage),
           ramp(planks, "#1a1010", "#3e2420"), keep(planks),                  # oxblood-lacquered coffin-wood
           hsv(metal & hue(25, 60), ds=1.15, dv=1.25),                        # polished gilt and brass
           ramp(cloth & lum(0.0, 0.2), "#100c0c", "#2a1c1c"),
           ramp(cloth & lum(0.2, 1.0) & sat(0.25, 1), "#3a0c10", "#8a2a2a", lo=0.15, hi=0.6),  # deep reds
           ramp(cloth & lum(0.2, 1.0) & sat(0, 0.25), "#1c1818", "#5a5250", lo=0.15, hi=0.7),  # mourning greys
           ramp(stones, "#5a5650", "#a8a49c"),
           ramp(dirt & ~stones & ~foliage, "#2a2622", "#5a5650"),            # flagstone dust
           ),
]

OVERRIDES = {}
