"""Rusty robots (the "sinister machinery" category: rustbots.py and machines.py).

Each machine has its own three schemes (MODEL_SCHEMES), each one finish out of a small set, named for that
machine: showroom enamel (in its own colours), drowned patina, furnace-burnt, fresh army or desert paint chipped
back to rust, hazard yellow, red-oxide primer, bright chrome. The shared SCHEMES are only a fallback.

Original paint: rust (satin #8a5232, #5a3220, #b4743e and rust spots in between), dark iron (metal #6e6862,
#45403c), a little chrome (#b8bcc0), faded olive and ochre paint, red glowing eyes, dried blood, cracked
porcelain doll faces (gloss #e2d9c8), dirt bases. Tags: limb / pipe / cable / knuckle (the jointed limbs),
claw_hand, doll_face / porcelain_mask, rust_spots, blood.

showroom: straight off the line in two-tone appliance enamel (cream over a teal skirt), chrome limbs, no blood;
drowned: a century under the sea, copper-green patina mottled with bronze and pale crust; furnace: burnt black,
heat-tinted bands up the pipes, ember cracks in black lacquer faces.
"""
from schemes import (Scheme, hue, hexes, mats, base, figure, hsv, to, ramp, exact, keep, sat, tag, camo, halves,
                     stripes)

MEMBERS = dict(prefixes=("rb_",), categories=("sinister machinery",))

RUST, RUST_DK, RUST_LT = "#8a5232", "#5a3220", "#b4743e"
IRON, IRON_DK, CHROME = "#6e6862", "#45403c", "#b8bcc0"
PAINT, PAINT2 = "#6a7656", "#8a6a2e"
EYE, CORE = "#ff3a1a", "#ff5a1a"
BLOOD, BLOOD_DK = "#5a1812", "#3a100c"
PORC, PORC_DK, CRACK = "#e2d9c8", "#b8ab94", "#2a2018"
RAG, RAG_DK = "#8e8676", "#5a5246"
RIM = "#2a2420"

# (rb_mender's "wreck", the sibling's leg it is repairing, stays rusty whatever the mender is painted)
rust = (figure & hue(8, 42, smin=0.38, vmin=0.2) & ~mats("glow", "skin", "gloss") & ~hexes(PAINT2, BLOOD, BLOOD_DK)
        & ~tag("wreck"))
limbs = figure & tag("limb", "pipe", "knuckle", "robo_leg", "claw_arm", "claw_hand")
faces = tag("doll_face", "porcelain_mask")
# the hull: iron, rust and old paint on the body, not the limbs, faces, blades or cables
hull = (figure & hexes(IRON, IRON_DK, RUST, RUST_DK, RUST_LT, PAINT, PAINT2, "#6a6460", "#7a7470", "#58534e")
        & ~limbs & ~faces & ~tag("cable", "saw_disc", "lens_cluster", "eye_lamp", "blood", "mud_clods"))

def showroom(name, skirt="#2f6e6c", top="#e8dfc6", extra=()):
    return Scheme(name, *extra,
    # straight off the line: cream appliance enamel over a teal skirt, chrome limbs, fresh paint, no blood, clean
    # linen, a swept concrete floor
           halves(hull, [skirt, None], axis="z", at=0.38, sharp=0.97, mat="gloss"),
           to(limbs & hexes(IRON, IRON_DK), "#b8bec6", mat="metal"), keep(limbs & hexes(IRON, IRON_DK)),
           exact({IRON: (top, "gloss"), IRON_DK: ("#9ba1a8", "metal"), CHROME: "#d4d8dc",
                  PAINT: (skirt, "gloss"), PAINT2: ("#e2ad2a", "gloss"),
                  BLOOD: ("#9ba1a8", "metal"), BLOOD_DK: ("#9ba1a8", "metal"),
                  RAG: "#e6e2d8", RAG_DK: "#c2bdb0", PORC_DK: "#d9d2c4", CRACK: "#c8c0b0"}),
           ramp(limbs & rust, "#8a9098", "#d8dce0", mat="metal", lo=0.2, hi=0.6),
           ramp(rust, "#b8ae98", "#f0e6cc", mat="gloss", lo=0.25, hi=0.7),
           hsv(base & ~hexes(RIM), ds=0.12, dv=1.05),                           # dirt swept to grey concrete
           )


    # a century under the sea air: copper-green patina mottled with bronze and pale crust, brass trim, teal eyes,
    # a weed-green base
def drowned(name, extra=()):
    return Scheme(name, *extra,
           camo(hull | limbs & rust, [None, "#8a6a3e", "#b8dccb"], scale=1.4, seed=6, weights=(0.6, 0.25, 0.15),
                sharp=0.85),
           exact({IRON: ("#8a6a3e", "metal"), IRON_DK: ("#5a4228", "metal"), CHROME: ("#c9ab62", "metal"),
                  EYE: "#38ffd0", CORE: "#5affc8", "#ff8a3a": "#9affe0"}),
           ramp(rust, "#2b5449", "#86c9ae", mat="satin", lo=0.25, hi=0.7),
           hsv(figure & hue(0, 30, smin=0.5) & mats("glow"), h=165),            # any other red glow
           hsv(base & ~hexes(RIM) & sat(0.12, 1), h=150, ds=0.6),              # weedy base
           )


    # burnt out: soot-black hulls, heat-tint bands (blue, violet, straw) up the pipes, black lacquer faces with
    # ember cracks, ice-blue eyes, ash and cinders
def furnace(name, extra=()):
    return Scheme(name, *extra,
           stripes(figure & tag("pipe", "limb") & ~tag("cable", "knuckle"), ["#3d4354", "#5a4a7a", "#a8844a"],
                   width=0.7, axis="z", frame="model", sharp=0.9, mat="metal"),
           exact({IRON: ("#3d4354", "metal"), IRON_DK: ("#272b36", "metal"), CHROME: ("#9aa2c4", "metal"),
                  PORC: ("#232026", "gloss"), PORC_DK: ("#141216", "gloss"), CRACK: ("#d0582a", "glow"),
                  EYE: "#5ad2ff", CORE: "#7ae0ff", "#ff8a3a": "#b8f0ff",
                  PAINT: "#2e3026", PAINT2: "#3a2e1e", RAG: "#3a3633", RAG_DK: "#26231f"}),
           ramp(rust, "#1b1817", "#4c3a30", mat="satin", lo=0.25, hi=0.7),
           hsv(figure & hue(0, 30, smin=0.5) & mats("glow") & ~hexes(CRACK), h=196),
           hsv(base & ~hexes(RIM), ds=0.35, dv=0.55),                           # ash and cinders
           )



def painted(name, dark, light, iron="#4a4e50", chip=0.18, extra=()):
    """Fresh paint (army olive, desert sand, red-oxide primer, hazard yellow) chipped back to rust in places."""
    return Scheme(name, *extra,
                  camo(hull, [None, "#7a4428"], scale=0.9, seed=3, weights=(1 - chip, chip), sharp=0.8),
                  exact({IRON: (iron, "metal"), IRON_DK: ("#2e3134", "metal"), PAINT: dark, PAINT2: light}),
                  ramp(rust, dark, light, mat="satin", lo=0.25, hi=0.7),
                  )


def hazard(name):
    """Industrial hazard yellow with a black lower band."""
    return painted(name, "#a8781a", "#f0c030", iron="#2a2a2c", chip=0.1,
                   extra=[halves(hull, ["#1c1c1c", None], axis="z", at=0.3, sharp=0.97)])


def chrome(name):
    """Bright chrome all over, the eyes gone ice-blue."""
    return Scheme(name,
                  exact({IRON: ("#c8ccd2", "metal"), IRON_DK: ("#8a9098", "metal"), PAINT: ("#a8b0b8", "metal"),
                         PAINT2: ("#d8b860", "metal"), EYE: "#5ad2ff", CORE: "#7ae0ff", "#ff8a3a": "#b8f0ff"}),
                  ramp(rust, "#7a8088", "#e4e8ec", mat="metal", lo=0.25, hi=0.7),
                  hsv(figure & hue(0, 30, smin=0.5) & mats("glow"), h=196),
                  )


def army(name, extra=()):
    return painted(name, "#3a4228", "#7a8a5a", extra=extra)


def desert(name):
    return painted(name, "#8a7448", "#c8b080", iron="#6a6050")


def primer(name, extra=()):
    return painted(name, "#5a1e16", "#9a3a28", iron="#3a3a3c", chip=0.1, extra=extra)


def navy(name):
    return painted(name, "#3a4048", "#7a8088", iron="#5a5e64", chip=0.12)


NANNY = dict(BONNET="#4a3e3c", BODICE="#5e4c50", APRON="#a89c88", FRILL="#8a7e70")
NURSE = [exact({NANNY["BONNET"]: "#ece8e0", NANNY["FRILL"]: "#f4f2ec", NANNY["BODICE"]: "#5f7fa6",
                NANNY["APRON"]: "#f0ece4"})]       # a starched nurse
SEA_ROT = [exact({NANNY["BONNET"]: "#2e4a44", NANNY["FRILL"]: "#8aa89a", NANNY["BODICE"]: "#3a5a52",
                  NANNY["APRON"]: "#a8b8a8"})]      # sea-rotted linen
WIDOW = [exact({NANNY["BONNET"]: "#1c1a1d", NANNY["FRILL"]: "#2c282a", NANNY["BODICE"]: "#2a2228",
                NANNY["APRON"]: "#4a443e"})]        # widow's weeds

SCHEMES = [showroom("showroom"), drowned("drowned"), furnace("furnace")]  # the fallback

MODEL_SCHEMES = {
    "drill_walker": [hazard("mine-yard yellow"), furnace("smelter-black"), desert("desert sand")],
    "rb_hollow": [showroom("nursery cream", skirt="#c87a8a"), drowned("sunken"), furnace("burnt out")],
    "rb_husk": [army("field olive"), drowned("barnacled"), primer("red primer")],
    "rb_mender": [hazard("works yellow"), primer("oxide primer"), showroom("depot enamel", skirt="#3a6a8a")],
    "rb_nanny": [showroom("starched nurse", extra=NURSE), drowned("sea-rotted", extra=SEA_ROT),
                 furnace("widow's black", extra=WIDOW)],
    "rb_skitter": [chrome("chrome"), drowned("tide-pool green"), primer("red primer")],
    "rb_stalker": [furnace("black lacquer"), showroom("powder blue", skirt="#5f7fa6"), drowned("verdigris")],
    "rust_turret": [navy("navy grey"), desert("desert sand"), furnace("smoke-blackened")],
    "spider_bot": [hazard("hazard yellow"), chrome("chrome"), drowned("drowned")],
    "spike_wheel": [primer("red primer", extra=[exact({"#2a2624": "#4a1e16", "#36302a": "#5a2418"})]),
                    furnace("hellfire black"), army("army olive", extra=[exact({"#2a2624": "#2e3420", "#36302a": "#3a4228"})])],
    "tin_can": [showroom("tin toy", skirt="#b8282a", top="#efe6cc"), navy("navy grey"), drowned("barnacled")],
}
