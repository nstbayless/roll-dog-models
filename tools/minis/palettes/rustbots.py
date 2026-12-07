"""Rusty robots (the "sinister machinery" category: rustbots.py and machines.py): showroom, drowned, furnace.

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

rust = figure & hue(8, 42, smin=0.38, vmin=0.2) & ~mats("glow", "skin", "gloss") & ~hexes(PAINT2, BLOOD, BLOOD_DK)
limbs = figure & tag("limb", "pipe", "knuckle", "robo_leg", "claw_arm", "claw_hand")
faces = tag("doll_face", "porcelain_mask")
# the hull: iron, rust and old paint on the body, not the limbs, faces, blades or cables
hull = (figure & hexes(IRON, IRON_DK, RUST, RUST_DK, RUST_LT, PAINT, PAINT2, "#6a6460", "#7a7470", "#58534e")
        & ~limbs & ~faces & ~tag("cable", "saw_disc", "lens_cluster", "eye_lamp", "blood", "mud_clods"))

SCHEMES = [
    # straight off the line: cream appliance enamel over a teal skirt, chrome limbs, fresh paint, no blood, clean
    # linen, a swept concrete floor
    Scheme("showroom",
           halves(hull, ["#2f6e6c", None], axis="z", at=0.38, sharp=0.97, mat="gloss"),
           to(limbs & hexes(IRON, IRON_DK), "#b8bec6", mat="metal"), keep(limbs & hexes(IRON, IRON_DK)),
           exact({IRON: ("#e8dfc6", "gloss"), IRON_DK: ("#9ba1a8", "metal"), CHROME: "#d4d8dc",
                  PAINT: ("#2f6e6c", "gloss"), PAINT2: ("#e2ad2a", "gloss"),
                  BLOOD: ("#9ba1a8", "metal"), BLOOD_DK: ("#9ba1a8", "metal"),
                  RAG: "#e6e2d8", RAG_DK: "#c2bdb0", PORC_DK: "#d9d2c4", CRACK: "#c8c0b0"}),
           ramp(limbs & rust, "#8a9098", "#d8dce0", mat="metal", lo=0.2, hi=0.6),
           ramp(rust, "#b8ae98", "#f0e6cc", mat="gloss", lo=0.25, hi=0.7),
           hsv(base & ~hexes(RIM), ds=0.12, dv=1.05),                           # dirt swept to grey concrete
           ),
    # a century under the sea air: copper-green patina mottled with bronze and pale crust, brass trim, teal eyes,
    # a weed-green base
    Scheme("drowned",
           camo(hull | limbs & rust, [None, "#8a6a3e", "#b8dccb"], scale=1.4, seed=6, weights=(0.6, 0.25, 0.15),
                sharp=0.85),
           exact({IRON: ("#8a6a3e", "metal"), IRON_DK: ("#5a4228", "metal"), CHROME: ("#c9ab62", "metal"),
                  EYE: "#38ffd0", CORE: "#5affc8", "#ff8a3a": "#9affe0"}),
           ramp(rust, "#2b5449", "#86c9ae", mat="satin", lo=0.25, hi=0.7),
           hsv(figure & hue(0, 30, smin=0.5) & mats("glow"), h=165),            # any other red glow
           hsv(base & ~hexes(RIM) & sat(0.12, 1), h=150, ds=0.6),              # weedy base
           ),
    # burnt out: soot-black hulls, heat-tint bands (blue, violet, straw) up the pipes, black lacquer faces with
    # ember cracks, ice-blue eyes, ash and cinders
    Scheme("furnace",
           stripes(figure & tag("pipe", "limb") & ~tag("cable", "knuckle"), ["#3d4354", "#5a4a7a", "#a8844a"],
                   width=0.7, axis="z", frame="model", sharp=0.9, mat="metal"),
           exact({IRON: ("#3d4354", "metal"), IRON_DK: ("#272b36", "metal"), CHROME: ("#9aa2c4", "metal"),
                  PORC: ("#232026", "gloss"), PORC_DK: ("#141216", "gloss"), CRACK: ("#d0582a", "glow"),
                  EYE: "#5ad2ff", CORE: "#7ae0ff", "#ff8a3a": "#b8f0ff",
                  PAINT: "#2e3026", PAINT2: "#3a2e1e", RAG: "#3a3633", RAG_DK: "#26231f"}),
           ramp(rust, "#1b1817", "#4c3a30", mat="satin", lo=0.25, hi=0.7),
           hsv(figure & hue(0, 30, smin=0.5) & mats("glow") & ~hexes(CRACK), h=196),
           hsv(base & ~hexes(RIM), ds=0.35, dv=0.55),                           # ash and cinders
           ),
]

NANNY = dict(BONNET="#4a3e3c", BODICE="#5e4c50", APRON="#a89c88", FRILL="#8a7e70")
OVERRIDES = {  # per model, appended to that scheme's rules (so they win)
    "rb_nanny": {"showroom": [exact({NANNY["BONNET"]: "#ece8e0", NANNY["FRILL"]: "#f4f2ec",
                                     NANNY["BODICE"]: "#5f7fa6", NANNY["APRON"]: "#f0ece4"})],  # a starched nurse
                 "drowned": [exact({NANNY["BONNET"]: "#2e4a44", NANNY["FRILL"]: "#8aa89a",
                                    NANNY["BODICE"]: "#3a5a52", NANNY["APRON"]: "#a8b8a8"})],   # sea-rotted linen
                 "furnace": [exact({NANNY["BONNET"]: "#1c1a1d", NANNY["FRILL"]: "#2c282a", NANNY["BODICE"]: "#2a2228",
                                    NANNY["APRON"]: "#4a443e"})]},
}
